param(
    [Parameter(Mandatory=$true)][string]$SourceA,
    [Parameter(Mandatory=$true)][string]$SourceB,
    [Parameter(Mandatory=$true)][string]$FileId,
    [ValidateRange(1,20)][int]$Runs = 3,
    [ValidateRange(1,86400)][int]$TimeoutSeconds = 300,
    [ValidateRange(0,1048576)][int]$DownloadLimitKiB = 0,
    [ValidateSet('rarest-first','round-robin')][string]$Scheduler = 'rarest-first',
    [string]$Cases = 'a,b,ab',
    [string]$OutputDirectory = 'benchmark-results',
    [string]$TlsKeyStore = '',
    [string]$TlsTrustStore = ''
)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if (!(Test-Path -LiteralPath 'target/lan-transfer.jar')) { & "$PSScriptRoot/build.ps1" }
$taskJava = (Get-Command java -ErrorAction Stop).Source
if ($env:JAVA_HOME -and (Test-Path -LiteralPath (Join-Path $env:JAVA_HOME 'bin/java.exe'))) { $taskJava = Join-Path $env:JAVA_HOME 'bin/java.exe' }
$taskArgs = @('-cp','target/lan-transfer.jar','vn.doan.laptrinhmang.Benchmark','--source-a',$SourceA,'--source-b',$SourceB,'--id',$FileId,'--runs',"$Runs",'--timeout-seconds',"$TimeoutSeconds",'--limit-kib',"$DownloadLimitKiB",'--scheduler',$Scheduler,'--cases',$Cases,'--out',$OutputDirectory)
if ($TlsKeyStore -or $TlsTrustStore) {
    if (!$TlsKeyStore -or !$TlsTrustStore) { throw 'Both TLS keystore and truststore are required.' }
    if (!$env:LAN_TLS_PASSWORD) {
        $taskSecret = Read-Host 'TLS store password' -AsSecureString
        $taskSecretPtr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($taskSecret)
        try { $env:LAN_TLS_PASSWORD = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($taskSecretPtr) }
        finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($taskSecretPtr) }
    }
    $taskArgs += @('--tls-keystore',$TlsKeyStore,'--tls-truststore',$TlsTrustStore)
}
& $taskJava @taskArgs
if ($LASTEXITCODE -ne 0) { throw 'Benchmark failed or one or more trials did not pass. Inspect the results directory printed above.' }
