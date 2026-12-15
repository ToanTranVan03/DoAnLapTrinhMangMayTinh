param([int]$Port = 8080, [string]$Data = 'data', [string]$Bind = '0.0.0.0', [string]$TlsKeyStore = '', [string]$TlsTrustStore = '', [switch]$MutualTls)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
if (!(Test-Path -LiteralPath 'target/lan-transfer.jar')) { & "$PSScriptRoot/build.ps1" }
$taskTlsArgs = @()
if ($TlsKeyStore -or $TlsTrustStore -or $MutualTls) {
    if (!$TlsKeyStore -or !$TlsTrustStore) { throw 'Both -TlsKeyStore and -TlsTrustStore are required.' }
    if (!$env:LAN_TLS_PASSWORD) {
        $taskSecret = Read-Host 'TLS store password' -AsSecureString
        $taskSecretPtr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($taskSecret)
        try { $env:LAN_TLS_PASSWORD = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($taskSecretPtr) }
        finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($taskSecretPtr) }
    }
    $taskTlsArgs = @('--tls-keystore', $TlsKeyStore, '--tls-truststore', $TlsTrustStore, '--tls-client-auth', $MutualTls.IsPresent.ToString().ToLowerInvariant())
}
& java -jar target/lan-transfer.jar --port $Port --data $Data --bind $Bind @taskTlsArgs
if ($LASTEXITCODE -ne 0) { throw 'Node exited with an error' }
