# setup.ps1 - NEXUS BI setup for Python 3.14 on Windows
# Run: .\setup.ps1

Write-Host ""
Write-Host "NEXUS BI - Setup Script" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# Check Python
$py = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "Python not found. Install from python.org" -ForegroundColor Red
    exit 1
}
Write-Host "Found: $py" -ForegroundColor Green

# Remove old broken venv if exists
$venvExists = Test-Path "venv"
if ($venvExists) {
    Write-Host "Removing old virtual environment..." -ForegroundColor Yellow
    Remove-Item -Recurse -Force "venv"
}

# Create fresh venv
Write-Host "Creating virtual environment..." -ForegroundColor Yellow
python -m venv venv

Write-Host "Activating virtual environment..." -ForegroundColor Yellow
.\venv\Scripts\Activate.ps1

# Upgrade pip first
Write-Host ""
Write-Host "Upgrading pip..." -ForegroundColor Yellow
python -m pip install --upgrade pip --quiet

# Install deps without version pins so pip resolves for Python 3.14
Write-Host ""
Write-Host "Installing dependencies (may take 2-3 minutes)..." -ForegroundColor Yellow
pip install streamlit fastapi uvicorn plotly pandas numpy python-dotenv httpx pydantic sqlalchemy --quiet
pip install langchain langchain-google-genai google-generativeai --quiet

Write-Host "Dependencies installed." -ForegroundColor Green

# Create .env if not exists
$envExists = Test-Path ".env"

if ($envExists) {
    Write-Host ""
    Write-Host ".env already exists, skipping." -ForegroundColor Green
}

if (-not $envExists) {
    Write-Host ""
    $key = Read-Host "Enter your Google Gemini API key (free at aistudio.google.com/app/apikey)"
    $envContent = "GOOGLE_API_KEY=$key"
    Set-Content -Path ".env" -Value $envContent -Encoding UTF8
    Write-Host ".env created." -ForegroundColor Green
}

# Launch on port 8502
Write-Host ""
Write-Host "Launching NEXUS BI at http://localhost:8502 ..." -ForegroundColor Cyan
Write-Host ""
streamlit run app.py --server.port 8502
