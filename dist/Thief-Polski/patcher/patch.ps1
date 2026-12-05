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
$Warn     = @('gfx/warn_brazport_720.dds', 'gfx/warn_brazport_2160.dds')   # start-up warning screen
$VaultTail = 'skarbiec_koniec.bin'      # original end of t1vault.kpf (from the first Vault JSON entry)
$VaultMeta = 'skarbiec_koniec.txt'      # "<offset> <original size>" of that backup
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

function Same-Bytes($a, $b) { return [KpfTail]::Same($a, $b) }   # defined in C# below (fast)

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

# ---------- the Vault (t1vault.kpf, ~2 GB) ----------
# The Vault JSON files are the last entries of t1vault.kpf, so only the end of the archive is
# rewritten in place (same method as patch.py): the original bytes from the first JSON entry on
# (~0.5 MB) are backed up, the entries after that point and the central directory are written anew.
$KpfRefs = @('System.IO.Compression', 'System.IO.Compression.FileSystem')
if ($PSVersionTable.PSEdition -eq 'Core') { $KpfRefs += @('System.Collections', 'System.Runtime', 'System.IO.Compression.ZipFile') }   # PowerShell 7 keeps List<> and ZipFile in separate assemblies
Add-Type -ReferencedAssemblies $KpfRefs -TypeDefinition @"
using System; using System.IO; using System.IO.Compression; using System.Text;
using System.Collections; using System.Collections.Generic;
public static class KpfTail {
    static uint[] table;
    static uint Crc(byte[] b) {
        if (table == null) {
            table = new uint[256];
            for (uint i = 0; i < 256; i++) { uint c = i; for (int k = 0; k < 8; k++) c = (c & 1) != 0 ? 0xEDB88320u ^ (c >> 1) : c >> 1; table[i] = c; }
        }
        uint r = 0xFFFFFFFFu;
        foreach (byte x in b) r = table[(r ^ x) & 0xFF] ^ (r >> 8);
        return r ^ 0xFFFFFFFFu;
    }
    class Rec { public string Name; public long Off; public byte[] Raw; }
    static void ReadAll(Stream s, byte[] b) {
        int o = 0;
        while (o < b.Length) { int r = s.Read(b, o, b.Length - o); if (r <= 0) throw new EndOfStreamException(); o += r; }
    }
    static List<Rec> Dir(string path) {
        using (FileStream f = File.OpenRead(path)) {
            long size = f.Length, start = Math.Max(0, size - 65557);
            f.Seek(start, SeekOrigin.Begin);
            byte[] buf = new byte[size - start]; ReadAll(f, buf);
            int e = -1;
            for (int p = buf.Length - 22; p >= 0; p--)
                if (buf[p] == 0x50 && buf[p + 1] == 0x4B && buf[p + 2] == 5 && buf[p + 3] == 6) { e = p; break; }
            if (e < 0) throw new Exception("not a zip archive");
            int n = BitConverter.ToUInt16(buf, e + 10);
            uint cdSize = BitConverter.ToUInt32(buf, e + 12), cdOff = BitConverter.ToUInt32(buf, e + 16);
            if (n == 0xFFFF || cdOff == 0xFFFFFFFFu) throw new Exception("ZIP64 archives are not supported");
            f.Seek(cdOff, SeekOrigin.Begin);
            byte[] cd = new byte[cdSize]; ReadAll(f, cd);
            List<Rec> recs = new List<Rec>(); int q = 0;
            while (q < cd.Length) {
                if (BitConverter.ToUInt32(cd, q) != 0x02014b50u) throw new Exception("damaged central directory");
                int nl = BitConverter.ToUInt16(cd, q + 28), el = BitConverter.ToUInt16(cd, q + 30), cl = BitConverter.ToUInt16(cd, q + 32);
                int rl = 46 + nl + el + cl; byte[] raw = new byte[rl]; Array.Copy(cd, q, raw, 0, rl);
                recs.Add(new Rec { Name = Encoding.UTF8.GetString(cd, q + 46, nl), Off = BitConverter.ToUInt32(cd, q + 42), Raw = raw });
                q += rl;
            }
            return recs;
        }
    }
    public static bool Same(byte[] a, byte[] b) {
        if (a == null || b == null || a.Length != b.Length) return false;
        for (int i = 0; i < a.Length; i++) if (a[i] != b[i]) return false;
        return true;
    }
    public static long Cut(string path, string[] names) {
        Dictionary<string, bool> set = new Dictionary<string, bool>();
        foreach (string n in names) set[n] = true;
        long c = long.MaxValue;
        foreach (Rec r in Dir(path)) if (set.ContainsKey(r.Name) && r.Off < c) c = r.Off;
        if (c == long.MaxValue) throw new Exception("Vault entries not found");
        return c;
    }
    static byte[] Entry(ZipArchive z, string name) {
        ZipArchiveEntry e = z.GetEntry(name);
        using (Stream s = e.Open()) using (MemoryStream ms = new MemoryStream()) { s.CopyTo(ms); return ms.ToArray(); }
    }
    static void U16(MemoryStream m, int v) { m.Write(BitConverter.GetBytes((ushort)v), 0, 2); }
    static void U32(MemoryStream m, long v) { m.Write(BitConverter.GetBytes((uint)v), 0, 4); }
    // files: entry name -> byte[]; all of them must sit at the end of the archive
    public static void Write(string path, Hashtable files) {
        List<string> names = new List<string>(); foreach (object k in files.Keys) names.Add((string)k);
        List<Rec> recs = Dir(path);
        long cut = Cut(path, names.ToArray());
        List<Rec> tail = recs.FindAll(r => r.Off >= cut); tail.Sort((a, b) => a.Off.CompareTo(b.Off));
        Dictionary<string, byte[]> data = new Dictionary<string, byte[]>();
        using (ZipArchive z = ZipFile.OpenRead(path))
            foreach (Rec r in tail) data[r.Name] = files.ContainsKey(r.Name) ? (byte[])files[r.Name] : Entry(z, r.Name);
        MemoryStream body = new MemoryStream(); Dictionary<string, byte[]> newRec = new Dictionary<string, byte[]>();
        foreach (Rec r in tail) {
            byte[] b = data[r.Name], nb = Encoding.UTF8.GetBytes(r.Name);
            int tm = BitConverter.ToUInt16(r.Raw, 12), dt = BitConverter.ToUInt16(r.Raw, 14);
            uint ext = BitConverter.ToUInt32(r.Raw, 38), crc = Crc(b);
            long pos = cut + body.Length;
            U32(body, 0x04034b50); U16(body, 20); U16(body, 0); U16(body, 0); U16(body, tm); U16(body, dt);
            U32(body, crc); U32(body, b.Length); U32(body, b.Length); U16(body, nb.Length); U16(body, 0);
            body.Write(nb, 0, nb.Length); body.Write(b, 0, b.Length);
            MemoryStream c = new MemoryStream();
            U32(c, 0x02014b50); U16(c, 20); U16(c, 20); U16(c, 0); U16(c, 0); U16(c, tm); U16(c, dt);
            U32(c, crc); U32(c, b.Length); U32(c, b.Length); U16(c, nb.Length); U16(c, 0); U16(c, 0); U16(c, 0); U16(c, 0);
            U32(c, ext); U32(c, pos); c.Write(nb, 0, nb.Length);
            newRec[r.Name] = c.ToArray();
        }
        long cdOff = cut + body.Length;
        MemoryStream cdm = new MemoryStream();
        foreach (Rec r in recs) { byte[] x = r.Off >= cut ? newRec[r.Name] : r.Raw; cdm.Write(x, 0, x.Length); }
        U32(cdm, 0x06054b50); U16(cdm, 0); U16(cdm, 0); U16(cdm, recs.Count); U16(cdm, recs.Count);
        U32(cdm, cdm.Length - 4 - 2 * 4); U32(cdm, cdOff); U16(cdm, 0);
        using (FileStream f = new FileStream(path, FileMode.Open, FileAccess.ReadWrite)) {
            f.Seek(cut, SeekOrigin.Begin);
            body.WriteTo(f); cdm.WriteTo(f); f.SetLength(f.Position); f.Flush(true);
        }
        using (ZipArchive z = ZipFile.OpenRead(path))                 // check what we wrote
            foreach (string n in names) {
                if (!Same(Entry(z, n), (byte[])files[n])) throw new Exception("Vault check failed: " + n);
            }
    }
}
"@

