param([Parameter(Mandatory=$true)][string]$Output)
$ErrorActionPreference='Stop'
$Output=[IO.Path]::GetFullPath($Output)
New-Item -ItemType Directory -Path $Output -Force|Out-Null
$env:TEMP=Join-Path $Output 'temp';$env:TMP=$env:TEMP;$env:TMPDIR=$env:TEMP
New-Item -ItemType Directory -Path $env:TEMP -Force|Out-Null
$csc=Join-Path $env:WINDIR 'Microsoft.NET/Framework64/v4.0.30319/csc.exe'
& $csc /nologo /optimize+ /platform:x64 /target:winexe /r:System.Windows.Forms.dll /r:System.Drawing.dll /r:System.Web.Extensions.dll "/win32manifest:$PSScriptRoot/app.manifest" "/out:$Output/Burnout3VR.exe" "$PSScriptRoot/Model.cs" "$PSScriptRoot/ProfileTools.cs" "$PSScriptRoot/Appearance.cs" "$PSScriptRoot/Launcher.cs"
if($LASTEXITCODE){throw 'Launcher compilation failed'}
Copy-Item -LiteralPath "$PSScriptRoot/Burnout3VR.exe.config" -Destination "$Output/Burnout3VR.exe.config"

