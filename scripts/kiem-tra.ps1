# Kiem tra moi truong cho plugin video-giao-viec. In ra tung muc OK / THIEU.
$ErrorActionPreference = 'Continue'
. (Join-Path $PSScriptRoot 'common.ps1')

function Show($name, $ok, $note) {
    $s = if ($ok) { 'OK   ' } else { 'THIEU' }
    Write-Output ("[{0}] {1} - {2}" -f $s, $name, $note)
}

# Codex CLI (ChatGPT)
$codex = Find-Codex
if ($codex) {
    Show 'Codex CLI' $true $codex
    $login = ((& $codex login status 2>&1 | ForEach-Object { $_.ToString() }) -join ' ').Trim()
    Show 'Codex dang nhap' ($login -match 'Logged in') $login
} else {
    Show 'Codex CLI' $false 'Cai app Codex (Microsoft Store) hoac: npm i -g @openai/codex'
}

# Python + muse-cli
$py = Find-Python
if ($py) {
    Show 'Python' $true $py
    $v = (& $py -c "import importlib.metadata as m; print(m.version('muse-cli'))" 2>$null | Out-String).Trim()
    Show 'muse-cli' ([bool]$v) ($(if ($v) { "phien ban $v" } else { 'chua cai: python -m pip install --user muse-cli' }))
} else {
    Show 'Python' $false 'Cai Python 3.10+ tu python.org (tick Add to PATH)'
}

# Cookie muse.ai (chi kiem tra co file, khong doc noi dung)
$cookie = Join-Path $env:USERPROFILE '.config\muse-cli\cookies.txt'
Show 'Dang nhap muse.ai' (Test-Path $cookie) ($(if (Test-Path $cookie) { $cookie } else { 'chua co cookie: chay dang-nhap-muse.ps1' }))

# ffmpeg (de kiem tra video; khong bat buoc)
$ff = Get-Command ffmpeg -ErrorAction SilentlyContinue
Show 'ffmpeg (tuy chon)' ([bool]$ff) ($(if ($ff) { $ff.Source } else { 'winget install Gyan.FFmpeg  (hoac pip install imageio-ffmpeg)' }))
