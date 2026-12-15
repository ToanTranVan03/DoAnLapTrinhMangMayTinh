param(
    [ValidateRange(1,512)][int]$SizeMiB = 64,
    [ValidateRange(1024,65533)][int]$FirstPort = 8081,
    [switch]$SmokeTest
)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$jarFile = Join-Path $PSScriptRoot 'target/lan-transfer.jar'
if (!(Test-Path -LiteralPath $jarFile)) { & "$PSScriptRoot/build.ps1" }
$javaCandidates = @()
if ($env:JAVA_HOME) { $javaCandidates += (Join-Path $env:JAVA_HOME 'bin/java.exe') }
$jdkParent = Join-Path $env:ProgramFiles 'Java'
if (Test-Path -LiteralPath $jdkParent) {
    $javaCandidates += @(Get-ChildItem -LiteralPath $jdkParent -Directory |
        Sort-Object { [int]([regex]::Match($_.Name, '\d+').Value) } -Descending |
        ForEach-Object { Join-Path $_.FullName 'bin/java.exe' })
}
$javaExe = $javaCandidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
if (!$javaExe) { $javaExe = (Get-Command java -ErrorAction Stop).Source }
foreach ($port in @($FirstPort, ($FirstPort + 1), ($FirstPort + 2))) {
    $probe = [Net.Sockets.TcpListener]::new([Net.IPAddress]::Loopback, $port)
    try { $probe.Start() } catch { throw "Port $port is busy. Stop the old node or choose -FirstPort." }
    finally { $probe.Stop() }
}
$sessionName = (Get-Date -Format 'yyyyMMdd-HHmmss') + '-' + [Guid]::NewGuid().ToString('N').Substring(0,6)
$sessionDir = Join-Path $PSScriptRoot ('demo-data/' + $sessionName)
New-Item -ItemType Directory -Path $sessionDir -Force | Out-Null
$sampleFile = Join-Path $sessionDir 'sample-demo.bin'
$random = [Random]::new(2026)
$buffer = New-Object byte[] (1024 * 1024)
$stream = [IO.File]::Create($sampleFile)
try { for ($i = 0; $i -lt $SizeMiB; $i++) { $random.NextBytes($buffer); $stream.Write($buffer, 0, $buffer.Length) } }
finally { $stream.Dispose() }
$nodes = @(
    [pscustomobject]@{ Name='A'; Port=$FirstPort; Data=(Join-Path $sessionDir 'source-a'); Process=$null; Starts=0 },
    [pscustomobject]@{ Name='B'; Port=($FirstPort+1); Data=(Join-Path $sessionDir 'source-b'); Process=$null; Starts=0 },
    [pscustomobject]@{ Name='R'; Port=($FirstPort+2); Data=(Join-Path $sessionDir 'receiver'); Process=$null; Starts=0 }
)
foreach ($source in $nodes[0..1]) {
    $sharedDir = Join-Path $source.Data 'shared'
    New-Item -ItemType Directory -Path $sharedDir -Force | Out-Null
    Copy-Item -LiteralPath $sampleFile -Destination (Join-Path $sharedDir 'sample-demo.bin')
}
function Start-DemoNode($node) {
    $node.Starts++
    New-Item -ItemType Directory -Path $node.Data -Force | Out-Null
    $argsList = @('-jar', ('"' + $jarFile + '"'), '--port', [string]$node.Port,
        '--data', ('"' + $node.Data + '"'), '--bind', '127.0.0.1')
    $node.Process = Start-Process -FilePath $javaExe -ArgumentList $argsList -PassThru -WindowStyle Hidden `
        -WorkingDirectory $PSScriptRoot `
        -RedirectStandardOutput (Join-Path $node.Data ("run-$($node.Starts).log")) `
        -RedirectStandardError (Join-Path $node.Data ("error-$($node.Starts).log"))
    $timer = [Diagnostics.Stopwatch]::StartNew()
    while ($true) {
        if ($node.Process.HasExited) { throw "Node $($node.Name) exited. See $($node.Data)/error-$($node.Starts).log" }
        try {
            $null = Invoke-RestMethod -Uri "http://127.0.0.1:$($node.Port)/peer/catalog" -TimeoutSec 2
            break
        } catch {
            if ($timer.Elapsed.TotalSeconds -gt 45) { throw "Node $($node.Name) did not become ready." }
            Start-Sleep -Milliseconds 200
        }
    }
}
function Stop-DemoNode($node) {
    # Only Process handles created by this script are stopped; no PID/name scanning.
    if ($node.Process -and !$node.Process.HasExited) {
        $node.Process.Kill()
        if (!$node.Process.WaitForExit(10000)) { throw "Node $($node.Name) did not stop." }
    }
}
function Admin-Headers($node) {
    $page = Invoke-WebRequest -UseBasicParsing -Uri "http://127.0.0.1:$($node.Port)/" -TimeoutSec 5
    $tokenMatch = [regex]::Match($page.Content, 'const\s+TOKEN\s*=\s*["'']([^"'']+)["'']')
    if (!$tokenMatch.Success) { throw 'Dashboard token not found.' }
    return @{ 'X-Lan-Token'=$tokenMatch.Groups[1].Value }
}
try {
    foreach ($node in $nodes) { Start-DemoNode $node }
    $receiver = $nodes[2]
    $receiverUrl = "http://127.0.0.1:$($receiver.Port)"
    $headers = Admin-Headers $receiver
    $discovered = Invoke-RestMethod -Uri "$receiverUrl/api/discover-peers" -Method Post -Headers $headers `
        -Body @{ports=($FirstPort.ToString() + '-' + ($FirstPort+2).ToString())} -TimeoutSec 10
    foreach ($expectedPeer in @("http://127.0.0.1:$($nodes[0].Port)", "http://127.0.0.1:$($nodes[1].Port)")) {
        if (!(@($discovered.peers) -contains $expectedPeer)) { throw "UDP discovery did not find demo source $expectedPeer." }
    }
    $peerList = "http://127.0.0.1:$($nodes[0].Port)`nhttp://127.0.0.1:$($nodes[1].Port)"
    $null = Invoke-RestMethod -Uri "$receiverUrl/api/peers" -Method Post -Headers $headers -Body @{peers=$peerList} -TimeoutSec 10
    $catalog = Invoke-RestMethod -Uri "$receiverUrl/api/discover" -Method Post -Headers $headers -Body @{} -TimeoutSec 30
    $sample = @($catalog.files | Where-Object { $_.name -eq 'sample-demo.bin' })[0]
    if (!$sample -or @($sample.sources).Count -ne 2) { throw 'Expected the sample file on both sources.' }
    Write-Host "Demo ready. Sample: $SizeMiB MiB. SHA-256: $($sample.id)"
    foreach ($node in $nodes) { Write-Host "Node $($node.Name): http://localhost:$($node.Port)" }
    Write-Host "Session data: $sessionDir"
    if ($SmokeTest) {
        $null = Invoke-RestMethod -Uri "$receiverUrl/api/download" -Method Post -Headers $headers -Body @{id=$sample.id} -TimeoutSec 10
        $timer = [Diagnostics.Stopwatch]::StartNew()
        do {
            $status = Invoke-RestMethod -Uri "$receiverUrl/api/status" -Headers $headers -TimeoutSec 10
            $job = @($status.jobs | Where-Object { $_.id -eq $sample.id })[0]
            if ($job.state -eq 'ERROR') { throw $job.message }
            if ($timer.Elapsed.TotalSeconds -gt 90) { throw 'Demo download timed out.' }
            if ($job.state -ne 'COMPLETED') { Start-Sleep -Milliseconds 150 }
        } while ($job.state -ne 'COMPLETED')
        $outputHash = (Get-FileHash -LiteralPath $job.output -Algorithm SHA256).Hash.ToLowerInvariant()
        $sourceHash = (Get-FileHash -LiteralPath $sampleFile -Algorithm SHA256).Hash.ToLowerInvariant()
        $usedSources = @($job.sources.PSObject.Properties | Where-Object { $_.Value -gt 0 })
        if ($outputHash -ne $sourceHash -or $outputHash -ne $sample.id -or $usedSources.Count -ne 2) {
            throw 'Hash or two-source contribution verification failed.'
        }
        $cleanup = Invoke-RestMethod -Uri "$receiverUrl/api/cleanup" -Method Post -Headers $headers -Body @{id=$sample.id} -TimeoutSec 15
        if ($cleanup.removedChunks -ne $SizeMiB) { throw 'Completed transfer cleanup did not remove the expected blocks.' }
        Stop-DemoNode $nodes[0]
        Start-DemoNode $nodes[0]
        $restartedCatalog = Invoke-RestMethod -Uri "http://127.0.0.1:$($nodes[0].Port)/peer/catalog" -TimeoutSec 5
        if (!(@($restartedCatalog | Where-Object { $_.id -eq $sample.id }).Count)) { throw 'Source did not restore its shared sample.' }
        Stop-DemoNode $receiver
        Start-DemoNode $receiver
        $headers = Admin-Headers $receiver
        $restoredStatus = Invoke-RestMethod -Uri "$receiverUrl/api/status" -Headers $headers -TimeoutSec 10
        $restoredJob = @($restoredStatus.jobs | Where-Object { $_.id -eq $sample.id })[0]
        if (!$restoredJob -or $restoredJob.state -ne 'COMPLETED') { throw 'Receiver did not restore its completed file.' }
        [pscustomobject]@{ result='PASS'; sampleMiB=$SizeMiB; id=$sample.id; sources=$job.sources;
            output=$job.output; downloadAndRestartSeconds=$timer.Elapsed.TotalSeconds; udpDiscovery='PASS'; cleanup='PASS'; sourceRestart='PASS'; receiverRestart='PASS'; environment='3 JVMs, loopback, not physical LAN' } |
            ConvertTo-Json -Depth 6 | Set-Content -LiteralPath (Join-Path $sessionDir 'smoke-result.json') -Encoding UTF8
        Write-Host 'PASS: three JVMs, two sources, matching SHA-256, source/receiver restart. Stopping demo processes.'
    } else {
        Write-Host 'Open node R, click Find files / Tai tep. Press A or B here to toggle a source.'
        Write-Host 'Press R to stop/restart the receiver with its saved data.'
        Write-Host 'After restarting R, refresh its browser page (F5), then click Resume.'
        Write-Host 'Press Q to stop all demo nodes. Data and logs are kept.'
        while ($true) {
            $choice = Read-Host 'A / B / R / Q'
            if ([string]::IsNullOrWhiteSpace($choice) -or $choice.Trim().ToUpperInvariant() -eq 'Q') { break }
            $selected = $nodes | Where-Object { $_.Name -eq $choice.Trim().ToUpperInvariant() } | Select-Object -First 1
            if (!$selected) { continue }
            try {
                if ($selected.Process.HasExited) { Start-DemoNode $selected; Write-Host "Node $choice restarted." }
                else { Stop-DemoNode $selected; Write-Host "Node $choice stopped." }
            } catch { Write-Warning $_.Exception.Message }
        }
    }
} finally {
    foreach ($node in $nodes) { Stop-DemoNode $node }
}
