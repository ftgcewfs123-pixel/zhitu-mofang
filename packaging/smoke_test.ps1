param(
    [Parameter(Mandatory = $true)][string]$Exe,
    [string]$Screenshot = ""
)

$ErrorActionPreference = "Stop"
# U+667A U+56FE U+9B54 U+65B9. Kept as code points so Windows PowerShell
# does not parse this file with the system ANSI code page.
$brand = -join ([char]0x667A, [char]0x56FE, [char]0x9B54, [char]0x65B9)
$root = Split-Path -Parent $Exe
$log = Join-Path $root "logs\server.log"
$proc = Start-Process -FilePath $Exe -WorkingDirectory $root -PassThru
$deadline = (Get-Date).AddMinutes(12)
$url = $null

function Stop-Zhitu($started) {
    if ($started -and -not $started.HasExited) {
        Stop-Process -Id $started.Id -Force -ErrorAction SilentlyContinue
    }
    Get-CimInstance Win32_Process -Filter "Name = 'pythonw.exe'" |
        Where-Object { $_.CommandLine -like "*iopaint.desktop*" } |
        ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
}

try {
    while ((Get-Date) -lt $deadline) {
        if ($proc.HasExited) {
            if (Test-Path $log) { Get-Content $log -Tail 80 }
            throw "launcher exited with code $($proc.ExitCode)"
        }
        $statusFile = Join-Path $root "logs\startup_status.json"
        if (Test-Path $statusFile) {
            $statusText = [System.IO.File]::ReadAllText($statusFile)
            if ($statusText -match '"error"\s*:\s*"') {
                if (Test-Path $log) { Get-Content $log -Tail 80 }
                throw "startup status reported an error"
            }
        }
        $serverAlive = Get-CimInstance Win32_Process -Filter "Name = 'pythonw.exe'" |
            Where-Object { $_.CommandLine -like "*iopaint.desktop*" }
        if (-not $serverAlive -and ((Get-Date) -gt $deadline.AddMinutes(-11))) {
            if (Test-Path $log) { Get-Content $log -Tail 80 }
            throw "embedded python exited before the local UI answered"
        }
        foreach ($port in 17356..17385) {
            try {
                $client = New-Object System.Net.WebClient
                $bytes = $client.DownloadData("http://127.0.0.1:$port/")
                $html = [System.Text.Encoding]::UTF8.GetString($bytes)
                if ($html.Contains($brand) -and $html.Contains("favicon.svg")) {
                    $url = "http://127.0.0.1:$port/"
                    break
                }
            } catch {
            }
        }
        if ($url) { break }
        Start-Sleep -Seconds 3
    }
    if (-not $url) {
        if (Test-Path $log) { Get-Content $log -Tail 80 }
        throw "local UI did not answer on 127.0.0.1"
    }
    $client = New-Object System.Net.WebClient
    $config = [System.Text.Encoding]::UTF8.GetString($client.DownloadData($url + "api/v1/server-config"))
    if ($config -notmatch "plugins") { throw "server-config was not the local API" }
    Write-Output "UI_OK $url"
    if ($Screenshot) {
        $edge = Join-Path $env:ProgramFiles "Microsoft\Edge\Application\msedge.exe"
        if (-not (Test-Path $edge)) {
            $edge = Join-Path ${env:ProgramFiles(x86)} "Microsoft\Edge\Application\msedge.exe"
        }
        if (-not (Test-Path $edge)) { throw "Edge was not found for the UI screenshot" }
        $profile = Join-Path $env:TEMP ("edge-smoke-" + [guid]::NewGuid().ToString("n"))
        $edgeArgs = @(
            "--headless=new",
            "--disable-gpu",
            "--user-data-dir=$profile",
            "--window-size=1440,900",
            "--screenshot=$Screenshot",
            $url
        )
        $shot = Start-Process -FilePath $edge -ArgumentList $edgeArgs -PassThru -WindowStyle Hidden
        if (-not $shot.WaitForExit(90000)) {
            Stop-Process -Id $shot.Id -Force -ErrorAction SilentlyContinue
            throw "screenshot timed out"
        }
        if (-not (Test-Path $Screenshot)) {
            $fallback = Join-Path (Get-Location) "screenshot.png"
            if (Test-Path $fallback) { Copy-Item $fallback $Screenshot -Force }
        }
        if (-not (Test-Path $Screenshot)) { throw "screenshot was not written" }
        Write-Output "SCREENSHOT $Screenshot"
    }
} finally {
    Stop-Zhitu $proc
    Start-Sleep -Seconds 2
}
