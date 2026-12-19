param(
    [Parameter(Mandatory=$true)][ValidateSet('menu','start','stop','stop-all','check','ip','learn','status','downloads')][string]$Action,
    [string]$Role = ''
)
$ErrorActionPreference = 'Stop'
try {
    $original = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..')).TrimEnd('\')
    $runRoot = $original
    if ($original -match '[^\x00-\x7F]') {
        # A junction supplies an ASCII image path for JVM DLL loading; it copies no data.
        $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
        $hash = [Security.Cryptography.SHA256]::Create()
        try {
            $userHash = ([BitConverter]::ToString($hash.ComputeHash([Text.Encoding]::UTF8.GetBytes($identity.User.Value)))).Replace('-','').Substring(0,12)
            $pathHash = ([BitConverter]::ToString($hash.ComputeHash([Text.Encoding]::UTF8.GetBytes($original)))).Replace('-','').Substring(0,24)
        } finally { $hash.Dispose() }
        $parents = @([IO.Path]::GetTempPath(), [Environment]::GetFolderPath('CommonDocuments'))
        $alias = $null
        foreach ($candidate in $parents) {
            if (!$candidate -or $candidate -match '[^\x00-\x7F]') { continue }
            try {
                $private = Join-Path $candidate ('LANTransferProRuntime-' + $userHash)
                if (Test-Path -LiteralPath $private) {
                    $entry = Get-Item -LiteralPath $private -Force
                    if ($entry.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Thu muc alias khong hop le' }
                    $owner = $entry.GetAccessControl([Security.AccessControl.AccessControlSections]::Owner).GetOwner([Security.Principal.SecurityIdentifier])
                    if ($owner.Value -ne $identity.User.Value) { throw 'Alias khong thuoc nguoi dung hien tai' }
                } else { [IO.Directory]::CreateDirectory($private) | Out-Null }
                $info = New-Object IO.DirectoryInfo($private)
                $acl = $info.GetAccessControl([Security.AccessControl.AccessControlSections]::Access)
                $acl.SetAccessRuleProtection($true,$false)
                foreach ($existing in @($acl.GetAccessRules($true,$false,[Security.Principal.SecurityIdentifier]))) { $acl.RemoveAccessRuleSpecific($existing) }
                $rule = New-Object Security.AccessControl.FileSystemAccessRule($identity.User,'FullControl','ContainerInherit,ObjectInherit','None','Allow')
                $acl.AddAccessRule($rule)
                $info.SetAccessControl($acl)
                $alias = Join-Path $private $pathHash
                if (Test-Path -LiteralPath $alias) {
                    $item = Get-Item -LiteralPath $alias -Force
                    $targets = @($item.Target)
                    if ($item.LinkType -ne 'Junction' -or $targets.Count -ne 1 -or [IO.Path]::GetFullPath($targets[0]).TrimEnd('\') -ine $original) {
                        throw 'Dich alias khong khop goi chay'
                    }
                } else { New-Item -ItemType Junction -Path $alias -Target $original | Out-Null }
                break
            } catch { $alias = $null }
        }
        if (!$alias) { throw 'Khong tao duoc alias runtime. Hay giai nen vao thu muc ca nhan co ten khong dau.' }
        $runRoot = $alias
    }
    Push-Location -LiteralPath $runRoot
    try {
        [Environment]::CurrentDirectory = $runRoot
        $java = Join-Path $runRoot 'runtime\bin\java.exe'
        if (!(Test-Path -LiteralPath $java)) { throw 'Hay giai nen toan bo ZIP, giu nguyen thu muc runtime.' }
        $javaArgs = @('-Dstdout.encoding=UTF-8','-Dstderr.encoding=UTF-8','-jar','app/launcher.jar',$Action)
        if ($Role) { $javaArgs += $Role }
        & $java @javaArgs
        $result = $LASTEXITCODE
    } finally { Pop-Location }
    exit $result
} catch {
    Write-Host ('LOI: ' + $_.Exception.Message)
    exit 1
}
