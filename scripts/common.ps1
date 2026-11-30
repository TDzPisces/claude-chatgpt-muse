# Ham dung chung cho cac script cua plugin video-giao-viec.

function Find-Codex {
    # 1. codex tren PATH (cai bang npm: npm i -g @openai/codex)
    $c = Get-Command codex -ErrorAction SilentlyContinue
    if ($c) { return $c.Source }
    # 2. Ban Codex cai tu Microsoft Store / app Codex desktop
    $pkg = Get-AppxPackage -Name 'OpenAI.Codex' -ErrorAction SilentlyContinue |
        Sort-Object Version -Descending | Select-Object -First 1
    if ($pkg) {
        $exe = Join-Path $pkg.InstallLocation 'app\resources\codex.exe'
        if (Test-Path $exe) { return $exe }
    }
    return $null
}

function Find-Python {
    foreach ($n in 'python', 'py') {
        $c = Get-Command $n -ErrorAction SilentlyContinue
        if ($c -and $c.Source -notmatch 'WindowsApps\\python') { return $c.Source }
    }
    return $null
}
