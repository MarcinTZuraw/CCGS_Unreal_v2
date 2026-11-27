<#
.SYNOPSIS
  Full CCGS test suite, one process per test file (pytest, then the file run
  directly), plus team/toolchain validate and third_party_check.

.DESCRIPTION
  Writes <OutDir>\SUMMARY.tsv with one row per file.

  Exit code -1 (0xFFFFFFFF) is never produced by pytest (0-5) or by
  unittest (0/1). On Windows it means the python process was terminated
  from outside (TerminateProcess), e.g. when another shell session that owns
  the console is killed or something runs Stop-Process on python.exe.
  Such a run has no result line. This runner re-runs that file (up to
  -MaxRetries times), keeps each killed log as *.killed<n>, and records the
  number of retries in the killed_retries column, so a kill is visible and
  never counted as pass, fail or skip. Real failures are never retried.

.EXAMPLE
  powershell -File tools\run_full_suite.ps1 -OutDir <logs>\run1 [-Python <venv>\Scripts\python.exe]
  -Python defaults to $env:CCGS_PYTHON, then the first python3/python/py >= 3.8.
  pytest must be installed in that interpreter.
#>
param(
  [Parameter(Mandatory = $true)][string]$OutDir,
  [string]$Python = $env:CCGS_PYTHON,
  [int]$MaxRetries = 3
)
$ErrorActionPreference = 'Continue'
if (-not $Python) {
  # Same probe as tools\team.ps1: skip the Microsoft Store alias stub, require >= 3.8.
  foreach ($c in 'python3', 'python', 'py') {
    if (Get-Command $c -ErrorAction SilentlyContinue) {
      & $c -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)" 2>$null
      if ($LASTEXITCODE -eq 0) { $Python = (Get-Command $c).Source; break }
    }
  }
  if (-not $Python) { [Console]::Error.WriteLine('python >= 3.8 not found'); exit 2 }
}
Set-Location (Split-Path -Parent $PSScriptRoot)
New-Item -ItemType Directory -Force $OutDir | Out-Null
$env:PYTHONIOENCODING = 'utf-8'
$files = @(Get-ChildItem tools\test_*.py) + @(Get-ChildItem tests -Recurse -Filter test_*.py)
$summary = @()

function Invoke-Once([string]$argList, [string]$log, [string]$okPattern) {
  $n = 0
  do {
    $p = Start-Process $Python -ArgumentList $argList -NoNewWindow -Wait -PassThru `
      -RedirectStandardOutput $log -RedirectStandardError "$log.err"
    $text = Get-Content $log, "$log.err" -ErrorAction SilentlyContinue
    $killed = ($p.ExitCode -eq -1) -and -not ($text | Where-Object { $_ -match $okPattern })
    if ($killed) {
      Copy-Item $log "$log.killed$n" -Force
      Copy-Item "$log.err" "$log.err.killed$n" -Force -ErrorAction SilentlyContinue
      $n++
    }
  } while ($killed -and $n -lt $MaxRetries)
  return @($p.ExitCode, $n)
}

$pytestLine = '^=*\s*\d+ (passed|failed|error|errors|skipped)|no tests ran'
foreach ($f in $files) {
  $rel = (Resolve-Path -Relative $f.FullName) -replace '^\.\\', ''
  $log = Join-Path $OutDir (($rel -replace '[\\/:.]', '_') + '.log')
  $r1 = Invoke-Once "-m pytest -q -rs -p no:cacheprovider `"$rel`"" $log $pytestLine
  $last = Get-Content $log | Where-Object { $_ -match $pytestLine } | Select-Object -Last 1
  $log2 = $log + '.direct'
  $r2 = Invoke-Once "`"$rel`"" $log2 '^(OK|FAILED)'
  $ran = (Get-Content "$log2.err", $log2 -ErrorAction SilentlyContinue |
    Where-Object { $_ -match '^(Ran \d+|OK|FAILED)' }) -join ' '
  $summary += "{0}`tpytest_exit={1}`t{2}`tdirect_exit={3}`t{4}`tkilled_retries={5}/{6}" -f `
    $rel, $r1[0], $last, $r2[0], $ran, $r1[1], $r2[1]
}
foreach ($c in @('tools\team.py validate', 'tools\toolchain.py validate', 'tools\third_party_check.py')) {
  $log = Join-Path $OutDir (($c -replace '[\\/:. ]', '_') + '.log')
  $p = Start-Process $Python -ArgumentList $c -NoNewWindow -Wait -PassThru `
    -RedirectStandardOutput $log -RedirectStandardError "$log.err"
  $summary += "{0}`texit={1}`t{2}" -f $c, $p.ExitCode, (Get-Content $log -Tail 1)
}
$summary | Set-Content (Join-Path $OutDir 'SUMMARY.tsv') -Encoding utf8
$summary
