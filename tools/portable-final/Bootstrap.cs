using System;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using System.Windows.Forms;
public static class Bootstrap {
 [STAThread] public static void Main() {
  try {
   string root=Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location);
   string script=Path.Combine(root,"scripts","RUN.ps1");
   if(!File.Exists(script)) throw new IOException("Kh\u00f4ng t\u00ecm th\u1ea5y RUN.ps1. H\u00e3y gi\u1ea3i n\u00e9n to\u00e0n b\u1ed9 ZIP.");
   var info=new ProcessStartInfo(Path.Combine(Environment.SystemDirectory,"WindowsPowerShell","v1.0","powershell.exe"));
   info.Arguments="-NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -WindowStyle Hidden -File \""+script+"\" -Action menu";
   info.WorkingDirectory=root;info.UseShellExecute=false;info.CreateNoWindow=true;info.WindowStyle=ProcessWindowStyle.Hidden;
   Process.Start(info);
  } catch(Exception ex) {MessageBox.Show(ex.Message,"LAN Transfer Pro",MessageBoxButtons.OK,MessageBoxIcon.Error);}
 }
}
