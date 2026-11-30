# Ham dung chung cho cac script cua plugin video-giao-viec (chi dung Muse).

function Find-Python {
    foreach ($n in 'python', 'py') {
        $c = Get-Command $n -ErrorAction SilentlyContinue
        if ($c -and $c.Source -notmatch 'WindowsApps\\python') { return $c.Source }
    }
    return $null
}
