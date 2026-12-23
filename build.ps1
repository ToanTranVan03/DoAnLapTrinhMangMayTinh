param([switch]$Test, [switch]$Offline)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
# Oracle's javapath may omit jar. Find a full installed JDK without changing PATH.
$jdkCandidates = @()
if ($env:JAVA_HOME) { $jdkCandidates += (Join-Path $env:JAVA_HOME 'bin') }
$compilerCommand = Get-Command javac -ErrorAction SilentlyContinue
if ($compilerCommand) {
    $jdkCandidates += (Split-Path -Parent $compilerCommand.Source)
    $compilerItem = Get-Item -LiteralPath $compilerCommand.Source
    foreach ($linkTarget in $compilerItem.Target) {
        if ($linkTarget) { $jdkCandidates += (Split-Path -Parent $linkTarget) }
    }
}
$jdkParent = Join-Path $env:ProgramFiles 'Java'
if (Test-Path -LiteralPath $jdkParent) {
    $installed = Get-ChildItem -LiteralPath $jdkParent -Directory | Sort-Object { [int]([regex]::Match($_.Name, '\d+').Value) } -Descending
    $jdkCandidates += @($installed | ForEach-Object { Join-Path $_.FullName 'bin' })
}
$jdkBin = $jdkCandidates | Where-Object { (Test-Path -LiteralPath (Join-Path $_ 'javac.exe')) -and (Test-Path -LiteralPath (Join-Path $_ 'jar.exe')) } | Select-Object -First 1
if (!$jdkBin) { throw 'A full JDK 21+ is required. Set JAVA_HOME to its installation folder.' }
$compiler = Join-Path $jdkBin 'javac.exe'
$packager = Join-Path $jdkBin 'jar.exe'
if (!(Test-Path -LiteralPath $compiler) -or !(Test-Path -LiteralPath $packager)) { throw 'A full JDK 21+ is required' }
# Reuse verified dependencies outside target before requesting the network after Clean.
function Copy-CachedDependency([string]$relativePath, [string]$destination, [string]$expectedHash) {
    $repositories = @()
    if ($env:LAN_TRANSFER_MAVEN_REPOSITORY) { $repositories += $env:LAN_TRANSFER_MAVEN_REPOSITORY }
    $repositories += (Join-Path ([Environment]::GetFolderPath('UserProfile')) '.m2/repository')
    $repositories += (Join-Path $PSScriptRoot '.build/maven-repository')
    foreach ($repository in $repositories) {
        $candidate = Join-Path $repository $relativePath
        if ((Test-Path -LiteralPath $candidate -PathType Leaf) -and
            ((Get-FileHash -LiteralPath $candidate -Algorithm SHA256).Hash.ToLowerInvariant() -eq $expectedHash)) {
            Copy-Item -LiteralPath $candidate -Destination $destination
            return $true
        }
    }
    return $false
}
$bcVersion = '1.87'
$bcJar = "target/lib/bcprov-jdk18on-$bcVersion.jar"
$bcExpected = '12d2d3dd82a9ec15e92ec7c7943ee64f6097c6dc12c07e984f1693b77565b9aa'
New-Item -ItemType Directory -Force -Path 'target/lib' | Out-Null
if (!(Test-Path -LiteralPath $bcJar) -and !(Copy-CachedDependency "org/bouncycastle/bcprov-jdk18on/$bcVersion/bcprov-jdk18on-$bcVersion.jar" $bcJar $bcExpected)) {
    if ($Offline) { throw 'Bouncy Castle is missing from the verified local Maven cache.' }
    Invoke-WebRequest -UseBasicParsing -Uri "https://repo.maven.apache.org/maven2/org/bouncycastle/bcprov-jdk18on/$bcVersion/bcprov-jdk18on-$bcVersion.jar" -OutFile $bcJar
}
if ((Get-FileHash -LiteralPath $bcJar -Algorithm SHA256).Hash.ToLowerInvariant() -ne $bcExpected) {
    throw 'Bouncy Castle checksum mismatch'
}
$sqliteVersion='3.55.0.0'
$sqliteJar="target/lib/sqlite-jdbc-$sqliteVersion.jar"
if (!(Test-Path -LiteralPath $sqliteJar) -and !(Copy-CachedDependency "org/xerial/sqlite-jdbc/$sqliteVersion/sqlite-jdbc-$sqliteVersion.jar" $sqliteJar 'e3c658125a6faf6399baa84bb4418c739f4eab8266be9648c0c1a0df97ec2c0f')) { if ($Offline) { throw 'SQLite is missing from the verified local Maven cache.' }; Invoke-WebRequest -UseBasicParsing -Uri "https://repo.maven.apache.org/maven2/org/xerial/sqlite-jdbc/$sqliteVersion/sqlite-jdbc-$sqliteVersion.jar" -OutFile $sqliteJar }
if ((Get-FileHash -LiteralPath $sqliteJar -Algorithm SHA256).Hash.ToLowerInvariant() -ne 'e3c658125a6faf6399baa84bb4418c739f4eab8266be9648c0c1a0df97ec2c0f') { throw 'SQLite checksum mismatch' }
New-Item -ItemType Directory -Force -Path 'target/classes' | Out-Null
$sources = @(Get-ChildItem -LiteralPath 'src/main/java' -Recurse -Filter '*.java' | ForEach-Object FullName)
& $compiler --release 21 -encoding UTF-8 -cp "target/lib/*" -d target/classes @sources
if ($LASTEXITCODE -ne 0) { throw 'Java compilation failed' }
Copy-Item -Path 'src/main/resources/*' -Destination 'target/classes' -Recurse -Force
$manifestLines = @('Manifest-Version: 1.0','Main-Class: vn.doan.laptrinhmang.Main',"Class-Path: lib/bcprov-jdk18on-$bcVersion.jar ", " lib/sqlite-jdbc-$sqliteVersion.jar",'','')
[IO.File]::WriteAllText((Join-Path $PWD 'target/application.mf'), ($manifestLines -join [char]10), [Text.Encoding]::ASCII)
& $packager --create --file target/lan-transfer.jar --manifest target/application.mf -C target/classes .
if ($LASTEXITCODE -ne 0) { throw 'JAR packaging failed' }
Write-Host 'Built target/lan-transfer.jar'
if ($Test) {
    # Expected negative tests may write stderr; the exit code remains authoritative.
    $ErrorActionPreference = 'Continue'
    New-Item -ItemType Directory -Force -Path 'target/test-classes' | Out-Null
    $tests = @(Get-ChildItem -LiteralPath 'src/test/java' -Recurse -Filter '*.java' | ForEach-Object FullName)
    & $compiler --release 21 -encoding UTF-8 -cp "target/classes;target/lib/*" -d target/test-classes @tests
    if ($LASTEXITCODE -ne 0) { throw 'Test compilation failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.IntegrationTest
    if ($LASTEXITCODE -ne 0) { throw 'Integration tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.NetworkExtensionTest
    if ($LASTEXITCODE -ne 0) { throw 'Network extension tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.SecurityLifecycleTest
    if ($LASTEXITCODE -ne 0) { throw 'Security and lifecycle tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.TransferOptimizationTest
    if ($LASTEXITCODE -ne 0) { throw 'Transfer optimization tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.DeploymentTest
    if ($LASTEXITCODE -ne 0) { throw 'Deployment tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.ObservabilityTest
    if ($LASTEXITCODE -ne 0) { throw 'Observability tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.AcceptanceRegressionTest
    if ($LASTEXITCODE -ne 0) { throw 'Acceptance regression tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.FilePickerTest
    if ($LASTEXITCODE -ne 0) { throw 'File picker tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.DeviceRegistryTest
    if ($LASTEXITCODE -ne 0) { throw 'Device registry tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.PairingTest
    if ($LASTEXITCODE -ne 0) { throw 'Pairing tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.Pairing32Test
    if ($LASTEXITCODE -ne 0) { throw 'Pairing 3.2 tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.QueueStoreTest
    if ($LASTEXITCODE -ne 0) { throw 'CK04 SQLite queue tests failed' }

    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.AdaptiveSchedulingTest
    if ($LASTEXITCODE -ne 0) { throw 'CK05 scheduling tests failed' }

    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.RealtimeEventsTest
    if ($LASTEXITCODE -ne 0) { throw 'Realtime event tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.SessionArchiveTest
    if ($LASTEXITCODE -ne 0) { throw 'SessionArchiveTest failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.ReplayIdentityTest
    if ($LASTEXITCODE -ne 0) { throw 'ReplayIdentityTest failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.RecorderConnectionTest
    if ($LASTEXITCODE -ne 0) { throw 'RecorderConnectionTest failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.GatewayMetadataTest
    if ($LASTEXITCODE -ne 0) { throw 'Gateway fetch metadata tests failed' }


    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.PortablePathTest
    if ($LASTEXITCODE -ne 0) { throw 'Portable path tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.DesktopEntryPointTest
    if ($LASTEXITCODE -ne 0) { throw 'Desktop entry tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.TlsCarrierRegressionTest
    if ($LASTEXITCODE -ne 0) { throw 'TLS carrier regression failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes;target/lib/*' vn.doan.laptrinhmang.DiscoveryEmptyTlsTest
    if ($LASTEXITCODE -ne 0) { throw 'Empty TLS discovery regression tests failed' }
}
