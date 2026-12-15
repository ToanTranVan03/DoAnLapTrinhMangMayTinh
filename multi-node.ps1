param([ValidateSet('quick','matrix','compare','recovery','edges','protocol','all')][string]$Group='quick')
$ErrorActionPreference='Stop'
$python=Join-Path $HOME '.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe'
if(!(Test-Path -LiteralPath $python)){ $python=(Get-Command python.exe).Source }
if(!(Test-Path -LiteralPath "$PSScriptRoot\target\lan-transfer.jar")){throw 'Build the project first with .\build.ps1'}
& $python -B -X utf8 -u "$PSScriptRoot\multi-node.py" $Group
if($LASTEXITCODE -ne 0){throw 'Check console and benchmark-results for incomplete tests.'}
