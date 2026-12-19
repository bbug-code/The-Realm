[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [ValidateSet('Check','Editor','Play','Test','Build')]
    [string]$Action = 'Check',
    [string]$Godot = $env:GODOT4
)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$game = Join-Path $root 'game'
if ($Action -in 'Check','Test','Build') {
    & (Join-Path $root 'tests\Check-Project.ps1')
    if ($Action -eq 'Check') { return }
}
if (-not $Godot) {
    foreach ($name in 'Godot_v4.8-stable_win64_console.exe','godot4.exe','godot.exe') {
        $command = Get-Command $name -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
        if ($command) { $Godot = $command.Source; break }
    }
}
if (-not $Godot -or -not (Test-Path -LiteralPath $Godot -PathType Leaf)) {
    throw 'Godot 4.8 Standard was not found. Supply -Godot with a full path to its console EXE, or set GODOT4.'
}
$Godot = (Resolve-Path -LiteralPath $Godot).Path
function Invoke-RealmEngine([string[]]$Arguments) {
    $log = & $Godot --path $game @Arguments 2>&1
    $code = $LASTEXITCODE
    $log | ForEach-Object { Write-Output $_ }
    if ($code -ne 0 -or ($log -match 'SCRIPT ERROR:|Parse Error:|Failed to load script|ERROR:')) {
        throw "Godot failed ($code) while running $Arguments"
    }
}
if ($Action -eq 'Editor') { & $Godot --path $game --editor; return }
if ($Action -eq 'Play') { & $Godot --path $game; return }
Invoke-RealmEngine -Arguments @('--headless','--import')
Invoke-RealmEngine -Arguments @('--headless','--script','res://tests/state_test.gd')
Invoke-RealmEngine -Arguments @('--headless','--script','res://tests/content_test.gd')
Invoke-RealmEngine -Arguments @('--headless','--script','res://tests/map_test.gd')
Invoke-RealmEngine -Arguments @('--headless','--script','res://tests/chapter_test.gd')
Invoke-RealmEngine -Arguments @('--headless','--script','res://tests/route_test.gd')
Invoke-RealmEngine -Arguments @('--headless','--quit-after','6')
if ($Action -eq 'Build') {
    $output = Join-Path $root 'builds\Windows'
    [void][IO.Directory]::CreateDirectory($output)
    $exe = Join-Path $output 'TheRealm.exe'
    $pck = Join-Path $output 'TheRealm.pck'
    Invoke-RealmEngine -Arguments @('--headless','--export-release','Windows Desktop',$exe)
    foreach ($file in @($exe,$pck)) {
        if ((Get-Item -LiteralPath $file).Length -eq 0) { throw "Empty build artifact $file" }
    }
    Write-Output "Local Windows export ready in $output"
}
