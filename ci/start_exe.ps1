# Starts the packaged program and succeeds once its main window is open and stays open.
# A missing file in the package shows up here as a program that ends or opens an error window.
param([Parameter(Mandatory)][string]$Path)

$name = [IO.Path]::GetFileNameWithoutExtension($Path)
$process = Start-Process -FilePath $Path -PassThru

function Get-Titles {
    @(Get-Process -Name $name -ErrorAction SilentlyContinue | ForEach-Object { $_.MainWindowTitle } | Where-Object { $_ })
}

$titles = @()
$deadline = (Get-Date).AddSeconds(120)
while ((Get-Date) -lt $deadline -and -not $process.HasExited) {
    $titles = Get-Titles
    if ($titles) { break }
    Start-Sleep -Seconds 1
}

# Long enough for the map page and everything else that loads after the window
Start-Sleep -Seconds 10
$titles = Get-Titles
$hasExited = $process.HasExited
Get-Process -Name $name -ErrorAction SilentlyContinue | Stop-Process -Force

Write-Host "Windows found: $($titles -join ' | ')"
if ($hasExited) { Write-Error "The program ended on its own, exit code $($process.ExitCode)"; exit 1 }
if (-not ($titles -like '*COYPU*')) { Write-Error "The main window did not open"; exit 1 }
Write-Host "The program started and its main window is open."
