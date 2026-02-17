@echo off
REM GitHub Push Script
REM Run this AFTER creating your GitHub repository

echo ========================================
echo Push to GitHub
echo ========================================
echo.

REM Navigate to project directory
cd /d "c:\Users\ramya\OneDrive\Desktop\Team2_DataCleaning_FeatureEngineering"

REM Check if Git is available
git --version >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: Git is not found in PATH
    echo Please restart your terminal or run setup-git.bat first
    pause
    exit /b 1
)

REM Get GitHub repository URL from user
echo Please enter your GitHub repository URL
echo Example: https://github.com/username/icu-mortality-prediction.git
echo.
set /p REPO_URL="GitHub Repository URL: "

if "%REPO_URL%"=="" (
    echo ERROR: Repository URL cannot be empty
    pause
    exit /b 1
)

echo.
echo Using repository: %REPO_URL%
echo.

REM Check if remote already exists
git remote get-url origin >nul 2>&1
if %ERRORLEVEL% EQU 0 (
    echo Remote 'origin' already exists
    echo Current remote:
    git remote -v
    echo.
    set /p REPLACE="Replace existing remote? (y/n): "
    if /i "%REPLACE%"=="y" (
        git remote remove origin
        git remote add origin %REPO_URL%
        echo Remote updated!
    )
) else (
    echo Adding remote 'origin'...
    git remote add origin %REPO_URL%
    if %ERRORLEVEL% NEQ 0 (
        echo ERROR: Failed to add remote
        pause
        exit /b 1
    )
    echo Remote added!
)
echo.

REM Rename branch to main
echo Renaming branch to 'main'...
git branch -M main
echo.

REM Push to GitHub
echo Pushing to GitHub...
echo This may prompt for authentication
echo.
git push -u origin main

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ========================================
    echo SUCCESS! Code pushed to GitHub
    echo ========================================
    echo.
    echo Your repository is now available at:
    echo %REPO_URL%
    echo.
    echo NEXT STEPS:
    echo 1. Verify files on GitHub
    echo 2. Deploy to Streamlit Cloud:
    echo    - Go to: https://streamlit.io/cloud
    echo    - Sign in with GitHub
    echo    - Deploy from your repository
    echo.
) else (
    echo.
    echo ========================================
    echo PUSH FAILED
    echo ========================================
    echo.
    echo Common issues:
    echo 1. Authentication failed - Use Personal Access Token
    echo 2. Repository doesn't exist - Create it on GitHub first
    echo 3. Network issues - Check internet connection
    echo.
    echo For authentication, you may need to:
    echo - Use GitHub CLI: gh auth login
    echo - Or use GitHub Desktop
    echo - Or configure SSH keys
    echo.
)

pause
