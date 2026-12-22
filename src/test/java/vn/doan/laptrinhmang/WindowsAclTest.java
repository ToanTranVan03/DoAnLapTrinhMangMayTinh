package vn.doan.laptrinhmang;
import java.nio.file.*;import java.nio.file.attribute.*;import java.util.*;import java.util.concurrent.*;
/** Real NTFS DACL tests, restricted to a newly-created child of java.io.tmpdir. */
public final class WindowsAclTest {
 static int checks;static Path root;static UserPrincipal principal;
 static void ok(boolean value,String label){if(!value)throw new AssertionError(label);checks++;System.out.println("PASS "+label);}
 static void waitFor(java.util.function.BooleanSupplier ready)throws Exception{long end=System.nanoTime()+20_000_000_000L;while(!ready.getAsBoolean()){if(System.nanoTime()>end)throw new AssertionError("ACL test deadline");Thread.sleep(10);}}
 static final class Deny implements AutoCloseable {
  final AclFileAttributeView view;final List<AclEntry> original;
  Deny(Path path,AclEntryPermission...permissions)throws Exception{
   if(!path.toRealPath().startsWith(root)||Files.isSymbolicLink(path))throw new AssertionError("outside owned ACL sandbox");view=Files.getFileAttributeView(path,AclFileAttributeView.class);if(view==null)throw new UnsupportedOperationException("Windows ACL unavailable");original=List.copyOf(view.getAcl());var next=new ArrayList<AclEntry>();next.add(AclEntry.newBuilder().setType(AclEntryType.DENY).setPrincipal(principal).setPermissions(permissions).build());next.addAll(original);view.setAcl(next);
  }
  public void close()throws Exception{view.setAcl(original);ok(view.getAcl().equals(original),"ACL restored on owned target");}
 }
 static DownloadJob seeded(Manifest m,Path caseRoot,ExecutorService tasks,TransferPolicy policy)throws Exception{
  Path transfers=Files.createDirectories(caseRoot.resolve("transfers")),downloads=Files.createDirectories(caseRoot.resolve("downloads")),dir=Files.createDirectories(transfers.resolve(m.id()));
  byte[] data=Files.readAllBytes(root.resolve(m.name()));for(int i=0;i<m.hashes().size();i++)Files.write(dir.resolve(i+".chunk"),Arrays.copyOfRange(data,i*Manifest.CHUNK_SIZE,Math.min(data.length,(i+1)*Manifest.CHUNK_SIZE)));
  return new DownloadJob(m,transfers,downloads,List.of(),tasks,new Wire.Client(null),policy);
 }
 public static void main(String[]args)throws Exception{
  if(!System.getProperty("os.name").startsWith("Windows")){System.out.println("BLOCKED: real Windows ACL requires Windows");return;}
  root=Files.createTempDirectory(Path.of(System.getProperty("java.io.tmpdir")),"verify-acl-").toRealPath();principal=FileSystems.getDefault().getUserPrincipalLookupService().lookupPrincipalByName(System.getProperty("user.name"));Path source=root.resolve("Tệp kiểm thử có dấu.bin");byte[] data=new byte[2*Manifest.CHUNK_SIZE+37];new Random(73622).nextBytes(data);Files.write(source,data);Manifest m=Manifest.create(source);
  try(var a=new LanNode("127.0.0.1",0,root.resolve("A"));var b=new LanNode("127.0.0.1",0,root.resolve("B"));var tasks=Executors.newCachedThreadPool()){
   a.addShare(source,true);b.addShare(source,true);a.start();b.start();var policy=new TransferPolicy();
   try{
    String origin="http://127.0.0.1:"+a.port();
    var shareRequest=java.net.http.HttpRequest.newBuilder(java.net.URI.create(origin+"/api/share"))
      .header("Origin",origin).header("X-Lan-Token",a.token()).header("Content-Type","application/x-www-form-urlencoded")
      .POST(java.net.http.HttpRequest.BodyPublishers.ofString("path="+java.net.URLEncoder.encode(source.toString(),java.nio.charset.StandardCharsets.UTF_8))).build();
    var http=java.net.http.HttpClient.newHttpClient();
    try(var channel=java.nio.channels.FileChannel.open(source,StandardOpenOption.READ,StandardOpenOption.WRITE);var held=channel.lock(0,1,false)){
     boolean denied=false;try{Files.readAllBytes(source);}catch(java.io.IOException expected){denied=true;System.out.println("OBSERVED LOCK TYPE "+expected.getClass().getName()+": "+expected.getMessage());}
     ok(denied,"real Windows file lock prevents source read");
     var response=http.send(shareRequest,java.net.http.HttpResponse.BodyHandlers.ofString());System.out.println("OBSERVED LOCKED SHARE "+response.statusCode()+" "+response.body());
     ok(response.statusCode()==400,"locked share is a client-readable error, not HTTP 500");
     ok(response.body().contains("khóa"),"locked share has actionable Vietnamese message");
    }
    ok(http.send(shareRequest,java.net.http.HttpResponse.BodyHandlers.ofString()).statusCode()==200,"publication succeeds after owned lock released");http.close();
    Path directory=Files.createDirectory(root.resolve("read-only"));Path existing=directory.resolve("existing.txt");Files.writeString(existing,"owned fixture");
    try(var deny=new Deny(directory,AclEntryPermission.WRITE_DATA,AclEntryPermission.APPEND_DATA)){
     ok(Files.readString(existing).equals("owned fixture"),"read permitted in read-only directory");boolean denied=false;try{Files.writeString(directory.resolve("blocked.txt"),"must fail");}catch(AccessDeniedException expected){denied=true;}ok(denied,"actual Windows directory write denied");
    }
    try(var deny=new Deny(source,AclEntryPermission.READ_DATA)){
     boolean denied=false;try{Files.readAllBytes(source);}catch(AccessDeniedException expected){denied=true;}ok(denied,"actual Windows file read denied");boolean rejected=false;try{a.addShare(source,true);}catch(IllegalArgumentException expected){rejected=true;}ok(rejected,"unreadable share rejected without false success");
    }
    for(String mode:List.of("temporary-file","destination-rename")){
     DownloadJob job=seeded(m,root.resolve(mode),tasks,policy);Path target=mode.equals("temporary-file")?Files.write(job.directory.resolve("assembled.tmp"),new byte[]{1}):job.output.getParent();
     try(var deny=new Deny(target,AclEntryPermission.WRITE_DATA,AclEntryPermission.APPEND_DATA)){
      job.start();waitFor(()->!job.isRunning());System.out.println("OBSERVED ACL MESSAGE "+mode+": "+job.json().get("message"));ok(!job.isCompleted()&&job.json().get("state").equals("ERROR"),mode+" reports ERROR");ok(job.json().get("message").toString().contains("quyền"),mode+" has actionable Vietnamese permission message");ok(job.count()==m.hashes().size(),mode+" keeps verified blocks");ok(!Files.exists(job.output),mode+" no false completed output");
     }
     job.start();waitFor(()->!job.isRunning());ok(job.isCompleted()&&Manifest.hashFile(job.output).equals(m.id()),mode+" resumes with valid hash after permission restore");
    }
    Path liveRoot=root.resolve("mid-transfer");var livePolicy=new TransferPolicy();livePolicy.limiter.configure(1024*1024);DownloadJob live=new DownloadJob(m,Files.createDirectories(liveRoot.resolve("transfers")),Files.createDirectories(liveRoot.resolve("downloads")),List.of("http://127.0.0.1:"+a.port(),"http://127.0.0.1:"+b.port()),tasks,new Wire.Client(null),livePolicy);
    live.start();waitFor(()->live.count()>0&&live.isRunning());int before=live.count();
    try(var deny=new Deny(live.directory,AclEntryPermission.WRITE_DATA,AclEntryPermission.APPEND_DATA)){
     try{waitFor(()->!live.isRunning());}catch(AssertionError error){System.out.println("OBSERVED LIVE ACL "+Wire.json(live.json()));throw error;}ok(!live.isCompleted(),"permission changed mid-transfer cannot report completed");ok(live.count()>=before,"checkpoint/write failure preserves verified progress");
    }
    live.start();waitFor(()->!live.isRunning());ok(live.isCompleted()&&Manifest.hashFile(live.output).equals(m.id()),"network transfer recovers after permissions return");livePolicy.realtime.close();
    ok(Manifest.hashFile(source).equals(m.id()),"original source content unchanged");System.out.println("WINDOWS ACL TESTS PASSED ("+checks+" checks)");
   }finally{policy.realtime.close();}
  }
 }
}
