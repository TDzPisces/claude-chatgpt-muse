# Giao viec tao hinh cho ChatGPT qua Codex CLI.
# Doc cac file prompt-anh-*.txt trong thu muc du an, tao anh-*.png tuong ung.
# Anh dau tien (theo thu tu ten) duoc dung lam anh tham chieu cho cac anh sau de giu khuon mat.
param(
    [Parameter(Mandatory = $true)][string]$Dir,
    [string]$Ratio = '9:16',
    [string]$Model = '',
    # Chi tao lai mot so anh, vd: -Only B  hoac  -Only B,C  (anh khac giu nguyen, dung lam tham chieu)
    [string[]]$Only = @()
)
$ErrorActionPreference = 'Continue'
. (Join-Path $PSScriptRoot 'common.ps1')

$codex = Find-Codex
if (-not $codex) { Write-Output 'LOI: khong tim thay Codex CLI. Chay kiem-tra.ps1.'; exit 1 }
$Dir = (Resolve-Path $Dir).Path
$prompts = Get-ChildItem $Dir -Filter 'prompt-anh-*.txt' | Sort-Object Name
if (-not $prompts) { Write-Output "LOI: khong co file prompt-anh-*.txt trong $Dir"; exit 1 }

# Anh that cua nguoi dung (neu co): anh-goc.jpg/.jpeg/.png/.webp -> dinh kem cho Codex de giu dung khuon mat
$goc = Get-ChildItem $Dir -File | Where-Object { $_.Name -match '^anh-goc\.(jpe?g|png|webp)$' } | Select-Object -First 1

$orient = if ($Ratio -eq '9:16') { 'VERTICAL 9:16 portrait' } elseif ($Ratio -eq '16:9') { 'LANDSCAPE 16:9' } else { "aspect ratio $Ratio" }
$steps = @()
$first = $null
foreach ($p in $prompts) {
    $key = $p.BaseName -replace '^prompt-anh-', ''
    if ($key -eq 'goc') { continue }
    $out = "anh-$key.png"
    if ($Only.Count -gt 0 -and ($Only -notcontains $key)) {
        # Khong tao lai anh nay; neu da co thi van dung lam anh tham chieu cho cac anh sau
        if (-not $first -and (Test-Path (Join-Path $Dir $out))) { $first = $out }
        continue
    }
    $old = Join-Path $Dir $out
    if (Test-Path $old) {
        $n = 1; while (Test-Path (Join-Path $Dir "anh-$key-cu$n.png")) { $n++ }
        Rename-Item $old "anh-$key-cu$n.png"
    }
    if (-not $first) {
        $steps += "- Read $($p.Name) and generate an image from it. Save it in this folder as $out."
        $first = $out
    } else {
        $steps += "- Read $($p.Name) and generate an image from it, using $first as the reference image so the main character's face stays exactly the same. Save it as $out."
    }
}

# Chi dan cho Codex viet bang ASCII (PowerShell 5.1 lam hong ky tu co dau khi pipe vao stdin);
# noi dung tieng Viet nam trong cac file prompt, Codex tu doc.
$instr = @"
Create images with your NATIVE built-in image generation tool. Do NOT use Canva or any other app connector, and do NOT use an API-key script.
Every image must be $orient, photorealistic, with natural true-to-life colors.
If the tool saves files elsewhere (for example under ~/.codex/generated_images), copy them into this folder.
$(if ($goc) { "The attached photo ($($goc.Name)) is the real person (the user himself, who consents). In EVERY image keep his face, glasses, hairstyle and build exactly like that photo; pass it to the image tool as the identity reference. Never overwrite $($goc.Name)." })
Steps, in order:
$($steps -join "`n")
Only work inside this folder and do not modify any other file. When done, print the full path of every image.
"@

$cargs = @('exec', '--skip-git-repo-check', '--sandbox', 'workspace-write', '-C', $Dir)
if ($Model) { $cargs += @('-m', $Model) }
if ($goc) { $cargs += "--image=$($goc.FullName)" }
$cargs += '-'
$instr | & $codex @cargs 2>&1 | Select-Object -Last 15

Write-Output '--- KET QUA ---'
Get-ChildItem $Dir -Filter 'anh-*.png' | Select-Object Name, Length | Format-Table -AutoSize | Out-String
