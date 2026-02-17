# Complete Setup Script (PowerShell)
# Run this in a NEW PowerShell window after Git installation

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "ICU Mortality Prediction - Complete Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Navigate to project directory
Set-Location "c:\Users\ramya\OneDrive\Desktop\Team2_DataCleaning_FeatureEngineering"

# Step 1: Check Git
Write-Host "[1/8] Checking Git installation..." -ForegroundColor Yellow
try {
    $gitVersion = git --version
    Write-Host "✓ $gitVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Git is not available in PATH" -ForegroundColor Red
    Write-Host "Please restart PowerShell or add Git to PATH" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

# Step 2: Configure Git
Write-Host "[2/8] Configuring Git..." -ForegroundColor Yellow
$gitName = git config --global user.name
if (-not $gitName) {
    $gitName = Read-Host "Enter your name for Git commits"
    git config --global user.name $gitName
}
$gitEmail = git config --global user.email
if (-not $gitEmail) {
    $gitEmail = Read-Host "Enter your email for Git commits"
    git config --global user.email $gitEmail
}
Write-Host "✓ Git configured as: $gitName <$gitEmail>" -ForegroundColor Green
Write-Host ""

# Step 3: Initialize repository
Write-Host "[3/8] Initializing Git repository..." -ForegroundColor Yellow
if (Test-Path ".git") {
    Write-Host "✓ Repository already initialized" -ForegroundColor Green
} else {
    git init
    Write-Host "✓ Repository initialized" -ForegroundColor Green
}
Write-Host ""

# Step 4: Stage files
Write-Host "[4/8] Staging files..." -ForegroundColor Yellow
git add .
Write-Host "✓ Files staged" -ForegroundColor Green
Write-Host ""

# Step 5: Create commit
Write-Host "[5/8] Creating initial commit..." -ForegroundColor Yellow
try {
    git commit -m "Initial commit: ICU mortality prediction ML system"
    Write-Host "✓ Initial commit created" -ForegroundColor Green
} catch {
    Write-Host "! Commit may already exist" -ForegroundColor Yellow
}
Write-Host ""

# Step 6: Get GitHub repository URL
Write-Host "[6/8] GitHub repository setup..." -ForegroundColor Yellow
Write-Host ""
Write-Host "Please create a GitHub repository:" -ForegroundColor Cyan
Write-Host "1. Go to: https://github.com/new"
Write-Host "2. Name: icu-mortality-prediction"
Write-Host "3. Do NOT initialize with README"
Write-Host "4. Click 'Create repository'"
Write-Host ""
$repoUrl = Read-Host "Enter your GitHub repository URL (e.g., https://github.com/username/repo.git)"

if (-not $repoUrl) {
    Write-Host "✗ Repository URL is required" -ForegroundColor Red
    Read-Host "Press Enter to exit"
    exit 1
}
Write-Host ""

# Step 7: Add remote
Write-Host "[7/8] Adding GitHub remote..." -ForegroundColor Yellow
try {
    $existingRemote = git remote get-url origin 2>$null
    if ($existingRemote) {
        Write-Host "! Remote 'origin' already exists: $existingRemote" -ForegroundColor Yellow
        $replace = Read-Host "Replace with new URL? (y/n)"
        if ($replace -eq 'y') {
            git remote remove origin
            git remote add origin $repoUrl
            Write-Host "✓ Remote updated" -ForegroundColor Green
        }
    } else {
        git remote add origin $repoUrl
        Write-Host "✓ Remote added" -ForegroundColor Green
    }
} catch {
    git remote add origin $repoUrl
    Write-Host "✓ Remote added" -ForegroundColor Green
}
git branch -M main
Write-Host ""

# Step 8: Push to GitHub
Write-Host "[8/8] Pushing to GitHub..." -ForegroundColor Yellow
Write-Host "This may prompt for authentication..." -ForegroundColor Cyan
Write-Host ""
try {
    git push -u origin main
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "SUCCESS! Code pushed to GitHub" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Your repository: $repoUrl" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "NEXT: Deploy to Streamlit Cloud" -ForegroundColor Yellow
    Write-Host "1. Go to: https://streamlit.io/cloud"
    Write-Host "2. Sign in with GitHub"
    Write-Host "3. Click 'New app'"
    Write-Host "4. Select your repository"
    Write-Host "5. Main file: app.py"
    Write-Host "6. Click 'Deploy'"
    Write-Host ""
} catch {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Red
    Write-Host "PUSH FAILED" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Red
    Write-Host ""
    Write-Host "Common issues:" -ForegroundColor Yellow
    Write-Host "1. Authentication failed - Use Personal Access Token"
    Write-Host "2. Repository doesn't exist - Create it on GitHub first"
    Write-Host "3. Network issues - Check internet connection"
    Write-Host ""
    Write-Host "For authentication help:" -ForegroundColor Cyan
    Write-Host "- Use GitHub CLI: gh auth login"
    Write-Host "- Or use GitHub Desktop"
    Write-Host "- Or configure SSH keys"
    Write-Host ""
}

Read-Host "Press Enter to exit"
