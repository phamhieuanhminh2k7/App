# Pictures of the design mock at one moment each (headless Chrome, nothing else): design\shots\<name>.png
# usage: powershell -File design\shots.ps1 [names...]
param([string[]]$names = @("start", "script", "note", "broke", "plan", "back", "done", "adjust", "chat"))
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$out = Join-Path $here "shots"; New-Item -ItemType Directory -Force $out | Out-Null
$chrome = "C:\Program Files\Google\Chrome\Application\chrome.exe"
$page = "file:///" + ($here -replace "\\", "/") + "/workflow%20page.html"
foreach ($n in $names) {
  $png = Join-Path $out "$n.png"
  $tmp = Join-Path $env:TEMP ("mock-shot-" + [guid]::NewGuid().ToString("N"))
  & $chrome --headless=new --disable-gpu --hide-scrollbars --mute-audio --no-first-run "--user-data-dir=$tmp" --window-size=1600,900 --virtual-time-budget=60000 "--screenshot=$png" "$page#shot=$n" 2>$null | Out-Null
  Start-Sleep -Milliseconds 300
  Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
  if (Test-Path $png) { "$n ok" } else { "$n MISSING" }
}
