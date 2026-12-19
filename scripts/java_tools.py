"""Resolve an installed Java 21+ toolchain without project-private paths."""
from pathlib import Path
import os,re,shutil,subprocess
def java_tool(name="java"):
 candidates=[]
 if os.environ.get("JAVA_HOME"):candidates.append(Path(os.environ["JAVA_HOME"])/"bin")
 located=shutil.which("javac") or shutil.which("java")
 if located:candidates.append(Path(located).resolve().parent)
 if os.name=="nt":
  base=Path(os.environ.get("ProgramFiles","C:/Program Files"))/"Java"
  if base.exists():candidates+=sorted((p/"bin" for p in base.iterdir() if p.is_dir()),reverse=True)
 suffix=".exe" if os.name=="nt" else ""
 for directory in candidates:
  executable=directory/("java"+suffix);tool=directory/(name+suffix)
  if not executable.is_file() or not tool.is_file() or not (directory.parent/"release").is_file():continue
  version=subprocess.run([str(executable),"-version"],capture_output=True,text=True)
  match=re.search(r'version "(\d+)',version.stderr+version.stdout)
  if version.returncode==0 and match and int(match.group(1))>=21:return tool
 raise RuntimeError("Install JDK 21+ and set JAVA_HOME; Maven/NetBeans private caches are not a Java runtime.")
