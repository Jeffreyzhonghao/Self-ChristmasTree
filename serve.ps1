param([int]$Port = 8818, [string]$Bind = "127.0.0.1")

# MochiTree photo skin - local static server (Windows PowerShell)
$root = $PSScriptRoot
Set-Location $root

$found = $null
foreach ($cand in @('python', 'python3', 'py')) {
  $cmd = Get-Command $cand -ErrorAction SilentlyContinue
  if ($cmd) { $found = $cmd.Source; break }
}

if (-not $found) {
  Write-Host 'Python not found. Any static server pointed at this folder works, e.g.: npx serve .'
  exit 1
}

Write-Host "serving: $root"
Write-Host "open:    http://$Bind`:$Port/"
Write-Host 'press Ctrl+C to stop'
if ([System.IO.Path]::GetFileNameWithoutExtension($found) -eq 'py') {
  & $found -3 -m http.server $Port --bind $Bind
} else {
  & $found -m http.server $Port --bind $Bind
}
