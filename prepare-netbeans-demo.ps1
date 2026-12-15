# Run before starting the NetBeans nodes. Never overwrite existing demo data.
[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$roots = foreach ($role in 'A','B','R') { Join-Path $PSScriptRoot "data-netbeans-$role" }
foreach ($root in $roots) {
    if (Test-Path -LiteralPath $root) { throw "Existing data preserved: $root. Check it before reusing this demo." }
}
$a = Join-Path $roots[0] 'shared/sample-128MiB.bin'
$b = Join-Path $roots[1] 'shared/sample-128MiB.bin'
foreach ($root in $roots) { New-Item -ItemType Directory -Path $root | Out-Null }
foreach ($root in $roots[0..1]) { New-Item -ItemType Directory -Path (Join-Path $root 'shared') | Out-Null }

$rng = [Security.Cryptography.RandomNumberGenerator]::Create()
try {
    $stream = [IO.File]::Open($a, 'CreateNew', 'Write', 'None')
    try {
        $buffer = New-Object byte[] 1MB
        for ($i=0; $i -lt 128; $i++) {
            $rng.GetBytes($buffer)
            $stream.Write($buffer,0,$buffer.Length)
        }
    } finally { $stream.Dispose() }
} finally { $rng.Dispose() }
[IO.File]::Copy($a,$b,$false)
$hashA = (Get-FileHash -LiteralPath $a -Algorithm SHA256).Hash
$hashB = (Get-FileHash -LiteralPath $b -Algorithm SHA256).Hash
if ((Get-Item -LiteralPath $a).Length -ne 128MB -or $hashA -ne $hashB) { throw 'Sample verification failed' }

function Write-NewDemoFile([string]$name, [string[]]$lines) {
    $file = [IO.File]::Open((Join-Path $roots[2] $name), 'CreateNew', 'Write', 'None')
    try {
        foreach ($line in $lines) {
            $bytes = [Text.Encoding]::ASCII.GetBytes($line + [Environment]::NewLine)
            $file.Write($bytes,0,$bytes.Length)
        }
    } finally { $file.Dispose() }
}
Write-NewDemoFile 'peers.txt' @('http://127.0.0.1:8081','http://127.0.0.1:8082')
Write-NewDemoFile 'settings.properties' @('downloadLimitKiB=1024','scheduler=round-robin')
Write-Host "A: $a SHA256=$hashA"
Write-Host "B: $b SHA256=$hashB"
Write-Host "R: $($roots[2]) - 1024 KiB/s, round-robin. No nodes started."
