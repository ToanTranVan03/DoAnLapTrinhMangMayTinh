param(
    [Parameter(Mandatory=$true)][ValidatePattern('^[a-zA-Z0-9_-]{1,40}$')][string]$NodeName,
    [string[]]$IpAddresses = @('127.0.0.1'),
    [string[]]$DnsNames = @('localhost'),
    [string[]]$TrustCertificate = @()
)
$ErrorActionPreference = 'Stop'
# No global trust changes. Each node has its own private key and peer truststore.
$taskKeytool = $null
if ($env:JAVA_HOME) { $taskKeytool = Join-Path $env:JAVA_HOME 'bin/keytool.exe' }
if (!$taskKeytool -or !(Test-Path -LiteralPath $taskKeytool)) {
    $taskCommand = Get-Command keytool -ErrorAction SilentlyContinue
    if ($taskCommand) { $taskKeytool = $taskCommand.Source }
    else {
        $taskJdks = Get-ChildItem -LiteralPath "$env:ProgramFiles/Java" -Directory | Sort-Object Name -Descending
        $taskKeytool = $taskJdks | ForEach-Object { Join-Path $_.FullName 'bin/keytool.exe' } | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
    }
}
if (!$taskKeytool) { throw 'A full JDK with keytool is required.' }
$taskCertificateFiles = @($TrustCertificate | ForEach-Object { (Get-Item -LiteralPath $_ -ErrorAction Stop).FullName })
$taskSan = @('dns:localhost', 'ip:127.0.0.1')
foreach ($taskIp in $IpAddresses) {
    $taskParsedIp = [System.Net.IPAddress]::Parse($taskIp)
    $taskSan += 'ip:' + $taskParsedIp.ToString()
}
foreach ($taskDns in $DnsNames) {
    if ($taskDns -notmatch '^[a-zA-Z0-9.-]+$') { throw "Invalid DNS name: $taskDns" }
    $taskSan += 'dns:' + $taskDns
}
$taskSan = ($taskSan | Select-Object -Unique) -join ','
$taskTlsDir = Join-Path $PSScriptRoot ('.tls/' + $NodeName)
if (Test-Path -LiteralPath $taskTlsDir) { throw 'Node directory already exists. Use a new node name; existing keys are never overwritten.' }
if (!$env:LAN_TLS_PASSWORD) {
    $taskSecret = Read-Host 'Password for this node keystore and truststore (at least 6 characters)' -AsSecureString
    $taskSecretPtr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($taskSecret)
    try { $env:LAN_TLS_PASSWORD = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($taskSecretPtr) }
    finally { [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($taskSecretPtr) }
}
if ($env:LAN_TLS_PASSWORD.Length -lt 6) { throw 'LAN_TLS_PASSWORD must contain at least 6 characters.' }
New-Item -ItemType Directory -Path $taskTlsDir -Force | Out-Null
$taskKey = Join-Path $taskTlsDir 'node.p12'
$taskTrust = Join-Path $taskTlsDir 'trusted.p12'
$taskCert = Join-Path $taskTlsDir 'node.cer'
& $taskKeytool -genkeypair -alias node -keyalg RSA -keysize 2048 -validity 365 -dname "CN=$NodeName" -ext "SAN=$taskSan" -storetype PKCS12 -keystore $taskKey -storepass:env LAN_TLS_PASSWORD -keypass:env LAN_TLS_PASSWORD
if ($LASTEXITCODE -ne 0) { throw 'Key generation failed.' }
& $taskKeytool -exportcert -rfc -alias node -keystore $taskKey -storepass:env LAN_TLS_PASSWORD -file $taskCert
if ($LASTEXITCODE -ne 0) { throw 'Certificate export failed.' }
$taskAllCerts = @($taskCert) + $taskCertificateFiles
for ($taskIndex = 0; $taskIndex -lt $taskAllCerts.Count; $taskIndex++) {
    & $taskKeytool -importcert -noprompt -alias "peer-$taskIndex" -file $taskAllCerts[$taskIndex] -keystore $taskTrust -storetype PKCS12 -storepass:env LAN_TLS_PASSWORD
    if ($LASTEXITCODE -ne 0) { throw 'Certificate import failed.' }
}
Write-Host "Created $taskTlsDir"
Write-Host 'Share node.cer with trusted peers. Keep node.p12 and its password private.'
Write-Host 'Run with --tls-keystore <node.p12> --tls-truststore <trusted.p12> and LAN_TLS_PASSWORD set in that terminal.'
