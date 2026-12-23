param(
    [Parameter(Mandatory=$true)][string]$PortableRoot,
    [Parameter(Mandatory=$true)][string]$UnicodeTemp,
    [int]$PortBase = 32920
)
$ErrorActionPreference = 'Stop'
$root = [IO.Path]::GetFullPath($PortableRoot)
$temp = [IO.Path]::GetFullPath($UnicodeTemp)
$run = Join-Path $root 'scripts\RUN.ps1'
if (!(Test-Path -LiteralPath $run) -or !(Test-Path -LiteralPath (Join-Path $root 'runtime\bin\java.exe'))) { throw 'Use a fully extracted Portable copy.' }
if ($temp -notmatch '[^\x00-\x7F]') { throw 'UnicodeTemp must contain a non-ASCII character.' }
if (Test-Path -LiteralPath (Join-Path $root 'state\A')) { throw 'Use a fresh disposable copy: state\A already exists.' }
if ($PortBase -lt 1024 -or $PortBase -gt 35000) { throw 'Invalid test port base.' }
$names = @('TEMP','TMP','JAVA_HOME','JDK_HOME','PATH','LAN_TRANSFER_TEST_BASE','LAN_TRANSFER_NO_BROWSER')
$old = @{}; foreach ($name in $names) { $old[$name] = [Environment]::GetEnvironmentVariable($name,'Process') }
try {
    [IO.Directory]::CreateDirectory($temp) | Out-Null
    $env:TEMP=$temp; $env:TMP=$temp; $env:JAVA_HOME=''; $env:JDK_HOME=''
    $env:PATH=Join-Path $env:WINDIR 'System32'; $env:LAN_TRANSFER_TEST_BASE="$PortBase"; $env:LAN_TRANSFER_NO_BROWSER='1'
    & (Join-Path $env:WINDIR 'System32\WindowsPowerShell\v1.0\powershell.exe') -NoProfile -ExecutionPolicy Bypass -File $run -Action start -Role A
    if ($LASTEXITCODE -ne 0) { throw 'Portable node A did not start with Unicode TEMP.' }
    $response=Invoke-WebRequest -UseBasicParsing -Uri ("http://127.0.0.1:"+($PortBase+1)+"/") -TimeoutSec 10
    if ($response.StatusCode -ne 200) { throw 'Portable admin endpoint was not ready.' }
    Write-Output 'PASS: Portable node A started with Unicode TEMP and bundled runtime.'
} finally {
    if (Test-Path -LiteralPath (Join-Path $root 'state\A')) {
        & (Join-Path $env:WINDIR 'System32\WindowsPowerShell\v1.0\powershell.exe') -NoProfile -ExecutionPolicy Bypass -File $run -Action stop -Role A
    }
    foreach ($name in $names) { [Environment]::SetEnvironmentVariable($name,$old[$name],'Process') }
}
