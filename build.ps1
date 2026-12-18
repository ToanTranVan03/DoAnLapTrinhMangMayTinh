param([switch]$Test)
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
New-Item -ItemType Directory -Force -Path 'target/classes' | Out-Null
$sources = @(Get-ChildItem -LiteralPath 'src/main/java' -Recurse -Filter '*.java' | ForEach-Object FullName)
& $compiler --release 21 -encoding UTF-8 -d target/classes @sources
if ($LASTEXITCODE -ne 0) { throw 'Java compilation failed' }
Copy-Item -Path 'src/main/resources/*' -Destination 'target/classes' -Recurse -Force
& $packager --create --file target/lan-transfer.jar --main-class vn.doan.laptrinhmang.Main -C target/classes .
if ($LASTEXITCODE -ne 0) { throw 'JAR packaging failed' }
Write-Host 'Built target/lan-transfer.jar'
if ($Test) {
    New-Item -ItemType Directory -Force -Path 'target/test-classes' | Out-Null
    $tests = @(Get-ChildItem -LiteralPath 'src/test/java' -Recurse -Filter '*.java' | ForEach-Object FullName)
    & $compiler --release 21 -encoding UTF-8 -cp target/classes -d target/test-classes @tests
    if ($LASTEXITCODE -ne 0) { throw 'Test compilation failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes' vn.doan.laptrinhmang.IntegrationTest
    if ($LASTEXITCODE -ne 0) { throw 'Integration tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes' vn.doan.laptrinhmang.NetworkExtensionTest
    if ($LASTEXITCODE -ne 0) { throw 'Network extension tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes' vn.doan.laptrinhmang.SecurityLifecycleTest
    if ($LASTEXITCODE -ne 0) { throw 'Security and lifecycle tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes' vn.doan.laptrinhmang.TransferOptimizationTest
    if ($LASTEXITCODE -ne 0) { throw 'Transfer optimization tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes' vn.doan.laptrinhmang.DeploymentTest
    if ($LASTEXITCODE -ne 0) { throw 'Deployment tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes' vn.doan.laptrinhmang.ObservabilityTest
    if ($LASTEXITCODE -ne 0) { throw 'Observability tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes' vn.doan.laptrinhmang.AcceptanceRegressionTest
    if ($LASTEXITCODE -ne 0) { throw 'Acceptance regression tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes' vn.doan.laptrinhmang.FilePickerTest
    if ($LASTEXITCODE -ne 0) { throw 'File picker tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes' vn.doan.laptrinhmang.DeviceRegistryTest
    if ($LASTEXITCODE -ne 0) { throw 'Device registry tests failed' }
    & (Join-Path $jdkBin 'java.exe') -cp 'target/classes;target/test-classes' vn.doan.laptrinhmang.PairingTest
    if ($LASTEXITCODE -ne 0) { throw 'Pairing tests failed' }
}
