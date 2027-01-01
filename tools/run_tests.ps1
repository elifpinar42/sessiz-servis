<#  Runs the game tests in a temporary clean copy; the repository is only read.
    powershell -File tools\run_tests.ps1 [-Godot <console exe>] [-Out <dir>] [-Only play,late,skip,netplay,drop,parts,9a,shots,shots2,scenes,input,keys,net,neg] [-Keep]
    play: a bot walks and presses E through every chapter 1-20 + Final (no teleport, no state writes) and tries everything that must still be locked;
          the spoken lines are then compared with Belgeler/ (tools/check_dialogue.py). late: the same bot is too slow or seen once and must fail first.
    netplay: the same bot in two processes, each playing only its own role, chapters 1-20 + Final, direct connection on 127.0.0.1.
    skip: chapters 18 and 19 while the skip key is hammered; every staged event must still happen. scenes: the same two chapters in a window, with pictures.
    drop: one of two processes closes its window, is killed, or freezes for 12 s (in play and while a chapter opens), directly and through the lobby;
          after a crash a new process joins again. The side that stays checks what its player sees. A rejoin always starts at chapter 1.
    keys: chapters 1 and 9A with real W / E key events. parts, 9a: engine checks that set marks directly, no proof of play.
    Exit code 0 only if every selected run passed. Needs a desktop session for 9a, shots, shots2, scenes, input and keys.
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
$fail = 0; $sum = [ordered]@{}
function Add-Result($name, $ok) {
    $k = switch -Regex ($name) { '^import' { 'Ice aktarma'; break } '^(drop)_' { 'Kopma ve yeniden katilma'; break } '^(net_|host|client|lobby_)' { 'Iki oyunculu'; break } '^(9a|shots|shots2|scenes|input|keys)$' { 'Pencereli'; break } default { 'Tek oyunculu' } }
    if (-not $sum.Contains($k)) { $sum[$k] = @(0, 0) }
    $sum[$k][[int](-not $ok)]++
}
function Start-Game($name, $a) {
    $p = Start-Process $Godot -ArgumentList "$a" -RedirectStandardOutput "$log\$name.txt" -RedirectStandardError "$log\${name}_err.txt" -PassThru -WindowStyle Hidden
    $null = $p.Handle; [pscustomobject]@{ Name = $name; P = $p }
}
function Wait-Game($jobs, $want = 0) {
    foreach ($j in $jobs) {
        if (-not $j.P.WaitForExit(420000)) { $j.P.Kill() }
        $ok = $j.P.ExitCode -eq $want; if (-not $ok) { $script:fail++ }; Add-Result $j.Name $ok
        "{0} {1} (exit {2})" -f $(if ($ok) { 'PASS' } else { 'FAIL' }), $j.Name, $j.P.ExitCode
        Get-Content "$log\$($j.Name).txt" -Encoding UTF8 | Select-String $(if ($ok) { ' OK \(|BASARISIZ' } else { 'KALDI|HATA|BASARISIZ|ASIMI|GIRDI' }) | ForEach-Object { "     $($_.Line.Trim())" }
        if (-not $ok) { Get-Content "$log\$($j.Name)_err.txt" | Select-Object -First 8 }
    }
}
try {
    $p = Start-Game 'import' "--headless --path `"$g`" --import"; Wait-Game $p
    if (Select-String -Path "$log\import*.txt" -Pattern 'ERROR' -Quiet) { $fail++; 'FAIL import errors'; Select-String -Path "$log\import*.txt" -Pattern 'ERROR' | Select-Object -First 5 | ForEach-Object Line }
    $h = "--headless --path `"$g`" --"; $v = "--path `"$g`" --"
    $jobs = @(); $neg = @()
    if ($sel -contains 'play') { foreach ($r in '1,2,5', '3,6', '4,7', '8,9A,9B,9C,10', '11,12', '13,14,15,16', '17,18,19', '20,F') { $jobs += Start-Game "play_$($r -replace ',', '_')" "$h --autotest-play --play=$r" }; Wait-Game $jobs; $jobs = @()
        & $Python -X utf8 "$PSScriptRoot\check_dialogue.py" (Get-ChildItem "$log\play_*.txt" | Where-Object Name -notlike '*_err.txt' | ForEach-Object FullName); if ($LASTEXITCODE) { $fail++; 'FAIL dialogue' } else { 'PASS dialogue' }; Add-Result 'dialogue' (-not $LASTEXITCODE) }
    if ($sel -contains 'skip') { foreach ($r in 18, 19) { $jobs += Start-Game "skip_$r" "$h --autotest-play --play=$r --play-skip" } }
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
    foreach ($s in @($srv) + $srvs) { if ($s -and -not $s.P.HasExited) { Get-CimInstance Win32_Process -Filter "ParentProcessId=$($s.P.Id)" | ForEach-Object { Stop-Process -Id $_.ProcessId -Confirm:$false -ErrorAction SilentlyContinue }; Stop-Process -Id $s.P.Id -Confirm:$false -ErrorAction SilentlyContinue } }
}
foreach ($k in $sum.Keys) { '{0,-26} {1} gecti, {2} kaldi' -f $k, $sum[$k][0], $sum[$k][1] }
"copy: $Out"; if ($fail) { "RESULT: FAILED ($fail)"; exit 1 } else { 'RESULT: ALL PASSED' }
