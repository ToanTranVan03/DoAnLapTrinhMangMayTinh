[CmdletBinding()]
param([Parameter(Mandatory)][ValidateRange(1,17)][int]$Shot, [switch]$CheckOnly,
      [string]$WiresharkDir = (Join-Path $env:ProgramFiles 'Wireshark'))
$ErrorActionPreference = 'Stop'
$shots = @(
    @('evidence/ws-midterm-01/01-udp-discovery.pcapng','','udp && udp.port == 60180',3,'f48087b67af1886be9176079833331bfbb96e10311788b19a59e92786c08a4e3'),
    @('evidence/ws-midterm-02/04-multisource.pcapng','tcp.port==19481-19482,http','tcp.stream == 0 && frame.number <= 4',2,'068e72893a253c2dbc66b9e679eb2e4966481ca6a4fa60bff3a6e60a1edff1cb'),
    @('evidence/ws-midterm-02/04-multisource.pcapng','tcp.port==19481-19482,http','frame.number in {4,8}',8,'068e72893a253c2dbc66b9e679eb2e4966481ca6a4fa60bff3a6e60a1edff1cb'),
    @('evidence/ws-midterm-02/04-multisource.pcapng','tcp.port==19481-19482,http','frame.number in {10,14}',14,'068e72893a253c2dbc66b9e679eb2e4966481ca6a4fa60bff3a6e60a1edff1cb'),
    @('evidence/ws-midterm-02/04-multisource.pcapng','tcp.port==19481-19482,http','frame.number in {37,43}',43,'068e72893a253c2dbc66b9e679eb2e4966481ca6a4fa60bff3a6e60a1edff1cb'),
    @('evidence/ws-midterm-02/04-multisource.pcapng','tcp.port==19481-19482,http','frame.number in {50,204}',204,'068e72893a253c2dbc66b9e679eb2e4966481ca6a4fa60bff3a6e60a1edff1cb'),
    @('evidence/ws-midterm-02/04-multisource.pcapng','tcp.port==19481-19482,http','http.request && http.request.uri contains "/peer/chunk"',61,'068e72893a253c2dbc66b9e679eb2e4966481ca6a4fa60bff3a6e60a1edff1cb'),
    @('evidence/ws-midterm-02/05-failover.pcapng','tcp.port==19481-19482,http','frame.number in {195,196,256,257,275,276,287,357}',287,'430c4797322e1131e0c95a986e51b00dbd37126bba35f09ccfb0f47690e46dd3'),
    @('evidence/ws-midterm-02/05-failover.pcapng','tcp.port==19481-19482,http','frame.number in {368,369,372,373,386,387,388,389}',389,'430c4797322e1131e0c95a986e51b00dbd37126bba35f09ccfb0f47690e46dd3'),
    @('evidence/ws-midterm-02/05-failover.pcapng','tcp.port==19481-19482,http','frame.number in {424,551}',551,'430c4797322e1131e0c95a986e51b00dbd37126bba35f09ccfb0f47690e46dd3'),
    @('evidence/ws-midterm-02/05-failover.pcapng','tcp.port==19481-19482,http','frame.number in {594,596,676,678,758,794}',758,'430c4797322e1131e0c95a986e51b00dbd37126bba35f09ccfb0f47690e46dd3'),
    @('evidence/tls15/http.pcapng','tcp.port==19581,http','http.request',22,'126eaa59155a80127926dc1e747215084cd17b537055161859e61c334a583c4f'),
    @('evidence/tls15/https.pcapng','tcp.port==19582,tls','tcp.stream == 0 && (tls.handshake.type == 1 || tls.handshake.type == 2)',6,'83c7eef8aaf13f774feb98ced6ae7400e87a3aa5b6ff3f3df370de93daa90ac9'),
    @('evidence/tls15/https.pcapng','tcp.port==19582,tls','tcp.stream == 0 && tls.record.opaque_type == 23',10,'83c7eef8aaf13f774feb98ced6ae7400e87a3aa5b6ff3f3df370de93daa90ac9'),
    @('evidence/tls15/mtls.pcapng','tcp.port==19583,tls','tcp.stream == 0 && frame.number in {4,6,16,19}',16,'3147539e04471aa3afeddf800e915be548993f4495130742db85c64c9cbf3471'),
    @('evidence/tls15/mtls.pcapng','tcp.port==19583,tls','tcp.stream == 1 && tls.handshake.type in {1,2}',25,'3147539e04471aa3afeddf800e915be548993f4495130742db85c64c9cbf3471'),
    @('evidence/tls15/mtls.pcapng','tcp.port==19583,tls','tcp.stream == 2 && tls.handshake.type in {1,2}',50,'3147539e04471aa3afeddf800e915be548993f4495130742db85c64c9cbf3471')
)
$path, $decode, $filter, $frame, $hash = $shots[$Shot-1]
$file = Join-Path $PSScriptRoot $path
if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $hash) { throw 'Unexpected capture. Check the file and run number.' }
$options = @('-n','-r',$file)
if ($decode) { $options += @('-d',$decode) }
$options += @('-Y',$filter.Replace('"','\"'))
$frames = & (Join-Path $WiresharkDir 'tshark.exe') @options -T fields -e frame.number
if ($LASTEXITCODE -ne 0 -or @($frames) -notcontains "$frame") { throw "Frame $frame not found" }
Write-Output "Shot $Shot | frame $frame | $filter"
if (!$CheckOnly) {
    $options += @('-g',"$frame")
    $quoted = foreach ($v in $options) { '"' + $v + '"' }
    Start-Process -FilePath (Join-Path $WiresharkDir 'Wireshark.exe') -ArgumentList ($quoted -join ' ')
}
