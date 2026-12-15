param()
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
# Reuse the existing build and the complete recovery test suite first.
& "$PSScriptRoot/build.ps1" -Test
if ($env:JAVA_HOME -and (Test-Path -LiteralPath (Join-Path $env:JAVA_HOME 'bin/java.exe'))) {
    $evidenceJava = Join-Path $env:JAVA_HOME 'bin/java.exe'
} else { $evidenceJava = (Get-Command java -ErrorAction Stop).Source }
& $evidenceJava -cp 'target/classes;target/test-classes' vn.doan.laptrinhmang.MidtermEvidence
if ($LASTEXITCODE -ne 0) { throw 'Midterm evidence generation failed' }
