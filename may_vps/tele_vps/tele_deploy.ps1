# tele_deploy.ps1 (VPS 01/12/2026) - giai nen goi tele_vps: GrokWork/* -> C:\GrokWork\*, user_grokwork/* -> C:\Users\Administrator\GrokWork\*.
# File dang co bi ghi de -> sao luu truoc vao C:\GrokWork\backup_<ngay>_tele\ (giu cau truc). Khong dung tg_config/secrets.
param([Parameter(Mandatory=$true)][string]$Zip)
Add-Type -A System.IO.Compression.FileSystem
$bk = 'C:\GrokWork\backup_' + (Get-Date).ToString('yyyyMMdd_HHmm') + '_tele'
$z = [IO.Compression.ZipFile]::OpenRead($Zip); $n = 0; $b = 0
foreach ($e in $z.Entries) {
    if ($e.Name -eq '') { continue }
    $rel = $e.FullName -replace '/', '\'
    if ($rel -match 'tg_config|secrets') { continue }
    if ($rel.StartsWith('GrokWork\')) { $dst = Join-Path 'C:\' $rel }
    elseif ($rel.StartsWith('user_grokwork\')) { $dst = Join-Path 'C:\Users\Administrator\GrokWork' $rel.Substring(14) }
    else { continue }
    if (Test-Path $dst) {
        $bd = Join-Path $bk ($dst.Substring(3)); New-Item -ItemType Directory -Force (Split-Path $bd) | Out-Null
        Copy-Item $dst $bd -Force; $b++
    }
    New-Item -ItemType Directory -Force (Split-Path $dst) | Out-Null
    [IO.Compression.ZipFileExtensions]::ExtractToFile($e, $dst, $true); $n++
}
$z.Dispose()
Get-ChildItem C:\GrokWork -Recurse -Directory -Filter __pycache__ -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force -ErrorAction SilentlyContinue
Write-Output ("deployed {0} file, sao luu {1} file vao {2}" -f $n, $b, $bk)
