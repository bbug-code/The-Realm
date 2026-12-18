$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$game = Join-Path $root 'game'
function Assert-RealmPath([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path)) { throw "Missing $Path" }
}
foreach ($folder in 'game','source-art','documentation','tools','tests','builds\Windows') {
    Assert-RealmPath (Join-Path $root $folder)
}
foreach ($folder in 'characters','companions','world','quests','dialogue','romance','gameplay','animations','audio','interface','systems','localization') {
    Assert-RealmPath (Join-Path $game $folder)
}
foreach ($file in 'project.godot','export_presets.cfg','main.tscn','main.gd','default_bus_layout.tres','tests\state_test.gd','tests\content_test.gd') {
    Assert-RealmPath (Join-Path $game $file)
}
$files = Get-ChildItem -File -Recurse -LiteralPath $game | Where-Object {
    $_.Extension -in '.gd','.godot','.tscn','.tres','.cfg' -and $_.FullName -notmatch '[\\/]\.godot[\\/]'
}
foreach ($file in $files) {
    $source = [IO.File]::ReadAllText($file.FullName)
    foreach ($match in [regex]::Matches($source, 'res://([A-Za-z0-9_./-]+\.[A-Za-z0-9_]+)')) {
        Assert-RealmPath (Join-Path $game $match.Groups[1].Value)
    }
}
$preset = [IO.File]::ReadAllText((Join-Path $game 'export_presets.cfg'))
if (-not $preset.Contains('../builds/Windows/TheRealm.exe') -or -not $preset.Contains('binary_format/embed_pck=false')) {
    throw 'Windows export preset and output files disagree.'
}
$realm = [IO.File]::ReadAllText((Join-Path $game 'world\definitions\realm.tres'))
$regions = [regex]::Matches($realm, '"(\w+)": PackedStringArray\("(\w+)", "(\w+)"\)')
if ($regions.Count -ne 4) { throw 'Expected four territories of two towns each.' }
foreach ($region in $regions) {
    foreach ($town in 2,3) {
        Assert-RealmPath (Join-Path $game ('world/regions/{0}/{1}' -f $region.Groups[1].Value, $region.Groups[$town].Value))
    }
}
Assert-RealmPath (Join-Path $game 'world/landmarks/crownwatch_castle')
$docs = Join-Path $root 'documentation'
foreach ($name in 'Design.md','Technical-Plan.md','Preview.html') {
    $source = [IO.File]::ReadAllText((Join-Path $docs $name))
    foreach ($match in [regex]::Matches($source,'\]\((?!https?:|#)([^)]+)\)|["'']([^"'']+\.png)["'']')) {
        $target = $match.Groups[1].Value + $match.Groups[2].Value
        Assert-RealmPath (Join-Path $docs $target)
    }
}
foreach ($asset in 'maps/Realm.png','maps/Paper.png','characters/Evangeline.png') {
    $path = Join-Path $root "source-art/$asset"
    $stream = [IO.File]::OpenRead($path)
    try {
        $header = New-Object byte[] 8
        [void]$stream.Read($header,0,8)
        if ([BitConverter]::ToString($header) -ne '89-50-4E-47-0D-0A-1A-0A') { throw "Missing PNG data in $path. Check Git LFS." }
    } finally { $stream.Dispose() }
}
Write-Output "Static checks passed for $($files.Count) game files, world folders, local links and art."
