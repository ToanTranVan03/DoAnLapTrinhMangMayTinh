param([string]$OutputDirectory='target/portable-test-probe',[string]$JavaHome=$env:JAVA_HOME)
$ErrorActionPreference='Stop'
$repo=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../..'))
if (!$JavaHome) {
    $javac=Get-Command javac -ErrorAction Stop
    $JavaHome=Split-Path -Parent (Split-Path -Parent (Get-Item -LiteralPath $javac.Source).FullName)
}
$JavaHome=[IO.Path]::GetFullPath($JavaHome)
foreach($tool in @('java.exe','javac.exe','jar.exe','keytool.exe')){
    if(!(Test-Path -LiteralPath (Join-Path $JavaHome "bin/$tool"))){throw 'Set JavaHome/JAVA_HOME to a full JDK 21+.'}
}
$probe=[IO.Path]::GetFullPath((Join-Path $repo $OutputDirectory))
$allowed=(Join-Path $repo 'target')+[IO.Path]::DirectorySeparatorChar
if(!$probe.StartsWith($allowed,[StringComparison]::OrdinalIgnoreCase)){throw 'Probe must be inside project/target.'}
$cursor=(New-Object IO.DirectoryInfo($probe)).Parent
while($cursor -and $cursor.FullName.StartsWith($repo,[StringComparison]::OrdinalIgnoreCase)){
    if((Test-Path -LiteralPath $cursor.FullName) -and ((Get-Item -LiteralPath $cursor.FullName -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)){throw 'Output ancestor must not be a junction or symbolic link.'}
    if($cursor.FullName -ieq $repo){break}
    $cursor=$cursor.Parent
}
if(Test-Path -LiteralPath $probe){throw 'Output already exists; choose a new isolated test directory.'}
if(!(Test-Path -LiteralPath (Join-Path $repo 'target/lan-transfer.jar'))){throw 'Run Maven package first.'}
New-Item -ItemType Directory -Path $probe | Out-Null
New-Item -ItemType Directory -Path (Join-Path $probe 'lib') | Out-Null
Copy-Item -LiteralPath (Join-Path $repo 'target/lan-transfer.jar') -Destination $probe
Get-ChildItem -LiteralPath (Join-Path $repo 'target/lib') -Filter '*.jar' | Copy-Item -Destination (Join-Path $probe 'lib')
Copy-Item -LiteralPath (Join-Path $PSScriptRoot 'RUN.ps1') -Destination $probe
$build=Join-Path $probe 'launcher-build'
New-Item -ItemType Directory -Path $build | Out-Null
$hash=(Get-FileHash -LiteralPath (Join-Path $probe 'lan-transfer.jar') -Algorithm SHA256).Hash.ToLowerInvariant()
$source=[IO.File]::ReadAllText((Join-Path $PSScriptRoot 'Launcher.java')).Replace('__JAR_SHA256__',$hash)
[IO.File]::WriteAllText((Join-Path $build 'Launcher.java'),$source,(New-Object Text.UTF8Encoding($false)))
& (Join-Path $JavaHome 'bin/javac.exe') --release 21 -encoding UTF-8 -d $build (Join-Path $build 'Launcher.java')
if($LASTEXITCODE -ne 0){throw 'Launcher compilation failed.'}
& (Join-Path $JavaHome 'bin/jar.exe') --create --file (Join-Path $probe 'launcher.jar') --main-class Launcher -C $build Launcher.class
if($LASTEXITCODE -ne 0){throw 'Launcher archive failed.'}
# Reuse installed JDK; no runtime is copied or packaged.
New-Item -ItemType Junction -Path (Join-Path $probe 'runtime') -Target $JavaHome | Out-Null
Write-Host "Test probe ready: $probe"
Write-Host 'Not a portable release. runtime is a junction to your installed JDK; never recursively follow it when cleaning.'
