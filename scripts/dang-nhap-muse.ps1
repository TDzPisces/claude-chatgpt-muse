# Luu phien dang nhap muse.ai (cookie hatch_sess) cho muse-cli.
# NGUOI DUNG tu chay script nay trong PowerShell cua minh. Khong dan cookie vao chat.
# Lay cookie: dang nhap https://muse.ai trong Chrome -> F12 -> Application -> Cookies -> https://muse.ai -> hatch_sess -> Value
$dir = Join-Path $env:USERPROFILE '.config\muse-cli'
New-Item -ItemType Directory -Force -Path $dir | Out-Null
$file = Join-Path $dir 'cookies.txt'

$sec = Read-Host -AsSecureString 'Dan gia tri cookie hatch_sess roi nhan Enter (chu se bi an)'
$val = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec)).Trim()
if (-not $val) { Write-Host 'Chua nhap gi. Thoat.'; exit 1 }
if ($val -like 'hatch_sess=*') { $line = $val } else { $line = "hatch_sess=$val" }
[IO.File]::WriteAllText($file, $line + "`n")
icacls $file /inheritance:r /grant:r "$($env:USERNAME):(R,W)" | Out-Null

Write-Host "Da luu phien dang nhap vao $file"
Write-Host 'Quay lai Claude va nhan: da dang nhap Muse'
