$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$paths = @(
  "node_modules",
  ".parcel-cache",
  "dist",
  "storage\\uploads",
  "storage\\exports",
  "__pycache__",
  "app\\__pycache__",
  "src\\__pycache__"
)

foreach ($p in $paths) {
  $full = Join-Path $root $p
  if (Test-Path $full) {
    try {
      Remove-Item -Recurse -Force $full
      Write-Host "Removed: $p"
    } catch {
      # Some native Node binaries can be locked; fall back to cmd rmdir where possible.
      cmd /c "rmdir /S /Q ""$full""" | Out-Null
      if (-not (Test-Path $full)) {
        Write-Host "Removed: $p (via rmdir)"
      } else {
        Write-Warning "Could not remove: $p (may be in use)"
      }
    }
  }
}

Write-Host "Done."
