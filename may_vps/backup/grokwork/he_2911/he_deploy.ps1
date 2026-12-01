param([string]$zip)
Add-Type -A System.IO.Compression.FileSystem
$z=[IO.Compression.ZipFile]::OpenRead($zip)
foreach($e in $z.Entries){ if($e.Name -eq ''){continue}; $d=Join-Path 'C:\GrokWork' ($e.FullName -replace '/','\'); New-Item -ItemType Directory -Force (Split-Path $d) | Out-Null; [IO.Compression.ZipFileExtensions]::ExtractToFile($e,$d,$true) }
$z.Dispose(); Remove-Item -Recurse -Force C:\GrokWork\he_2911\__pycache__ -ErrorAction SilentlyContinue
"deployed " + (Get-Item C:\GrokWork\he_2911\he_cfd.py).Length
