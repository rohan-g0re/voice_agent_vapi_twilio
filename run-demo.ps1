param(
    [switch]$Stop,
    [switch]$Restart,
    [int]$BackendPort = 8010,
    [int]$FrontendPort = 3010,
    [string]$BackendHost = "127.0.0.1",
    [string]$FrontendHost = "127.0.0.1",
    [switch]$SkipVapiUpdate
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $Root

$RunDir = Join-Path $Root ".run"
$BackendLog = Join-Path $Root "backend\dev-server.$BackendPort.log"
$BackendErrLog = Join-Path $Root "backend\dev-server.$BackendPort.err.log"
$TunnelLog = Join-Path $Root "backend\cloudflared.$BackendPort.log"
$TunnelErrLog = Join-Path $Root "backend\cloudflared.$BackendPort.err.log"
$FrontendLog = Join-Path $Root "frontend\dev-server.$FrontendPort.log"
$FrontendErrLog = Join-Path $Root "frontend\dev-server.$FrontendPort.err.log"
$Cloudflared = Join-Path $Root ".tools\cloudflared.exe"

$VapiAssistantId = $env:VAPI_ASSISTANT_ID
if (-not $VapiAssistantId) { $VapiAssistantId = "fea81165-9fdd-4826-9ef8-bf922253b647" }
$VapiBookingToolId = $env:VAPI_BOOKING_TOOL_ID
if (-not $VapiBookingToolId) { $VapiBookingToolId = "aeaa1636-73a2-44ba-98b6-50b050e34db0" }
$VapiEscalationToolId = $env:VAPI_ESCALATION_TOOL_ID
if (-not $VapiEscalationToolId) { $VapiEscalationToolId = "2e9f6bd7-38ee-4955-a60f-9ddc995c1892" }

New-Item -ItemType Directory -Force $RunDir | Out-Null

function Stop-PidFile {
    param([string]$Name)
    $path = Join-Path $RunDir "$Name.pid"
    if (-not (Test-Path $path)) { return }
    $procId = (Get-Content $path -ErrorAction SilentlyContinue | Select-Object -First 1)
    if ($procId) {
        Stop-Process -Id ([int]$procId) -Force -ErrorAction SilentlyContinue
    }
    Remove-Item -LiteralPath $path -Force -ErrorAction SilentlyContinue
}

function Stop-Port {
    param([int]$Port)
    Get-NetTCPConnection -LocalPort $Port -ErrorAction SilentlyContinue |
        Where-Object { $_.State -eq "Listen" } |
        ForEach-Object { Stop-Process -Id $_.OwningProcess -Force -ErrorAction SilentlyContinue }
}

function Stop-Demo {
    Stop-PidFile "frontend"
    Stop-PidFile "tunnel"
    Stop-PidFile "backend"
    Stop-Port $FrontendPort
    Stop-Port $BackendPort
}

function Load-EnvFile {
    param([string]$Path)
    if (-not (Test-Path $Path)) {
        throw "Missing .env at repo root: $Path"
    }
    foreach ($line in Get-Content $Path) {
        $trimmed = $line.Trim()
        if (-not $trimmed -or $trimmed.StartsWith("#") -or -not $trimmed.Contains("=")) {
            continue
        }
        $parts = $trimmed.Split("=", 2)
        $key = $parts[0].Trim()
        if ($key -notmatch "^[A-Za-z_][A-Za-z0-9_]*$") {
            continue
        }
        $value = $parts[1].Trim().Trim('"').Trim("'")
        [Environment]::SetEnvironmentVariable($key, $value, "Process")
    }
}

function Test-HttpOk {
    param([string]$Url, [int]$TimeoutSeconds = 5)
    if (Get-Command curl.exe -ErrorAction SilentlyContinue) {
        $oldPreference = $ErrorActionPreference
        try {
            $ErrorActionPreference = "Continue"
            & curl.exe -fsS --max-time $TimeoutSeconds $Url 1>$null 2>$null
            return $LASTEXITCODE -eq 0
        } finally {
            $ErrorActionPreference = $oldPreference
        }
    }
    try {
        Invoke-WebRequest -Uri $Url -TimeoutSec $TimeoutSeconds -UseBasicParsing | Out-Null
        return $true
    } catch {
        return $false
    }
}

function Wait-Url {
    param([string]$Label, [string]$Url, [string]$LogPath)
    for ($i = 0; $i -lt 60; $i++) {
        if (Test-HttpOk $Url 5) { return }
        Start-Sleep -Seconds 1
    }
    Write-Host "$Label did not become ready at $Url" -ForegroundColor Red
    if (Test-Path $LogPath) {
        Write-Host "--- $LogPath tail ---"
        Get-Content $LogPath -Tail 80
    }
    $errPath = $LogPath -replace "\.log$", ".err.log"
    if (Test-Path $errPath) {
        Write-Host "--- $errPath tail ---"
        Get-Content $errPath -Tail 80
    }
    throw "$Label failed to start"
}

function Find-BackendPython {
    $candidates = @()
    if ($env:BACKEND_PYTHON) { $candidates += $env:BACKEND_PYTHON }
    $candidates += @(
        "D:\Program_Files\miniconda3\python.exe",
        "python"
    )

    foreach ($candidate in $candidates) {
        try {
            $result = & $candidate -c "import fastapi, uvicorn; print('ok')" 2>$null
            if ($LASTEXITCODE -eq 0 -and $result -contains "ok") {
                return $candidate
            }
        } catch {
        }
    }
    throw "Could not find a Python executable with fastapi and uvicorn. Set BACKEND_PYTHON to the correct python.exe."
}

function Ensure-Cloudflared {
    if (Test-Path $Cloudflared) { return }
    Write-Host "cloudflared not found. Downloading to .tools\cloudflared.exe ..."
    New-Item -ItemType Directory -Force (Split-Path $Cloudflared -Parent) | Out-Null
    Invoke-WebRequest `
        -Uri "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe" `
        -OutFile $Cloudflared
}

function Get-VapiApiKey {
    if ($env:VAPI_API_KEY) { return $env:VAPI_API_KEY }
    $config = Join-Path $HOME ".vapi-cli.yaml"
    if (-not (Test-Path $config)) { return $null }
    $line = Get-Content $config | Where-Object { $_ -match "^api_key:" } | Select-Object -First 1
    if (-not $line) { return $null }
    return ($line -split ":", 2)[1].Trim()
}

function Invoke-VapiJson {
    param(
        [string]$Method,
        [string]$Url,
        [object]$Body,
        [string]$ApiKey
    )
    $headers = @{ Authorization = "Bearer $ApiKey" }
    if ($null -eq $Body) {
        return Invoke-RestMethod -Method $Method -Uri $Url -Headers $headers -TimeoutSec 30
    }
    return Invoke-RestMethod `
        -Method $Method `
        -Uri $Url `
        -Headers $headers `
        -ContentType "application/json" `
        -Body ($Body | ConvertTo-Json -Depth 30) `
        -TimeoutSec 30
}

function Update-VapiUrls {
    param([string]$PublicUrl)
    if ($SkipVapiUpdate) {
        Write-Host "Skipping Vapi update because -SkipVapiUpdate was supplied."
        return
    }

    $apiKey = Get-VapiApiKey
    if (-not $apiKey) {
        Write-Host "Vapi API key not found. Skipping Vapi URL update." -ForegroundColor Yellow
        Write-Host "Update Vapi manually with base URL: $PublicUrl"
        return
    }

    $assistant = Invoke-VapiJson `
        -Method "GET" `
        -Url "https://api.vapi.ai/assistant/$VapiAssistantId" `
        -Body $null `
        -ApiKey $apiKey

    $model = $assistant.model
    $model.url = "$PublicUrl/api/llm"
    $server = $assistant.server
    if (-not $server) {
        $server = [pscustomobject]@{}
    }
    $server | Add-Member -NotePropertyName "url" -NotePropertyValue "$PublicUrl/api/vapi/events/call-ended" -Force
    $server | Add-Member -NotePropertyName "timeoutSeconds" -NotePropertyValue 20 -Force

    Invoke-VapiJson `
        -Method "PATCH" `
        -Url "https://api.vapi.ai/assistant/$VapiAssistantId" `
        -ApiKey $apiKey `
        -Body @{
            model = $model
            server = $server
            serverMessages = @("end-of-call-report")
        } | Out-Null

    Invoke-VapiJson `
        -Method "PATCH" `
        -Url "https://api.vapi.ai/tool/$VapiBookingToolId" `
        -ApiKey $apiKey `
        -Body @{ server = @{ url = "$PublicUrl/api/vapi/tools/create-booking"; timeoutSeconds = 20 } } | Out-Null

    Invoke-VapiJson `
        -Method "PATCH" `
        -Url "https://api.vapi.ai/tool/$VapiEscalationToolId" `
        -ApiKey $apiKey `
        -Body @{ server = @{ url = "$PublicUrl/api/vapi/tools/create-escalation"; timeoutSeconds = 20 } } | Out-Null

    Write-Host "Vapi assistant and tool URLs updated."
}

if ($Stop) {
    Stop-Demo
    Write-Host "Stopped demo processes."
    exit 0
}

if ($Restart) {
    Stop-Demo
}

Load-EnvFile (Join-Path $Root ".env")
$BackendPython = Find-BackendPython
Ensure-Cloudflared
Remove-Item -LiteralPath $BackendLog, $BackendErrLog, $TunnelLog, $TunnelErrLog, $FrontendLog, $FrontendErrLog -Force -ErrorAction SilentlyContinue

Write-Host "Starting backend on http://${BackendHost}:$BackendPort ..."
$backendProcess = Start-Process `
    -FilePath $BackendPython `
    -WorkingDirectory $Root `
    -WindowStyle Hidden `
    -PassThru `
    -RedirectStandardOutput $BackendLog `
    -RedirectStandardError $BackendErrLog `
    -ArgumentList @("-m", "uvicorn", "app.main:app", "--app-dir", "backend", "--host", $BackendHost, "--port", "$BackendPort")
Set-Content (Join-Path $RunDir "backend.pid") $backendProcess.Id
Wait-Url "Backend" "http://${BackendHost}:$BackendPort/api/health" $BackendLog

Write-Host "Starting Cloudflare tunnel ..."
Remove-Item -LiteralPath $TunnelLog -Force -ErrorAction SilentlyContinue
$tunnelProcess = Start-Process $Cloudflared `
    -WindowStyle Hidden `
    -PassThru `
    -RedirectStandardOutput $TunnelLog `
    -RedirectStandardError $TunnelErrLog `
    -ArgumentList @("tunnel", "--url", "http://${BackendHost}:$BackendPort", "--no-autoupdate")
Set-Content (Join-Path $RunDir "tunnel.pid") $tunnelProcess.Id

$publicUrl = $null
for ($i = 0; $i -lt 60; $i++) {
    $tunnelLogPaths = @($TunnelLog, $TunnelErrLog) | Where-Object { Test-Path $_ }
    if ($tunnelLogPaths.Count -gt 0) {
        $match = Select-String -Path $tunnelLogPaths -Pattern "https://[-a-z0-9]+\.trycloudflare\.com" |
            Select-Object -First 1
        if ($match) {
            $publicUrl = $match.Matches[0].Value
            if (Test-HttpOk "$publicUrl/api/health" 10) {
                break
            }
        }
    }
    Start-Sleep -Seconds 1
}
if (-not $publicUrl) {
    if (Test-Path $TunnelLog) { Get-Content $TunnelLog -Tail 120 }
    if (Test-Path $TunnelErrLog) { Get-Content $TunnelErrLog -Tail 120 }
    throw "Could not determine Cloudflare tunnel URL"
}

Update-VapiUrls $publicUrl

if (-not (Test-Path (Join-Path $Root "frontend\node_modules"))) {
    Write-Host "Installing frontend dependencies ..."
    Push-Location (Join-Path $Root "frontend")
    npm install
    Pop-Location
}

Write-Host "Starting dashboard on http://${FrontendHost}:$FrontendPort ..."
$env:NEXT_PUBLIC_API_BASE_URL = "http://${BackendHost}:$BackendPort"
$npm = (Get-Command npm.cmd -ErrorAction SilentlyContinue).Source
if (-not $npm) { $npm = (Get-Command npm -ErrorAction Stop).Source }
$frontendProcess = Start-Process `
    -FilePath $npm `
    -WorkingDirectory (Join-Path $Root "frontend") `
    -WindowStyle Hidden `
    -PassThru `
    -RedirectStandardOutput $FrontendLog `
    -RedirectStandardError $FrontendErrLog `
    -ArgumentList @("run", "dev", "--", "--hostname", $FrontendHost, "--port", "$FrontendPort")
Set-Content (Join-Path $RunDir "frontend.pid") $frontendProcess.Id
Wait-Url "Dashboard" "http://${FrontendHost}:$FrontendPort" $FrontendLog

Write-Host ""
Write-Host "Demo is running." -ForegroundColor Green
Write-Host ""
Write-Host "Dashboard:"
Write-Host "  http://${FrontendHost}:$FrontendPort"
Write-Host ""
Write-Host "Public backend:"
Write-Host "  $publicUrl"
Write-Host ""
Write-Host "Vapi URLs:"
Write-Host "  Custom LLM base:      $publicUrl/api/llm"
Write-Host "  Booking tool:         $publicUrl/api/vapi/tools/create-booking"
Write-Host "  Escalation tool:      $publicUrl/api/vapi/tools/create-escalation"
Write-Host "  End-of-call webhook:  $publicUrl/api/vapi/events/call-ended"
Write-Host ""
Write-Host "To stop everything:"
Write-Host "  powershell -ExecutionPolicy Bypass -File .\run-demo.ps1 -Stop"
Write-Host ""
Write-Host "Logs:"
Write-Host "  $BackendLog"
Write-Host "  $TunnelLog"
Write-Host "  $FrontendLog"
