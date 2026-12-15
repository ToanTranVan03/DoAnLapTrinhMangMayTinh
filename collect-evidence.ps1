param(
    [string]$Url = 'http://localhost:8080',
    [string]$OutputDirectory = 'evidence',
    [ValidatePattern('^[a-zA-Z0-9_-]{1,60}$')][string]$Label = 'session',
    [switch]$VerifyFiles
)
$ErrorActionPreference = 'Stop'
$taskUri = [Uri]$Url
if (!$taskUri.IsAbsoluteUri -or !$taskUri.IsLoopback -or $taskUri.Scheme -notin @('http','https') -or $taskUri.UserInfo -or $taskUri.Query -or $taskUri.Fragment -or $taskUri.AbsolutePath -ne '/') {
    throw 'Use the local node URL, for example http://localhost:8080 or https://localhost:8443.'
}
$taskBase = $taskUri.GetLeftPart([UriPartial]::Authority)
# The local dashboard provides this process token; do not write it into evidence files.
$taskPage = Invoke-WebRequest -UseBasicParsing -Uri ($taskBase + '/') -TimeoutSec 20
$taskMatch = [regex]::Match($taskPage.Content, 'const\s+TOKEN\s*=\s*["'']([^"'']+)["'']')
if (!$taskMatch.Success) { throw 'Local dashboard token was not found. Check the node URL.' }
$taskReport = Invoke-RestMethod -Uri ($taskBase + '/api/report') -Headers @{ 'X-Lan-Token' = $taskMatch.Groups[1].Value } -TimeoutSec 30
if ($taskReport.format -ne 'LANFILE-EVIDENCE/1') { throw 'Unsupported report format.' }
$taskVerification = @()
$taskRows = @()
foreach ($taskJob in $taskReport.jobs) {
    $taskResult = [ordered]@{ id = $taskJob.id; status = 'NotRequested'; expectedSha256 = $taskJob.id; actualSha256 = $null; byteLength = $null; matches = $null }
    if ($VerifyFiles) {
        if ($taskJob.state -ne 'COMPLETED') { $taskResult.status = 'NotCompleted' }
        else {
            try {
                $taskFile = Get-Item -LiteralPath $taskJob.output -ErrorAction Stop
                if ($taskFile.PSIsContainer) { throw 'Output is not a regular file.' }
                $taskResult.byteLength = $taskFile.Length
                $taskResult.actualSha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $taskFile.FullName).Hash.ToLowerInvariant()
                $taskResult.matches = $taskResult.actualSha256 -eq $taskJob.id -and $taskFile.Length -eq $taskJob.size
                $taskResult.status = if ($taskResult.matches) { 'Match' } else { 'Mismatch' }
            } catch { $taskResult.status = 'ReadError'; $taskResult['error'] = $_.Exception.Message }
        }
    }
    $taskVerification += [pscustomobject]$taskResult
    $taskCsvName = [string]$taskJob.name
    if ($taskCsvName -match '^[=+@\-\t\r\n]') { $taskCsvName = "'" + $taskCsvName }
    $taskRows += [pscustomobject][ordered]@{
        CollectedAt = $taskReport.collectedAt; Label = $Label; Id = $taskJob.id; Name = $taskCsvName
        State = $taskJob.state; FileBytes = $taskJob.size; ReceivedBytes = $taskJob.received
        DownloadedBytes = $taskJob.downloadedBytes; ActiveSeconds = [math]::Round($taskJob.activeMillis / 1000.0, 3)
        AverageMiBPerSecond = [math]::Round($taskJob.averageBytesPerSecond / 1048576.0, 6)
        FailedChunkRequests = $taskJob.failedRequests; Sources = ($taskJob.sources | ConvertTo-Json -Compress)
        Scheduler = $taskReport.node.settings.scheduler; DownloadLimitKiB = $taskReport.node.settings.downloadLimitKiB
        FileVerification = $taskResult.status; ActualSha256 = $taskResult.actualSha256
    }
}
$taskBundle = [ordered]@{ format = 'LANFILE-COLLECTION/1'; label = $Label; machine = $env:COMPUTERNAME; report = $taskReport; fileVerification = $taskVerification }
$taskFolderName = $Label + '-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '-' + [Guid]::NewGuid().ToString('N').Substring(0,8)
$taskOutput = Join-Path ([IO.Path]::GetFullPath($OutputDirectory)) $taskFolderName
New-Item -ItemType Directory -Path $taskOutput -ErrorAction Stop | Out-Null
$taskBundle | ConvertTo-Json -Depth 30 | Set-Content -LiteralPath (Join-Path $taskOutput 'evidence.json') -Encoding UTF8
if ($taskRows.Count) { $taskRows | Export-Csv -LiteralPath (Join-Path $taskOutput 'transfers.csv') -NoTypeInformation -Encoding UTF8 }
else { 'CollectedAt,Label,Id,Name,State,FileBytes,ReceivedBytes,DownloadedBytes,ActiveSeconds,AverageMiBPerSecond,FailedChunkRequests,Sources,Scheduler,DownloadLimitKiB,FileVerification,ActualSha256' | Set-Content -LiteralPath (Join-Path $taskOutput 'transfers.csv') -Encoding UTF8 }
Write-Output "Saved evidence: $taskOutput"
Write-Output ('Transfer rows: ' + $taskRows.Count + '; matched output files: ' + @($taskVerification | Where-Object status -eq 'Match').Count)
