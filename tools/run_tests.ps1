<#  Runs the game tests in a temporary clean copy; the repository is only read.
    powershell -File tools\run_tests.ps1 [-Godot <console exe>] [-Out <dir>] [-Only play,late,skip,netplay,drop,parts,9a,shots,shots2,scenes,input,keys,net,neg] [-Keep]
    play: a bot walks and presses E through every chapter 1-20 + Final (no teleport, no state writes) and tries everything that must still be locked;
          the spoken lines are then compared with Belgeler/ (tools/check_dialogue.py). late: the same bot is too slow or seen once and must fail first.
    netplay: the same bot in two processes, each playing only its own role, chapters 1-20 + Final, direct connection on 127.0.0.1.
    skip: chapters 2, 3, 11, 13 and 16-19 while the skip key is hammered; every staged event must still happen. scenes: chapters 18 and 19 in a window, with pictures.
    drop: one of two processes closes its window, is killed, or freezes for 12 s (in play and while a chapter opens), directly and through the lobby;
          after a crash a new process joins again. The side that stays checks what its player sees. A rejoin always starts at chapter 1.
    keys: chapters 1 and 9A with real W / E key events. parts, 9a: engine checks that set marks directly, no proof of play.
    Exit code 0 only if every selected run passed. Needs a desktop session for 9a, shots, shots2, scenes, input and keys.
    Import: every ERROR line fails the run, except one that Godot prints when Windows refuses its root certificate store (CertOpenSystemStore "ROOT"
          returned nothing; engine function get_system_ca_certificates). The game opens no TLS connection. It is listed as "ORTAM UYARISI", never as a pass.
    At the end every process started here is closed by its own id; "TEMIZLIK" lines and a failed result tell if one is left. Other processes are never touched.
    net: 9A only, direct and through the lobby server, all on 127.0.0.1. Screenshots prove nothing by themselves: look at them.  #>
param([string]$Godot = "$env:USERPROFILE\tools\Godot_v4.8\Godot_v4.8-stable_win64_console.exe", [string]$Out = "$env:TEMP\sessiz_servis_test",
      [string]$Python = "$env:ProgramFiles\Blender Foundation\Blender 4.5\4.5\python\bin\python.exe",
      [string]$Only = 'play,late,skip,netplay,drop,parts,9a,shots,shots2,scenes,input,keys,net,neg', [switch]$Keep)
$src = Join-Path (Split-Path $PSScriptRoot) 'Oyun_Projesi'
$sel = $Only -split ','
$g = "$Out\Oyun_Projesi"; $log = "$Out\log"
New-Item -ItemType Directory -Force $g, $log, "$Out\appdata" | Out-Null
$xd = @("$src\.godot"); if ($Keep) { $xd += "$g\.godot" }
if (-not $Keep) { robocopy $src $g /MIR /XD "$src\.godot" /NFL /NDL /NJH /NJS /NP | Out-Null; if (Test-Path "$g\.godot") { Remove-Item -Recurse -Force "$g\.godot" } }
else { robocopy $src $g /E /XD "$src\.godot" /NFL /NDL /NJH /NJS /NP | Out-Null }
$srvs = @(); $appdata = $env:APPDATA; $env:APPDATA = "$Out\appdata"      # keep the player's own settings out of it
$fail = 0; $sum = [ordered]@{}; $started = New-Object Collections.ArrayList; $envWarn = @()
if (-not ('SsProc' -as [type])) { Add-Type -TypeDefinition @"
using System; using System.Collections.Generic; using System.Runtime.InteropServices;
public static class SsProc {   // child processes without WMI (Get-CimInstance needs rights that some sessions do not have)
  [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)] struct PE { public uint size, usage, pid; public IntPtr heap; public uint module, threads, parent; public int pri; public uint flags; [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 260)] public string exe; }
  [DllImport("kernel32.dll", SetLastError = true)] static extern IntPtr CreateToolhelp32Snapshot(uint f, uint p);
  [DllImport("kernel32.dll", CharSet = CharSet.Unicode, EntryPoint = "Process32FirstW")] static extern bool First(IntPtr h, ref PE e);
  [DllImport("kernel32.dll", CharSet = CharSet.Unicode, EntryPoint = "Process32NextW")] static extern bool Next(IntPtr h, ref PE e);
  [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h);
  public static int[] Children(int parent, string prefix) { var r = new List<int>(); IntPtr h = CreateToolhelp32Snapshot(2, 0); if (h == (IntPtr)(-1)) throw new System.ComponentModel.Win32Exception();
    var e = new PE(); e.size = (uint)Marshal.SizeOf(typeof(PE)); for (bool ok = First(h, ref e); ok; ok = Next(h, ref e)) if (e.parent == (uint)parent && e.exe.StartsWith(prefix, StringComparison.OrdinalIgnoreCase)) r.Add((int)e.pid); CloseHandle(h); return r.ToArray(); } }
