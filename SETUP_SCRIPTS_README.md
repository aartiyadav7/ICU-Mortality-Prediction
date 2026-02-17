# 🚀 Automated Setup Scripts - Quick Start

## What Happened?

Git v2.53.0 was successfully installed, but it requires a **terminal restart** to be accessible. Since we can't restart the current terminal session, I've created **automated scripts** that you can run to complete the setup.

---

## ⚡ Quick Start (Choose One Method)

### Method 1: PowerShell Script (Recommended)

**Complete setup in one command:**

1. **Open a NEW PowerShell window** (close this one first)
2. **Navigate to project**:
   ```powershell
   cd "c:\Users\ramya\OneDrive\Desktop\Team2_DataCleaning_FeatureEngineering"
   ```
3. **Run the complete setup script**:
   ```powershell
   .\complete-setup.ps1
   ```
4. **Follow the prompts** (it will guide you through everything)

**What it does:**
- ✅ Checks Git installation
- ✅ Configures Git (name, email)
- ✅ Initializes repository
- ✅ Creates initial commit
- ✅ Adds GitHub remote
- ✅ Pushes to GitHub

---

### Method 2: Batch Scripts (Step-by-Step)

**If you prefer step-by-step control:**

1. **Open a NEW Command Prompt or PowerShell**
2. **Navigate to project**:
   ```cmd
   cd "c:\Users\ramya\OneDrive\Desktop\Team2_DataCleaning_FeatureEngineering"
   ```

3. **Run Git setup**:
   ```cmd
   setup-git.bat
   ```
   - Initializes repository
   - Creates initial commit

4. **Create GitHub repository** (manual step):
   - Go to https://github.com/new
   - Name: `icu-mortality-prediction`
   - **Do NOT** initialize with README
   - Click "Create repository"

5. **Run GitHub push**:
   ```cmd
   push-to-github.bat
   ```
   - Adds remote
   - Pushes code to GitHub

---

### Method 3: Manual Commands

**If scripts don't work, use these commands:**

```bash
# In a NEW terminal window
cd "c:\Users\ramya\OneDrive\Desktop\Team2_DataCleaning_FeatureEngineering"

# Configure Git
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# Initialize and commit
git init
git add .
git commit -m "Initial commit: ICU mortality prediction ML system"

# Add GitHub remote (replace with your URL)
git remote add origin https://github.com/USERNAME/REPO_NAME.git
git branch -M main
git push -u origin main
```

---

## 📁 Scripts Created

All scripts are in your project directory:

| Script | Purpose | When to Use |
|--------|---------|-------------|
| **complete-setup.ps1** | Complete automated setup | Fastest method - does everything |
| **setup-git.bat** | Git initialization only | Step-by-step approach (part 1) |
| **push-to-github.bat** | GitHub push only | Step-by-step approach (part 2) |

---

## 🎯 Next Steps After GitHub Push

Once code is on GitHub:

### Deploy to Streamlit Cloud (5 minutes)

1. Go to: https://streamlit.io/cloud
2. Sign in with GitHub
3. Click "New app"
4. Select repository: `icu-mortality-prediction`
5. Main file: `app.py`
6. Click "Deploy"
7. Wait 2-5 minutes
8. Done! 🎉

---

## ⚠️ Important Notes

### Authentication
If Git asks for credentials:
- **Username**: Your GitHub username
- **Password**: Use a **Personal Access Token** (not your GitHub password)
  - Create token at: https://github.com/settings/tokens
  - Select scopes: `repo` (full control)

### Alternative: GitHub Desktop
If command line is difficult:
1. Download: https://desktop.github.com/
2. Install and sign in
3. Add existing repository
4. Publish to GitHub

---

## 🆘 Troubleshooting

**"Git is not recognized"**
- Restart your terminal (close and open new one)
- Or manually add to PATH:
  ```powershell
  $env:Path += ";C:\Program Files\Git\bin"
  ```

**"Permission denied" or "Authentication failed"**
- Use Personal Access Token instead of password
- Or use GitHub Desktop
- Or set up SSH keys

**"Repository already exists"**
- The scripts handle this automatically
- Or manually: `git remote set-url origin NEW_URL`

---

## ✅ Success Checklist

- [ ] Opened NEW terminal window
- [ ] Ran one of the setup scripts
- [ ] Created GitHub repository
- [ ] Code pushed to GitHub successfully
- [ ] Verified files on GitHub
- [ ] Deployed to Streamlit Cloud
- [ ] Tested live application

---

## 📞 Need Help?

- **Full guide**: See [DEPLOYMENT_GUIDE.md](file:///C:/Users/ramya/.gemini/antigravity/brain/23cfde86-1216-432a-949d-080f6440ad54/DEPLOYMENT_GUIDE.md)
- **Quick reference**: See [QUICK_REFERENCE.md](file:///C:/Users/ramya/.gemini/antigravity/brain/23cfde86-1216-432a-949d-080f6440ad54/QUICK_REFERENCE.md)
- **Detailed walkthrough**: See [walkthrough.md](file:///C:/Users/ramya/.gemini/antigravity/brain/23cfde86-1216-432a-949d-080f6440ad54/walkthrough.md)

---

**Estimated Time**: 10 minutes  
**Difficulty**: Easy (scripts do most of the work)  
**Recommended**: Use `complete-setup.ps1` for fastest results
