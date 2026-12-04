# Polish translation installer for Thief: The Dark Project Remastered (Windows).
# Usage (normally via ZAINSTALUJ.bat / PRZYWROC.bat):
#   powershell -NoProfile -ExecutionPolicy Bypass -File patch.ps1 install [GAME_DIR]
#   powershell -NoProfile -ExecutionPolicy Bypass -File patch.ps1 restore [GAME_DIR]
# Same logic and same backup folder as patch.py (Linux), so either can undo the other.
param([string]$Mode = 'install', [string]$GameDir = '')

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem

$Here     = Split-Path -Parent $MyInvocation.MyCommand.Path
$Data     = (Get-Item -LiteralPath (Join-Path (Split-Path -Parent $Here) 'dane')).FullName
$GameName = 'Thief The Dark Project Remastered'
$Loc      = 'localization/loc_portuguese.txt'
$Backup   = 'polski_kopia_zapasowa'
$MapList  = 'mapy_dodane.txt'          # map files we added under <game>\res
$Utf8     = New-Object System.Text.UTF8Encoding($false)

function Say([string]$pl, [string]$en) { Write-Host $pl; Write-Host "  ($en)" -ForegroundColor DarkGray }
function Fail([string]$pl, [string]$en) {
    Write-Host "BŁĄD: $pl" -ForegroundColor Red; Write-Host "  (ERROR: $en)" -ForegroundColor DarkGray; exit 1
}

