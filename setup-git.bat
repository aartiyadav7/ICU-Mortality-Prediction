@echo off
REM Git Setup and GitHub Push Script
REM Run this script in a NEW terminal window after Git installation

echo ========================================
echo ICU Mortality Prediction - Git Setup
echo ========================================
echo.

REM Navigate to project directory
cd /d "c:\Users\ramya\OneDrive\Desktop\Team2_DataCleaning_FeatureEngineering"

REM Check if Git is available
echo [1/7] Checking Git installation...
git --version
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Git is not found in PATH
    echo Please restart your terminal or add Git to PATH manually
    pause
    exit /b 1
)
echo Git is available!
echo.

REM Check if Git is already configured
echo [2/7] Checking Git configuration...
git config --global user.name >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo Git user.name is not set
    set /p GIT_NAME="Enter your name for Git commits: "
    git config --global user.name "%GIT_NAME%"
)

git config --global user.email >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo Git user.email is not set
    set /p GIT_EMAIL="Enter your email for Git commits: "
    git config --global user.email "%GIT_EMAIL%"
)

echo Git configuration:
git config --global user.name
git config --global user.email
echo.

REM Check if repository is already initialized
echo [3/7] Checking repository status...
if exist ".git" (
    echo Repository already initialized
) else (
    echo Initializing Git repository...
    git init
    if %ERRORLEVEL% NEQ 0 (
        echo ERROR: Failed to initialize repository
        pause
        exit /b 1
    )
    echo Repository initialized!
)
echo.

REM Check repository status
echo [4/7] Checking files to commit...
git status
echo.

REM Stage all files
echo [5/7] Staging files...
git add .
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Failed to stage files
    pause
    exit /b 1
)
echo Files staged!
echo.

REM Create initial commit
echo [6/7] Creating initial commit...
git commit -m "Initial commit: ICU mortality prediction ML system"
if %ERRORLEVEL% NEQ 0 (
    echo Note: Commit may have failed if already committed
)
echo.

REM Display next steps
echo [7/7] Repository ready for GitHub push!
echo.
echo ========================================
echo NEXT STEPS:
echo ========================================
echo.
echo 1. Create a GitHub repository:
echo    - Go to: https://github.com/new
echo    - Name: icu-mortality-prediction
echo    - Do NOT initialize with README
echo    - Click "Create repository"
echo.
echo 2. Copy the repository URL from GitHub
echo.
echo 3. Run the push script:
echo    - Run: push-to-github.bat
echo    - Or manually run:
echo      git remote add origin https://github.com/USERNAME/REPO_NAME.git
echo      git branch -M main
echo      git push -u origin main
echo.
echo ========================================
echo.

pause
