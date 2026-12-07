# VPS log rotation for C:\GrokWork
# - Compress stale/large logs and jsonl (not state, not secrets, not vps_backup)
# - Keep archives 30 days
# - Never touch live feed *.scid (append-only); only record size
# - Safe to run daily via task VPS-LogRotate
$ErrorActionPreference = 'Continue'
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$Root = 'C:\GrokWork'
$ArchiveRoot = 'C:\GrokWork\logs\archive'
$Report = 'C:\GrokWork\logs\rotate_last.txt'
$KeepDays = 30
$CompressAfterDays = 14
$SizeCapMB = 50
$Now = Get-Date

$SkipDirNames = @('secrets', 'vps_backup', 'state', '__pycache__')
$SkipDirRegex = '\\(secrets|vps_backup|state|__pycache__)(\\|$)'
$SkipNameRegex = '^(engine_state|he_config|tg_config|config|.*password.*|.*token.*|.*secret.*|.*credential.*)\.'
$RotateExt = @('.log', '.jsonl', '.out', '.err', '.txt')
# Only rotate known log-like txt names, not all txt (walls.txt, levels)
$TxtAllow = @('watchdog', 'log', 'trace', 'debug', 'error', 'out', 'err')

function IsSkippedDir([string]$path) {
  return ($path -match $SkipDirRegex)
}

function ShouldConsider([System.IO.FileInfo]$f) {
  if (IsSkippedDir $f.DirectoryName) { return $false }
  if ($f.Name -match $SkipNameRegex) { return $false }
  if ($f.Extension -eq '.scid') { return $false }
  if ($f.Extension -eq '.pkl') { return $false }
  if ($f.Name -like '*.jsonl.gz') { return $false }  # already compressed daily dumps; age-cleaned separately
  $ext = $f.Extension.ToLowerInvariant()
  if ($ext -in @('.log', '.jsonl', '.out', '.err')) { return $true }
  if ($ext -eq '.txt' -and ($TxtAllow | Where-Object { $f.BaseName -match $_ })) { return $true }
  return $false
}

function EnsureDir($p) {
  if (-not (Test-Path $p)) { New-Item -ItemType Directory -Path $p -Force | Out-Null }
}

EnsureDir $ArchiveRoot
EnsureDir (Split-Path $Report)

$lines = New-Object System.Collections.Generic.List[string]
function Log($m) { $script:lines.Add(('{0} {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $m)) | Out-Null }

Log ("START keep={0}d compress_after={1}d cap={2}MB" -f $KeepDays, $CompressAfterDays, $SizeCapMB)

# Report live feed sizes (do not modify)
$feedDir = Join-Path $Root 'feeds'
if (Test-Path $feedDir) {
  Get-ChildItem $feedDir -Filter '*.scid' -File -Force -ErrorAction SilentlyContinue | ForEach-Object {
    Log ("FEED scid {0:N1} MB created={1:yyyy-MM-dd HH:mm} write={2:yyyy-MM-dd HH:mm} {3}" -f ($_.Length/1MB), $_.CreationTime, $_.LastWriteTime, $_.Name)
  }
}

$compressed = 0; $compBytes = 0L; $deletedArch = 0; $delArchBytes = 0L
$deletedOldGz = 0

if (Test-Path $Root) {
  $files = Get-ChildItem $Root -Recurse -File -Force -ErrorAction SilentlyContinue
  foreach ($f in $files) {
    if (-not (ShouldConsider $f)) { continue }
    $ageDays = ($Now - $f.LastWriteTime).TotalDays
    $sizeMB = $f.Length / 1MB
    $stale = $ageDays -ge $CompressAfterDays
    $tooBig = $sizeMB -ge $SizeCapMB
    if (-not ($stale -or $tooBig)) { continue }
    # skip files written in the last 10 minutes (likely live)
    if (($Now - $f.LastWriteTime).TotalMinutes -lt 10) {
      Log ("SKIP live {0:N1} MB {1}" -f $sizeMB, $f.FullName)
      continue
    }
    try {
      $rel = $f.FullName.Substring($Root.Length).TrimStart('\')
      $destDir = Join-Path $ArchiveRoot (Split-Path $rel)
      EnsureDir $destDir
      $stamp = $f.LastWriteTime.ToString('yyyyMMdd-HHmmss')
      $zipName = '{0}.{1}.zip' -f $f.Name, $stamp
      $zipPath = Join-Path $destDir $zipName
      if (Test-Path $zipPath) { $zipPath = Join-Path $destDir ('{0}.{1}.{2}.zip' -f $f.Name, $stamp, $Now.ToString('HHmmss')) }
      Compress-Archive -LiteralPath $f.FullName -DestinationPath $zipPath -CompressionLevel Optimal -Force
      if (Test-Path $zipPath) {
        $compBytes += $f.Length
        $compressed++
        if ($tooBig -and -not $stale) {
          # size cap on a still-active log: truncate after archive (keep file, empty it)
          # only if last write > 10 min already checked
          Clear-Content -LiteralPath $f.FullName -ErrorAction Stop
          Log ("ARCHIVED+TRUNC {0:N1} MB -> {1}" -f $sizeMB, $zipPath)
        } else {
          Remove-Item -LiteralPath $f.FullName -Force -ErrorAction Stop
          Log ("ARCHIVED+DEL {0:N1} MB age={1:N1}d -> {2}" -f $sizeMB, $ageDays, $zipPath)
        }
      }
    } catch {
      Log ("FAIL {0}: {1}" -f $f.FullName, $_.Exception.Message)
    }
  }

  # already-compressed daily dumps older than KeepDays (fxa_raw etc.)
  Get-ChildItem $Root -Recurse -File -Force -ErrorAction SilentlyContinue |
    Where-Object { $_.Name -like '*.jsonl.gz' -and -not (IsSkippedDir $_.DirectoryName) -and ($Now - $_.LastWriteTime).TotalDays -ge $KeepDays } |
    ForEach-Object {
      try {
        $sz = $_.Length
        Remove-Item -LiteralPath $_.FullName -Force -ErrorAction Stop
        $deletedOldGz++
        $delArchBytes += $sz
        Log ("DEL old gz {0:N1} MB {1}" -f ($sz/1MB), $_.FullName)
      } catch { Log ("FAIL del gz {0}: {1}" -f $_.FullName, $_.Exception.Message) }
    }
}

# prune archives older than KeepDays
if (Test-Path $ArchiveRoot) {
  Get-ChildItem $ArchiveRoot -Recurse -File -Force -ErrorAction SilentlyContinue |
    Where-Object { ($Now - $_.LastWriteTime).TotalDays -ge $KeepDays } |
    ForEach-Object {
      try {
        $sz = $_.Length
        Remove-Item -LiteralPath $_.FullName -Force
        $deletedArch++
        $delArchBytes += $sz
        Log ("DEL archive {0:N1} MB {1}" -f ($sz/1MB), $_.FullName)
      } catch { Log ("FAIL del archive {0}: {1}" -f $_.FullName, $_.Exception.Message) }
    }
}

Log ("DONE compressed={0} src_MB={1:N1} archives_deleted={2} gz_deleted={3} removed_MB={4:N1}" -f $compressed, ($compBytes/1MB), $deletedArch, $deletedOldGz, ($delArchBytes/1MB))
$lines | Set-Content -Path $Report -Encoding UTF8
$lines | ForEach-Object { Write-Host $_ }
