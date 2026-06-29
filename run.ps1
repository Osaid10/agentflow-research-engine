# ============================================================
#  AgentFlow — Local Development Runner
#  Usage: .\run.ps1
# ============================================================

$ErrorActionPreference = "Stop"

$ScriptDir  = Split-Path -Parent $MyInvocation.MyCommand.Path
$VenvPath   = Join-Path $ScriptDir "venv"
$VenvPython = Join-Path $VenvPath "Scripts\python.exe"
$VenvPip    = Join-Path $VenvPath "Scripts\pip.exe"
$ReqFile    = Join-Path $ScriptDir "requirements.txt"
$MainApp    = Join-Path $ScriptDir "app\main.py"

Write-Host ""
Write-Host "  ⚡ AgentFlow — Multi-Agent Research Engine" -ForegroundColor Cyan
Write-Host "  ─────────────────────────────────────────" -ForegroundColor DarkGray
Write-Host ""

# ── Step 1: Virtual environment ───────────────────────────────────────────────
if (-not (Test-Path $VenvPath)) {
    Write-Host "  [1/3] Creating virtual environment..." -ForegroundColor Yellow
    python -m venv $VenvPath
    Write-Host "        Virtual environment created at: $VenvPath" -ForegroundColor DarkGray
} else {
    Write-Host "  [1/3] Virtual environment found." -ForegroundColor Green
}

# ── Step 2: Install / update dependencies ────────────────────────────────────
Write-Host "  [2/3] Installing dependencies from requirements.txt..." -ForegroundColor Yellow
& $VenvPip install --quiet --upgrade pip
& $VenvPip install --quiet -r $ReqFile
Write-Host "        Dependencies ready." -ForegroundColor Green

# ── Step 3: Launch Streamlit ──────────────────────────────────────────────────
Write-Host "  [3/3] Starting AgentFlow on http://localhost:8502 ..." -ForegroundColor Yellow
Write-Host ""
Write-Host "  Make sure Ollama is running:" -ForegroundColor DarkGray
Write-Host "    ollama serve" -ForegroundColor White
Write-Host "    ollama pull mistral" -ForegroundColor White
Write-Host ""
Write-Host "  Press Ctrl+C to stop." -ForegroundColor DarkGray
Write-Host ""

& $VenvPython -m streamlit run $MainApp `
    --server.port 8502 `
    --server.address localhost `
    --browser.gatherUsageStats false
