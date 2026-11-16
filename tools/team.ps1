# PowerShell launcher for tools/team.py (ASCII only on purpose: Windows PowerShell 5.1 reads BOM-less files as ANSI).
# Usage: ./tools/team.ps1 <team.py arguments...>
# Skips the Microsoft Store "python3" alias stub: each candidate must actually run.
$d = $PSScriptRoot
foreach ($py in 'python3', 'python', 'py') {
  if (Get-Command $py -ErrorAction SilentlyContinue) {
    & $py -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" 2>$null
    if ($LASTEXITCODE -eq 0) { & $py (Join-Path $d 'team.py') @args; exit $LASTEXITCODE }
  }
}
[Console]::Error.WriteLine('python >= 3.8 not found')
exit 2