# ---------- locate the game ----------
function Get-SteamRoots {
    $roots = @()
    foreach ($k in 'HKCU:\Software\Valve\Steam', 'HKLM:\SOFTWARE\WOW6432Node\Valve\Steam', 'HKLM:\SOFTWARE\Valve\Steam') {
        try {
            $p = Get-ItemProperty -Path $k -ErrorAction Stop
            if ($p.SteamPath)   { $roots += ($p.SteamPath -replace '/', '\') }
            if ($p.InstallPath) { $roots += $p.InstallPath }
        } catch {}
    }
    $roots += 'C:\Program Files (x86)\Steam', 'C:\Program Files\Steam'
    $all = @()
    foreach ($r in ($roots | Select-Object -Unique)) {
        $vdf = Join-Path $r 'steamapps\libraryfolders.vdf'
        if (Test-Path -LiteralPath $vdf) {
            $all += $r
            foreach ($m in [regex]::Matches((Get-Content -LiteralPath $vdf -Raw), '"path"\s+"([^"]+)"')) {
                $all += ($m.Groups[1].Value -replace '\\\\', '\')
            }
        }
    }
    return $all | Select-Object -Unique
}

function Test-Game([string]$d) { return $d -and (Test-Path -LiteralPath (Join-Path $d 'base.kpf')) }

function Find-Game([string]$arg) {
    if ($arg) {
        if (Test-Game $arg) { return (Resolve-Path -LiteralPath $arg).Path }
        Fail "W folderze `"$arg`" nie ma pliku base.kpf." "No base.kpf in `"$arg`"."
    }
    foreach ($r in Get-SteamRoots) {
        $g = Join-Path $r "steamapps\common\$GameName"
        if (Test-Game $g) { return $g }
    }
    Say 'Nie znaleziono gry automatycznie. Wskaż folder gry (ten z plikiem base.kpf).' `
        'Game not found automatically. Select the game folder (the one containing base.kpf).'
    try {
        Add-Type -AssemblyName System.Windows.Forms
        $dlg = New-Object System.Windows.Forms.FolderBrowserDialog
        $dlg.Description = 'Folder gry Thief Remastered (z plikiem base.kpf) / Thief Remastered game folder'
        if ($dlg.ShowDialog() -eq 'OK' -and (Test-Game $dlg.SelectedPath)) { return $dlg.SelectedPath }
    } catch {}
    $p = (Read-Host 'Ścieżka / Path').Trim('"', "'", ' ')
    if (-not $p) { exit 1 }
    return Find-Game $p
}

function Get-ConfigFiles {
    $dirs = @(Join-Path $env:USERPROFILE 'Saved Games')
    try {
        $v = (Get-ItemProperty 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders').'{4C5C32FF-BB9D-43B0-B5B4-2D72E54EAAA4}'
        if ($v) { $dirs += [Environment]::ExpandEnvironmentVariables($v) }
    } catch {}
    $out = @()
    foreach ($d in ($dirs | Select-Object -Unique)) {
        $c = Join-Path $d 'Nightdive Studios\Thief Remastered\kexengine.cfg'
        if (Test-Path -LiteralPath $c) { $out += $c }
    }
    return $out
}

# ---------- zip helpers ----------
function Read-Entry($zip, [string]$name) {
    $e = $zip.GetEntry($name)
    if (-not $e) { return $null }
    $s = $e.Open(); $ms = New-Object System.IO.MemoryStream
    try { $s.CopyTo($ms) } finally { $s.Dispose() }
    return ,$ms.ToArray()
}

function Same-Bytes($a, $b) {
    if ($null -eq $a -or $null -eq $b -or $a.Length -ne $b.Length) { return $false }
    for ($i = 0; $i -lt $a.Length; $i++) { if ($a[$i] -ne $b[$i]) { return $false } }
    return $true
}

function Update-Kpf([string]$kpf, [hashtable]$replace, [string[]]$remove) {
    # Update mode keeps every untouched entry byte-for-byte (including 'stored' entries).
    $zip = [System.IO.Compression.ZipFile]::Open($kpf, [System.IO.Compression.ZipArchiveMode]::Update)
    try {
        foreach ($name in @($replace.Keys) + @($remove)) {
            if (-not $name) { continue }
            $e = $zip.GetEntry($name)
            if ($e) { $e.Delete() }
        }
        foreach ($name in $replace.Keys) {
            $e = $zip.CreateEntry($name, [System.IO.Compression.CompressionLevel]::Optimal)
            $s = $e.Open()
            try { $b = $replace[$name]; $s.Write($b, 0, $b.Length) } finally { $s.Dispose() }
        }
    } finally { $zip.Dispose() }
    $zip = [System.IO.Compression.ZipFile]::OpenRead($kpf)
    try { if (-not $zip.GetEntry($Loc)) { throw 'archive check failed' } } finally { $zip.Dispose() }
}

function Get-DataFiles([string]$sub) {
    $root = Join-Path $Data $sub
    foreach ($f in Get-ChildItem -LiteralPath $root -Recurse -File) {
        $rel = $f.FullName.Substring($Data.Length + 1) -replace '\\', '/'
        [pscustomobject]@{ Rel = $rel; Path = $f.FullName }
    }
}

function Has-Polish([byte[]]$b) {
    for ($i = 0; $i -lt $b.Length - 1; $i++) {
        if (($b[$i] -eq 0xC5 -and $b[$i + 1] -eq 0x82) -or ($b[$i] -eq 0xC4 -and $b[$i + 1] -eq 0x99)) { return $true }  # ł ę
    }
    return $false
}

# ---------- install ----------
function Install([string]$game) {
    $kpf = Join-Path $game 'base.kpf'
    $bdir = Join-Path $game $Backup
    New-Item -ItemType Directory -Force -Path $bdir | Out-Null
    Say "Gra: $game" "Game: $game"

    $newLoc = [IO.File]::ReadAllBytes((Join-Path $Data ($Loc -replace '/', '\')))
    $fonts = @{}
    foreach ($f in Get-DataFiles 'books') { $fonts[$f.Rel] = [IO.File]::ReadAllBytes($f.Path) }

    $zip = [System.IO.Compression.ZipFile]::OpenRead($kpf)
    try {
        $cur = Read-Entry $zip $Loc
        $same = Same-Bytes $cur $newLoc
        $missingFonts = @()
        foreach ($n in $fonts.Keys) {
            $old = Read-Entry $zip $n
            if ($null -eq $old) { $missingFonts += $n }
            if (-not (Same-Bytes $old $fonts[$n])) { $same = $false }
        }
    } finally { $zip.Dispose() }

    $curText = [Text.Encoding]::UTF8.GetString($cur)
    if ($curText -notmatch 'name = "Polski"') {
        [IO.File]::WriteAllBytes((Join-Path $bdir 'loc_portuguese.txt'), $cur)
        [IO.File]::WriteAllText((Join-Path $bdir 'fonty_dodane.txt'), ($missingFonts -join "`n"), $Utf8)
    }
    if ($same) {
        Say 'base.kpf jest już aktualny.' 'base.kpf is already up to date.'
    } else {
        Say 'Aktualizuję base.kpf (to może potrwać minutę)...' 'Updating base.kpf (may take a minute)...'
        $rep = @{ $Loc = $newLoc }
        foreach ($n in $fonts.Keys) { $rep[$n] = $fonts[$n] }
        Update-Kpf $kpf $rep @()
        Say 'base.kpf zaktualizowany.' 'base.kpf updated.'
    }

    $n = 0
    foreach ($f in Get-DataFiles 'movies') {
        $dst = Join-Path $game ($f.Rel -replace '/', '\')
        if (-not (Test-Path -LiteralPath (Split-Path -Parent $dst))) { continue }
        $src = [IO.File]::ReadAllBytes($f.Path)
        if (Test-Path -LiteralPath $dst) {
            $old = [IO.File]::ReadAllBytes($dst)
            if (Same-Bytes $old $src) { continue }
            if (-not (Has-Polish $old)) {
                $b = Join-Path $bdir ($f.Rel -replace '/', '\')
                New-Item -ItemType Directory -Force -Path (Split-Path -Parent $b) | Out-Null
                [IO.File]::WriteAllBytes($b, $old)
            }
        }
        [IO.File]::WriteAllBytes($dst, $src); $n++
    }
    Say "Napisy w filmach: zaktualizowano $n plików." "Cutscene subtitles: $n file(s) updated."

    # mission maps: loose files in <game>\res, which the game reads before its HD map pack
    $listf = Join-Path $bdir $MapList
    $added = New-Object 'System.Collections.Generic.HashSet[string]'
    if (Test-Path -LiteralPath $listf) {
        foreach ($l in ([IO.File]::ReadAllText($listf) -split "`n")) { if ($l) { [void]$added.Add($l) } }
    }
    $n = 0
    foreach ($f in Get-DataFiles 'res') {
        $dst = Join-Path $game ($f.Rel -replace '/', '\')
        if (Test-Path -LiteralPath $dst) {
            if ((Get-FileHash -LiteralPath $dst).Hash -eq (Get-FileHash -LiteralPath $f.Path).Hash) { continue }
            if (-not $added.Contains($f.Rel)) {
                $b = Join-Path $bdir ($f.Rel -replace '/', '\')
                New-Item -ItemType Directory -Force -Path (Split-Path -Parent $b) | Out-Null
                Copy-Item -LiteralPath $dst -Destination $b -Force
            }
        } else {
            [void]$added.Add($f.Rel)
        }
        New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dst) | Out-Null
        Copy-Item -LiteralPath $f.Path -Destination $dst -Force; $n++
    }
    [IO.File]::WriteAllText($listf, ((@($added) | Sort-Object) -join "`n"))
    Say "Mapy misji: zaktualizowano $n plików." "Mission maps: $n file(s) updated."

    foreach ($cfg in Get-ConfigFiles) {
        $t = [IO.File]::ReadAllText($cfg)
        if ($t -match '(?m)^seta g_language "pt"') { continue }
        Copy-Item -LiteralPath $cfg -Destination (Join-Path $bdir 'kexengine.cfg') -Force
        $t2 = [regex]::Replace($t, '(?m)^seta g_language "[^"]*"', 'seta g_language "pt"')
        if ($t2 -ne $t) {
            [IO.File]::WriteAllText($cfg, $t2, $Utf8)
            Say 'Ustawiono język gry na Polski.' 'Game language set to Polski.'
        }
    }
    Write-Host ''
    Say 'GOTOWE! Jeśli gra nie jest po polsku: Ustawienia (Options) > Język (Language) > Polski.' 'DONE! If the game is not in Polish: Options > Language > Polski.'
}

# ---------- restore ----------
function Restore([string]$game) {
    $kpf = Join-Path $game 'base.kpf'
    $bdir = Join-Path $game $Backup
    $orig = Join-Path $bdir 'loc_portuguese.txt'
    if (-not (Test-Path -LiteralPath $orig)) {
        Fail 'Brak kopii zapasowej. Użyj w Steam: Właściwości > Zainstalowane pliki > Sprawdź spójność plików.' `
             'No backup found. Use Steam: Properties > Installed Files > Verify integrity of game files.'
    }
    $added = @()
    $af = Join-Path $bdir 'fonty_dodane.txt'
    if (Test-Path -LiteralPath $af) { $added = @(([IO.File]::ReadAllText($af)) -split "`n" | Where-Object { $_ }) }
    Say 'Przywracam oryginalny base.kpf...' 'Restoring original base.kpf...'
    Update-Kpf $kpf @{ $Loc = [IO.File]::ReadAllBytes($orig) } $added

    $n = 0
    $mdir = Join-Path $bdir 'movies'
    if (Test-Path -LiteralPath $mdir) {
        $mdir = (Get-Item -LiteralPath $mdir).FullName
        foreach ($f in Get-ChildItem -LiteralPath $mdir -Recurse -File) {
            $rel = $f.FullName.Substring($mdir.Length + 1)
            Copy-Item -LiteralPath $f.FullName -Destination (Join-Path (Join-Path $game 'movies') $rel) -Force; $n++
        }
    }
    # mission maps: remove ours, put back anything we replaced, prune empty folders
    $listf = Join-Path $bdir $MapList
    if (Test-Path -LiteralPath $listf) {
        foreach ($rel in ([IO.File]::ReadAllText($listf) -split "`n")) {
            if (-not $rel) { continue }
            $f = Join-Path $game ($rel -replace '/', '\')
            if (Test-Path -LiteralPath $f) { Remove-Item -LiteralPath $f -Force }
        }
    }
    $rb = Join-Path $bdir 'res'
    if (Test-Path -LiteralPath $rb) {
        $rb = (Get-Item -LiteralPath $rb).FullName
        foreach ($f in Get-ChildItem -LiteralPath $rb -Recurse -File) {
            $dst = Join-Path (Join-Path $game 'res') $f.FullName.Substring($rb.Length + 1)
            New-Item -ItemType Directory -Force -Path (Split-Path -Parent $dst) | Out-Null
            Copy-Item -LiteralPath $f.FullName -Destination $dst -Force
        }
    }
    $res = Join-Path $game 'res'
    if (Test-Path -LiteralPath $res) {
        $dirs = @(Get-ChildItem -LiteralPath $res -Recurse -Directory | Sort-Object { $_.FullName.Length } -Descending) + @(Get-Item -LiteralPath $res)
        foreach ($d in $dirs) {
            if (-not (Get-ChildItem -LiteralPath $d.FullName -Force)) { Remove-Item -LiteralPath $d.FullName -Force }
        }
    }
    $lang = 'en'
    $cfgb = Join-Path $bdir 'kexengine.cfg'
    if (Test-Path -LiteralPath $cfgb) {
        $m = [regex]::Match([IO.File]::ReadAllText($cfgb), '(?m)^seta g_language "([^"]*)"')
        if ($m.Success -and $m.Groups[1].Value -ne 'pt') { $lang = $m.Groups[1].Value }
    }
    foreach ($cfg in Get-ConfigFiles) {
        $t = [IO.File]::ReadAllText($cfg)
        $t2 = [regex]::Replace($t, '(?m)^seta g_language "pt"', "seta g_language `"$lang`"")
        if ($t2 -ne $t) { [IO.File]::WriteAllText($cfg, $t2, $Utf8) }
    }
    Remove-Item -LiteralPath $bdir -Recurse -Force
    Say "Przywrócono oryginał ($n plików napisów). Przywrócono poprzedni język." `
        "Original restored ($n subtitle files). Previous language restored."
}

# ---------- main ----------
if ($Mode -ne 'install' -and $Mode -ne 'restore') { Write-Host 'Usage: patch.ps1 install|restore [GAME_DIR]'; exit 2 }
if (Get-Process -Name 'Thief1Remastered' -ErrorAction SilentlyContinue) { Fail 'Najpierw zamknij grę.' 'Close the game first.' }
try {
    $game = Find-Game $GameDir
    if ($Mode -eq 'install') { Install $game } else { Restore $game }
} catch {
    Fail "$($_.Exception.Message)" "$($_.Exception.Message)"
}
