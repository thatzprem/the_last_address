# The Last Address — start the local agent server
# Run from the project directory: .\start.ps1

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Created .env — paste your ANTHROPIC_API_KEY into it, then re-run." -ForegroundColor Yellow
    exit
}

Write-Host "Installing dependencies..." -ForegroundColor Cyan
pip install -r requirements.txt -q

Write-Host ""
Write-Host "Starting The Last Address agent server at http://localhost:8000" -ForegroundColor Green
Write-Host "Open index.html in your browser once the server is running." -ForegroundColor Green
Write-Host ""

python -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload
