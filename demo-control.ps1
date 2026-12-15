param([ValidateSet('Start','Status','Stop','StopA','StopB','StopR','StartA','StartB','StartR','RestartR')][string]$Action='Status')
$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$root=Join-Path $PSScriptRoot 'demo-data/product-live'
$statePath=Join-Path $root 'session.json'
function Save-State { $script:state | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $statePath -Encoding UTF8 }
function Get-Owned($n) {
 if (!$n.pid) { return $null }
 $p=Get-CimInstance Win32_Process -Filter ("ProcessId="+$n.pid) -ErrorAction SilentlyContinue
 if (!$p) { return $null }
 if ($p.Name -ne 'java.exe' -or !$p.CommandLine.Contains($n.data) -or !$p.CommandLine.Contains('lan-transfer.jar')) { throw 'PID belongs to another process; stop refused.' }
 $gp=Get-Process -Id $n.pid
 if ($gp.StartTime.ToUniversalTime().ToString('o') -ne $n.started) { throw 'PID was reused; stop refused.' }
 return $gp
}
function Stop-Node($name) {
 $n=$script:state.nodes.$name
 $p=Get-Owned $n
 if ($p) { Stop-Process -Id $p.Id; $p.WaitForExit() }
 $n.pid=0;Save-State
}
function Start-Node($name) {
 $n=$script:state.nodes.$name
 if (Get-Owned $n) { return }
 if (Get-NetTCPConnection -State Listen -LocalPort $n.port -ErrorAction SilentlyContinue) { throw "Port $($n.port) is in use." }
 New-Item -ItemType Directory -Force -Path $n.data | Out-Null
 $java=Join-Path $env:ProgramFiles 'Java/jdk-21/bin/java.exe'
 if (!(Test-Path -LiteralPath $java)) { $java=(Get-Command java -ErrorAction Stop).Source }
 $jar=Join-Path $PSScriptRoot 'target/lan-transfer.jar'
 $arguments='-jar "'+$jar+'" --port '+$n.port+' --bind 127.0.0.1 --data "'+$n.data+'"'
 $p=Start-Process -FilePath $java -ArgumentList $arguments -WorkingDirectory $PSScriptRoot -WindowStyle Hidden -PassThru -RedirectStandardOutput (Join-Path $n.data 'stdout.log') -RedirectStandardError (Join-Path $n.data 'stderr.log')
 $n.pid=$p.Id;$n.started=$p.StartTime.ToUniversalTime().ToString('o');Save-State
 $ready=$false
 for($i=0;$i -lt 60;$i++){
  try { $null=Invoke-WebRequest -UseBasicParsing -Uri $n.url -TimeoutSec 1;$ready=$true;break } catch { Start-Sleep -Milliseconds 250 }
 }
 if (!$ready) { throw "Node $name failed. Check $($n.data)/stderr.log" }
}
function Api($name,$route,$body) {
 $n=$script:state.nodes.$name
 $html=(Invoke-WebRequest -UseBasicParsing -Uri $n.url).Content
 $match=[regex]::Match($html,'const\s+TOKEN\s*=\s*["'']([^"'']+)["'']')
 if (!$match.Success) { throw 'Control token unavailable' }
 Invoke-RestMethod -Uri ($n.url+'/api/'+$route) -Method Post -Headers @{'X-Lan-Token'=$match.Groups[1].Value} -Body $body | Out-Null
}
if (!(Test-Path -LiteralPath $statePath)) {
 if ($Action -ne 'Start') { throw 'Run -Action Start first.' }
 if (!(Test-Path target/lan-transfer.jar)) { throw 'Run build.ps1 first.' }
 New-Item -ItemType Directory -Force -Path $root | Out-Null
 $nodes=[ordered]@{}
 foreach($pair in @(@('A',8081),@('B',8082),@('R',8083))) {
  $nodes[$pair[0]]=[ordered]@{port=$pair[1];url="http://127.0.0.1:$($pair[1])";data=(Join-Path $root $pair[0]);pid=0;started=''}
 }
 $script:state=[pscustomobject]@{nodes=[pscustomobject]$nodes;sample=(Join-Path $root 'source-A/sample-128MiB.bin');sha256=''}
 New-Item -ItemType Directory -Force -Path (Join-Path $root 'source-A'),(Join-Path $root 'source-B') | Out-Null
 $stream=[IO.File]::Create($state.sample)
 $rng=[Security.Cryptography.RandomNumberGenerator]::Create()
 try { $buffer=New-Object byte[] 1048576;for($i=0;$i -lt 128;$i++){ $rng.GetBytes($buffer);$stream.Write($buffer,0,$buffer.Length) } } finally { $stream.Dispose();$rng.Dispose() }
 Copy-Item -LiteralPath $state.sample -Destination (Join-Path $root 'source-B/sample-128MiB.bin')
 $state.sha256=(Get-FileHash -LiteralPath $state.sample -Algorithm SHA256).Hash.ToLowerInvariant()
 Save-State
} else { $script:state=Get-Content -LiteralPath $statePath -Raw | ConvertFrom-Json }
switch ($Action) {
 'Start' {
  foreach($name in @('A','B','R')) { Start-Node $name }
  Api 'A' 'share' @{path=$state.sample}
  Api 'B' 'share' @{path=(Join-Path $root 'source-B/sample-128MiB.bin')}
  Api 'R' 'peers' @{peers="http://127.0.0.1:8081`nhttp://127.0.0.1:8082"}
  Api 'R' 'settings' @{downloadLimitKiB='1024';scheduler='round-robin'}
 }
 'Stop' { foreach($name in @('R','B','A')) { Stop-Node $name } }
 'RestartR' { Stop-Node 'R';Start-Node 'R' }
 'StopA' { Stop-Node 'A' }
 'StopB' { Stop-Node 'B' }
 'StopR' { Stop-Node 'R' }
 'StartA' { Start-Node 'A' }
 'StartB' { Start-Node 'B' }
 'StartR' { Start-Node 'R' }
}
foreach($name in @('A','B','R')) {
 $n=$state.nodes.$name
 $running=[bool](Get-Owned $n)
 [pscustomobject]@{Node=$name;URL=$n.url;PID=$n.pid;Running=$running;Data=$n.data}
}
Write-Host ("Sample: "+$state.sample)
Write-Host ("SHA-256: "+$state.sha256)