function Get-VaultState([string]$kpf) {
    $zip = [System.IO.Compression.ZipFile]::OpenRead($kpf)
    try { $t = [Text.Encoding]::UTF8.GetString((Read-Entry $zip 'vault/defs.json')) } finally { $zip.Dispose() }
    if ($t.Contains('Concept Art / General Art')) { return 'en' }
    if ($t.Contains('Szkice koncepcyjne')) { return 'pl' }
    return 'other'
}

function Install-Vault([string]$game, [string]$bdir) {
    $kpf = Join-Path $game 't1vault.kpf'
    $vdir = Join-Path $Data 'vault'
    if (-not (Test-Path -LiteralPath $kpf) -or -not (Test-Path -LiteralPath $vdir)) { return }
    $files = New-Object System.Collections.Hashtable
    foreach ($f in Get-DataFiles 'vault') { $files[$f.Rel] = [IO.File]::ReadAllBytes($f.Path) }
    $state = Get-VaultState $kpf
    if ($state -eq 'other') {
        Say 'Skarbiec (muzeum) zmienił inny mod – pomijam jego tłumaczenie.' 'The Vault (museum) was changed by another mod - skipping its translation.'
        return
    }
    if ($state -eq 'pl') {
        $zip = [System.IO.Compression.ZipFile]::OpenRead($kpf)
        try {
            $same = $true
            foreach ($n in $files.Keys) { if (-not (Same-Bytes (Read-Entry $zip $n) $files[$n])) { $same = $false; break } }
        } finally { $zip.Dispose() }
        if ($same) { Say 'Skarbiec jest już aktualny.' 'The Vault is already up to date.'; return }
    }
    $tailf = Join-Path $bdir $VaultTail; $metaf = Join-Path $bdir $VaultMeta
    if ($state -eq 'en') {                    # back up the original end of the archive
        $cut = [KpfTail]::Cut($kpf, [string[]]@($files.Keys))
        $fs = [IO.File]::OpenRead($kpf)
        try {
            $size = $fs.Length; $buf = New-Object byte[] ($size - $cut)
            [void]$fs.Seek($cut, 'Begin'); $o = 0
            while ($o -lt $buf.Length) { $r = $fs.Read($buf, $o, $buf.Length - $o); if ($r -le 0) { throw 'read error' }; $o += $r }
        } finally { $fs.Dispose() }
        [IO.File]::WriteAllBytes($tailf, $buf)
        [IO.File]::WriteAllText($metaf, "$cut $size")
    } elseif (-not (Test-Path -LiteralPath $tailf)) {
        Fail 'Skarbiec jest już zmieniony, a brak kopii zapasowej. Sprawdź spójność plików w Steam i zainstaluj ponownie.' `
             'The Vault is already changed and there is no backup. Verify the game files in Steam and install again.'
    }
    [KpfTail]::Write($kpf, $files)
    Say 'Skarbiec (muzeum) przetłumaczony.' 'The Vault (museum) translated.'
}

function Restore-Vault([string]$game, [string]$bdir) {
    $kpf = Join-Path $game 't1vault.kpf'
    $tailf = Join-Path $bdir $VaultTail; $metaf = Join-Path $bdir $VaultMeta
    if (-not ((Test-Path -LiteralPath $tailf) -and (Test-Path -LiteralPath $metaf) -and (Test-Path -LiteralPath $kpf))) { return }
    if ((Get-VaultState $kpf) -ne 'pl') { return }       # e.g. Steam already put the original back
    $m = ([IO.File]::ReadAllText($metaf)).Trim() -split '\s+'
    $cut = [long]$m[0]; $size = [long]$m[1]
    $tail = [IO.File]::ReadAllBytes($tailf)
    if ($cut + $tail.Length -ne $size) { Fail 'Uszkodzona kopia zapasowa Skarbca.' 'The Vault backup is damaged.' }
    $fs = New-Object IO.FileStream($kpf, [IO.FileMode]::Open, [IO.FileAccess]::ReadWrite)
    try { [void]$fs.Seek($cut, 'Begin'); $fs.Write($tail, 0, $tail.Length); $fs.SetLength($size); $fs.Flush($true) } finally { $fs.Dispose() }
    if ((Get-VaultState $kpf) -ne 'en') {
        Fail 'Nie udało się przywrócić Skarbca. Sprawdź spójność plików w Steam.' 'Could not restore the Vault. Verify the game files in Steam.'
    }
    Say 'Przywrócono oryginalny Skarbiec.' 'Original Vault restored.'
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
    foreach ($f in Get-DataFiles 'gfx') { $fonts[$f.Rel] = [IO.File]::ReadAllBytes($f.Path) }   # warning screen
    foreach ($f in Get-DataFiles 'fonts') { $fonts[$f.Rel] = [IO.File]::ReadAllBytes($f.Path) }   # Polish book fonts

    $zip = [System.IO.Compression.ZipFile]::OpenRead($kpf)
    try {
        $cur = Read-Entry $zip $Loc
        # original Portuguese warning screen (added in a later version: backed up on its own)
        foreach ($n in $Warn) {
            $b = Join-Path $bdir ($n -replace '/', '\')
            if (-not $fonts.ContainsKey($n) -or (Test-Path -LiteralPath $b)) { continue }
            $old = Read-Entry $zip $n
            if ($null -ne $old -and -not (Same-Bytes $old $fonts[$n])) {
                New-Item -ItemType Directory -Force -Path (Split-Path -Parent $b) | Out-Null
                [IO.File]::WriteAllBytes($b, $old)
            }
        }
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
    } else {
        # upgrading an earlier install: files this version adds for the first time must be
        # recorded too, so that restoring removes them
        $af = Join-Path $bdir 'fonty_dodane.txt'
        $known = @()
        if (Test-Path -LiteralPath $af) {
            $known = @([IO.File]::ReadAllText($af) -split "`n" | Where-Object { $_ -ne '' })
        }
        $new = @($missingFonts | Where-Object { $known -notcontains $_ })
        if ($new.Count -gt 0) {
            [IO.File]::WriteAllText($af, (($known + $new) -join "`n"), $Utf8)
        }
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

    # the Vault (in-game museum)
    Install-Vault $game $bdir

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
    $putBack = @{ $Loc = [IO.File]::ReadAllBytes($orig) }
    foreach ($n in $Warn) {                   # original warning screen
        $b = Join-Path $bdir ($n -replace '/', '\')
        if (Test-Path -LiteralPath $b) { $putBack[$n] = [IO.File]::ReadAllBytes($b) }
    }
    Update-Kpf $kpf $putBack $added
    Restore-Vault $game $bdir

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
