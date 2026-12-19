package vn.doan.laptrinhmang;
import java.io.*;import java.net.URI;import java.lang.reflect.*;import java.nio.channels.*;import java.nio.file.*;import java.nio.file.attribute.*;import java.nio.file.spi.FileSystemProvider;import java.util.*;import java.util.concurrent.*;
/** Test-only ENOSPC provider: no real disk quota, no production hooks. */
public final class StorageFaultInjectionTest {
 static int checks;static boolean full=true;static FileSystem fs;
 static void check(boolean ok,String label){if(!ok)throw new AssertionError(label);checks++;System.out.println("PASS "+label);}
 static Path raw(Path p){if(Proxy.isProxyClass(p.getClass()))return ((Handler)Proxy.getInvocationHandler(p)).real;return p;}
 record Handler(Path real,boolean special) implements InvocationHandler {
  public Object invoke(Object proxy,Method method,Object[] args)throws Throwable{
   if(method.getName().equals("getFileSystem")&&special)return fs;
   if(args!=null)for(int i=0;i<args.length;i++)if(args[i] instanceof Path p)args[i]=raw(p);
   try {Object result=method.invoke(real,args);if(method.getName().equals("resolve")&&result instanceof Path p&&p.getFileName().toString().equals("assembled.tmp"))return wrap(p,true);return result;}
   catch(InvocationTargetException e){throw e.getCause();}
  }
 }
 static Path wrap(Path p,boolean special){return (Path)Proxy.newProxyInstance(StorageFaultInjectionTest.class.getClassLoader(),new Class[]{Path.class},new Handler(p,special));}
 static class Provider extends FileSystemProvider {
  public String getScheme(){return "ck071-test-enospc";} public FileSystem newFileSystem(URI u,Map<String,?> e){throw new UnsupportedOperationException();}public FileSystem getFileSystem(URI u){return fs;}public Path getPath(URI u){return Path.of(u);}
  public OutputStream newOutputStream(Path p,OpenOption...o)throws IOException{if(full)throw new FileSystemException(raw(p).toString(),null,"There is not enough space on the disk (TEST ENOSPC)");return Files.newOutputStream(raw(p),o);}
  public SeekableByteChannel newByteChannel(Path p,Set<? extends OpenOption>o,FileAttribute<?>...a)throws IOException{return Files.newByteChannel(raw(p),o,a);}
  public DirectoryStream<Path> newDirectoryStream(Path p,DirectoryStream.Filter<? super Path>f)throws IOException{return Files.newDirectoryStream(raw(p),f);}public void createDirectory(Path p,FileAttribute<?>...a)throws IOException{Files.createDirectory(raw(p),a);}public void delete(Path p)throws IOException{Files.delete(raw(p));}public void copy(Path a,Path b,CopyOption...o)throws IOException{Files.copy(raw(a),raw(b),o);}public void move(Path a,Path b,CopyOption...o)throws IOException{Files.move(raw(a),raw(b),o);}public boolean isSameFile(Path a,Path b)throws IOException{return Files.isSameFile(raw(a),raw(b));}public boolean isHidden(Path p)throws IOException{return Files.isHidden(raw(p));}public FileStore getFileStore(Path p)throws IOException{return Files.getFileStore(raw(p));}public void checkAccess(Path p,AccessMode...m)throws IOException{raw(p).getFileSystem().provider().checkAccess(raw(p),m);}public <V extends FileAttributeView>V getFileAttributeView(Path p,Class<V>t,LinkOption...o){return Files.getFileAttributeView(raw(p),t,o);}public <A extends BasicFileAttributes>A readAttributes(Path p,Class<A>t,LinkOption...o)throws IOException{return Files.readAttributes(raw(p),t,o);}public Map<String,Object>readAttributes(Path p,String a,LinkOption...o)throws IOException{return Files.readAttributes(raw(p),a,o);}public void setAttribute(Path p,String a,Object v,LinkOption...o)throws IOException{Files.setAttribute(raw(p),a,v,o);}
 }
 static class FS extends FileSystem {
  final FileSystem delegate=FileSystems.getDefault();final Provider provider=new Provider();public FileSystemProvider provider(){return provider;}public void close(){}public boolean isOpen(){return true;}public boolean isReadOnly(){return false;}public String getSeparator(){return delegate.getSeparator();}public Iterable<Path>getRootDirectories(){return delegate.getRootDirectories();}public Iterable<FileStore>getFileStores(){return delegate.getFileStores();}public Set<String>supportedFileAttributeViews(){return delegate.supportedFileAttributeViews();}public Path getPath(String f,String...m){return delegate.getPath(f,m);}public PathMatcher getPathMatcher(String s){return delegate.getPathMatcher(s);}public UserPrincipalLookupService getUserPrincipalLookupService(){return delegate.getUserPrincipalLookupService();}public WatchService newWatchService()throws IOException{return delegate.newWatchService();}
 }
 static void waitFor(java.util.function.BooleanSupplier f)throws Exception{long end=System.nanoTime()+20_000_000_000L;while(!f.getAsBoolean()){if(System.nanoTime()>end)throw new AssertionError("test deadline");Thread.sleep(20);}}
 public static void main(String[]args)throws Exception{
  Path root=Path.of(args[0]).toRealPath();fs=new FS();Path transfers=Files.createDirectory(root.resolve("transfers")),downloads=Files.createDirectory(root.resolve("downloads"));byte[] bytes=new byte[Manifest.CHUNK_SIZE+37];new Random(7101).nextBytes(bytes);Path source=root.resolve("fixture.bin");Files.write(source,bytes);Manifest m=Manifest.create(source);Path dir=Files.createDirectories(transfers.resolve(m.id()));
  Files.write(dir.resolve("0.chunk"),Arrays.copyOfRange(bytes,0,Manifest.CHUNK_SIZE));Files.write(dir.resolve("1.chunk"),Arrays.copyOfRange(bytes,Manifest.CHUNK_SIZE,bytes.length));
  try(var tasks=Executors.newCachedThreadPool()){
   var policy=new TransferPolicy();DownloadJob job=new DownloadJob(m,transfers,downloads,List.of(),tasks,new Wire.Client(null),policy);check(job.count()==2,"two disk blocks independently validated before injection");Field field=DownloadJob.class.getDeclaredField("directory");field.setAccessible(true);field.set(job,wrap(job.directory,false));job.start();waitFor(()->!job.isRunning());Map<String,Object> failed=job.json();check(failed.get("state").equals("ERROR"),"ENOSPC causes ERROR, not completion");check(failed.get("message").toString().contains("TEST ENOSPC"),"storage error reaches user-facing message");check(job.count()==2,"verified chunk count retained");check(!Files.exists(job.output),"no false completed output");check(Manifest.hash(Files.readAllBytes(dir.resolve("0.chunk"))).equals(m.hashes().get(0)),"first block unchanged");check(Manifest.hash(Files.readAllBytes(dir.resolve("1.chunk"))).equals(m.hashes().get(1)),"second block unchanged");
   DownloadJob restored=new DownloadJob(m,transfers,downloads,List.of(),tasks,new Wire.Client(null),policy);check(restored.count()==2,"checkpoint reload revalidates both chunks after ENOSPC");full=false;job.start();waitFor(()->!job.isRunning());check(job.isCompleted(),"resume succeeds after removing injected fault");check(Manifest.hashFile(job.output).equals(m.id()),"complete output SHA256 valid");
   System.out.println("OUTPUT="+job.output);System.out.println("SOURCE="+source);System.out.println("STORAGE FAULT PASS "+checks);policy.realtime.close();
  }
 }
}
