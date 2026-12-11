param(
    [Parameter(Mandatory = $true)][string]$Exe,
    [string]$Screenshot = ""
)

$ErrorActionPreference = "Stop"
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
        foreach ($port in 17356..17385) {
            try {
                $client = New-Object System.Net.WebClient
                $bytes = $client.DownloadData("http://127.0.0.1:$port/")
                $html = [System.Text.Encoding]::UTF8.GetString($bytes)
                if ($html -match "智图魔方" -and $html -match "favicon.svg") {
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
        $profile = Join-Path $env:TEMP ("edge-smoke-" + [guid]::NewGuid().ToString("n"))
        & $edge --headless=new --disable-gpu --user-data-dir="$profile" --window-size=1440,900 --screenshot="$Screenshot" $url
        if (-not (Test-Path $Screenshot)) { throw "screenshot was not written" }
    }
} finally {
    Stop-Zhitu $proc
    Start-Sleep -Seconds 2
}