"@ }
function Stop-Started($p) {
    # the console exe starts the real engine as its child; only these two, both younger than this script, are closed
    $ids = @()
    try { $ids = @([SsProc]::Children($p.Id, 'Godot')) } catch { "TEMIZLIK: alt surecler okunamadi ($($p.Id)): $($_.Exception.Message)"; $script:fail++ }
    foreach ($i in $ids) { try { $c = Get-Process -Id $i -ErrorAction Stop; if ($c.StartTime -ge $p.StartTime.AddSeconds(-1)) { $c.Kill(); $null = $c.WaitForExit(5000) } } catch { } }
    try { if (-not $p.HasExited) { $p.Kill(); $null = $p.WaitForExit(5000) } } catch { }
    $left = @($ids + $p.Id | Where-Object { Get-Process -Id $_ -ErrorAction SilentlyContinue | Where-Object { -not $_.HasExited } })
    if ($left) { "TEMIZLIK BASARISIZ: surec kapanmadi: $($left -join ', ')"; $script:fail++ }
}
function Get-ImportErrors($files) {
    # -> real errors; the one known environment message goes to $envWarn
    foreach ($f in $files) { $l = @(Get-Content $f -Encoding UTF8)
        for ($i = 0; $i -lt $l.Count; $i++) { if ($l[$i] -notmatch 'ERROR') { continue }
            if ($l[$i] -match '^\s*ERROR: Failed to read the root certificate store\.\s*$' -and $i + 1 -lt $l.Count -and $l[$i + 1] -match 'get_system_ca_certificates') { $script:envWarn += $l[$i].Trim() } else { $l[$i].Trim() } } }
}
function Add-Result($name, $ok) {
    $k = switch -Regex ($name) { '^import' { 'Ice aktarma'; break } '^(drop)_' { 'Kopma ve yeniden katilma'; break } '^(net_|host|client|lobby_)' { 'Iki oyunculu'; break } '^(9a|shots|shots2|scenes|input|keys)$' { 'Pencereli'; break } default { 'Tek oyunculu' } }
    if (-not $sum.Contains($k)) { $sum[$k] = @(0, 0) }
    $sum[$k][[int](-not $ok)]++
}
function Wait-Room {       # single-player games do not depend on each other: start the next one only when there is memory for it (about 1.7 GB each)
    $end = (Get-Date).AddSeconds(420)
    while ((Get-Date) -lt $end) {
        $run = @($started | Where-Object { -not $_.HasExited })
        $young = @($run | Where-Object { $_.StartTime -gt (Get-Date).AddSeconds(-25) }).Count          # still loading: memory not taken yet
        $free = (Get-CimInstance Win32_OperatingSystem).FreeVirtualMemory / 1MB - 1.7 * $young
        if (-not $run -or ($run.Count -lt 6 -and $free -gt 4)) { return }
        Start-Sleep -Milliseconds 700
    }
}
function Start-Game($name, $a) {
    if ($name -match '^(play|skip|late|part)_') { Wait-Room }
    $p = Start-Process $Godot -ArgumentList "$a" -RedirectStandardOutput "$log\$name.txt" -RedirectStandardError "$log\${name}_err.txt" -PassThru -WindowStyle Hidden
    $null = $p.Handle; $null = $started.Add($p); [pscustomobject]@{ Name = $name; P = $p }
}
function Wait-Game($jobs, $want = 0) {
    foreach ($j in $jobs) {
        if (-not $j.P.WaitForExit(420000)) { "     sure doldu: $($j.Name)"; Stop-Started $j.P }
        $ok = $j.P.ExitCode -eq $want
        if ($ok -and -not $want -and $j.Name -ne 'import' -and -not (Get-Content "$log\$($j.Name).txt" -Encoding UTF8 | Select-String ' OK \(\d+ kontrol\)')) {       # a game window that is closed half-way also exits with 0
            $ok = $false; "     YARIDA KAPANDI: $($j.Name) (bitis satiri yok)"
        }
        if (-not $ok) { $script:fail++ }; Add-Result $j.Name $ok
        "{0} {1} (exit {2})" -f $(if ($ok) { 'PASS' } else { 'FAIL' }), $j.Name, $j.P.ExitCode
        Get-Content "$log\$($j.Name).txt" -Encoding UTF8 | Select-String $(if ($ok) { ' OK \(|BASARISIZ' } else { 'KALDI|HATA|BASARISIZ|ASIMI|GIRDI' }) | ForEach-Object { "     $($_.Line.Trim())" }
        if (-not $ok) { Get-Content "$log\$($j.Name)_err.txt" | Select-Object -First 8 }
    }
}
try {
    $p = Start-Game 'import' "--headless --path `"$g`" --import"; Wait-Game $p
    $bad = @(Get-ImportErrors "$log\import.txt", "$log\import_err.txt")
    if ($bad) { $fail++; "FAIL import errors ($($bad.Count))"; $bad | Select-Object -First 5 }
    $h = "--headless --path `"$g`" --"; $v = "--path `"$g`" --"
    $jobs = @(); $neg = @()
    if ($sel -contains 'play') { foreach ($r in '1,2,5', '3,6', '4,7', '8,9A,9B,9C,10', '11,12', '13,14,15,16', '17,18,19', '20,F') { $jobs += Start-Game "play_$($r -replace ',', '_')" "$h --autotest-play --play=$r" }; Wait-Game $jobs; $jobs = @()
        & $Python -X utf8 "$PSScriptRoot\check_dialogue.py" (Get-ChildItem "$log\play_*.txt" | Where-Object Name -notlike '*_err.txt' | ForEach-Object FullName); if ($LASTEXITCODE) { $fail++; 'FAIL dialogue' } else { 'PASS dialogue' }; Add-Result 'dialogue' (-not $LASTEXITCODE) }
    if ($sel -contains 'skip') { foreach ($r in '2,3', '11,13', '16,17', '18,19') { $jobs += Start-Game "skip_$($r -replace ',', '_')" "$h --autotest-play --play=$r --play-skip" } }
    if ($sel -contains 'late') { foreach ($r in 2, 8, 11, 16) { $jobs += Start-Game "late_$r" "$h --autotest-play --play=$r --play-late" } }
    if ($sel -contains 'netplay') { Wait-Game $jobs; $port = 24700
        foreach ($wave in @('1,2', '3,4', '5,6,7', '8,9A,9B,9C'), @('10,11', '12,13,14', '15,16', '17,18'), @('19,20,F')) { $jobs = @()
            foreach ($r in $wave) { $port++; foreach ($k in 'host', 'client') { $jobs += Start-Game "net_$($r -replace ',', '_')_$k" "$h --autotest-$k --play=$r --port=$port" } }; Wait-Game $jobs }; $jobs = @() }
    if ($sel -contains 'drop') { Wait-Game $jobs; $port = 24800
        foreach ($wave in @('quit client', 'quit host', 'crash client', 'crash host', 'quit client --lobby'), @('freeze client', 'freeze host', 'load client', 'load host', 'crash client --lobby')) { $jobs = @(); $again = @(); $crashed = @()
            foreach ($c in $wave) { $port++; $what, $who, $lob = $c -split ' '; $n = "drop_$($what)_$who$(if ($lob) { '_lobby' })"; $a = "--port=$port --leave=$who $lob"
                if ($lob) { $srvs += Start-Game "server_$n" "$h --server --port=$port"; Start-Sleep 2 }
                foreach ($k in 'host', 'client') { $j = Start-Game "$($n)_$k" "$h --autotest-$k --drop --case=$what $a"; if ($what -eq 'crash' -and $k -eq $who) { $crashed += $j } else { $jobs += $j } }
                if ($what -eq 'crash' -and $who -eq 'client') { $again += , @("$($n)_host", "$($n)_rejoin", "$h --autotest-client --drop --case=rejoin $a") } }
            foreach ($q in $again) { $until = (Get-Date).AddSeconds(90)      # the crashed player opens the game again once the other side has noticed
                while ((Get-Date) -lt $until -and -not (Select-String -Path "$log\$($q[0]).txt" -Pattern 'YENIDEN BEKLENIYOR' -Quiet)) { Start-Sleep -Milliseconds 300 }
                $jobs += Start-Game $q[1] $q[2] }
            foreach ($j in $crashed) { $ok = $j.P.WaitForExit(60000) -and (Select-String -Path "$log\$($j.Name).txt" -Pattern 'COKUYOR' -Quiet) -and -not (Select-String -Path "$log\$($j.Name).txt" -Pattern 'KALDI|ASIMI' -Quiet)
                if (-not $ok) { $fail++ }; Add-Result $j.Name $ok; "{0} {1} (killed on purpose)" -f $(if ($ok) { 'PASS' } else { 'FAIL' }), $j.Name }
            Wait-Game $jobs }; $jobs = @()
        Get-ChildItem "$log\drop_*.txt" | Get-Content -Encoding UTF8 | Select-String 'SURE' | ForEach-Object { "   $($_.Line)" } }
    if ($sel -contains 'parts') { $jobs += Start-Game 'part_1-2' "$h --autotest --autotest-part=1-2" }
    if ($sel -contains 'neg') { $neg += Start-Game 'neg' "$h --autotest --autotest-part=1-1 --autotest-fail" }
    if ($sel -contains 'net') { $jobs += Start-Game 'host' "$h --autotest-host"; $jobs += Start-Game 'client' "$h --autotest-client" }
    if ($sel -contains '9a') { $jobs += Start-Game '9a' "$v --autotest --shots=`"$Out\shots\9a`"" }
    if ($sel -contains 'shots') { $jobs += Start-Game 'shots' "$v --autotest-shots --shots=`"$Out\shots\9`"" }
    if ($sel -contains 'scenes') { $jobs += Start-Game 'scenes' "$v --autotest-play --play=18,19 --shots=`"$Out\shots\18_19`"" }
    if ($sel -contains 'shots2') { $jobs += Start-Game 'shots2' "$v --autotest-shots2 --final --shots=`"$Out\shots\10_final`"" }
    Wait-Game $jobs; if ($neg) { 'negative control (must exit 1):'; Wait-Game $neg 1 }
    $jobs = @(); $srv = $null                                # needs mouse capture (one window) / the same port
    if ($sel -contains 'input') { $jobs += Start-Game 'input' "$v --autotest-input --shots=`"$Out\shots\input`"" }
    if ($sel -contains 'keys') { Wait-Game $jobs; $jobs = @(Start-Game 'keys' "$v --autotest-play --play-keys --play=1,9A"); Wait-Game $jobs; $jobs = @() }
    if ($sel -contains 'net') { $srv = Start-Game 'server' "$h --server"; Start-Sleep 2; $jobs += Start-Game 'lobby_host' "$h --autotest-host --lobby"; $jobs += Start-Game 'lobby_client' "$h --autotest-client --lobby" }
    Wait-Game $jobs
}
finally {
    $env:APPDATA = $appdata
    foreach ($p in $started) { if (-not $p.HasExited) { Stop-Started $p } }
}
foreach ($k in $sum.Keys) { '{0,-26} {1} gecti, {2} kaldi' -f $k, $sum[$k][0], $sum[$k][1] }
if ($envWarn) { "ORTAM UYARISI (oyunla ilgisiz, gecti sayilmaz): Windows kok sertifika deposu okunamadi, $($envWarn.Count) kez" }
"copy: $Out"; if ($fail) { "RESULT: FAILED ($fail)"; exit 1 } else { 'RESULT: ALL PASSED' }
