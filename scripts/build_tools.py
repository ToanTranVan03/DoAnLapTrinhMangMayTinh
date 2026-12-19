"""Locate Maven from documented environment/PATH; no IDE-private paths."""
from pathlib import Path
import os,shutil

def maven_tool():
 explicit=os.environ.get('MAVEN_CMD')
 candidates=[explicit] if explicit else []
 if os.environ.get('MAVEN_HOME'):candidates.append(str(Path(os.environ['MAVEN_HOME'])/'bin'/('mvn.cmd' if os.name=='nt' else 'mvn')))
 candidates.append(shutil.which('mvn.cmd' if os.name=='nt' else 'mvn'))
 for p in candidates:
  if p and Path(p).is_file():return str(Path(p).resolve())
 raise RuntimeError('Install Maven and put mvn on PATH, or set MAVEN_CMD to its executable.')
