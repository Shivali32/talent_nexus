# Instructions to Push Code to GitHub Enterprise

## Repository URL
**https://github.iu.edu/shimate/talent_nexus**

## Step-by-Step Instructions

### Step 1: Initialize Git Repository
```bash
git init
```

### Step 2: Add Remote Repository
```bash
git remote add origin https://github.iu.edu/shimate/talent_nexus.git
```

### Step 3: Verify Remote (Optional)
```bash
git remote -v
```
Should show:
```
origin  https://github.iu.edu/shimate/talent_nexus.git (fetch)
origin  https://github.iu.edu/shimate/talent_nexus.git (push)
```

### Step 4: Stage All Files
```bash
git add .
```

### Step 5: Create Initial Commit
```bash
git commit -m "Initial commit: Talent Nexus Flask app with Render deployment config"
```

### Step 6: Set Default Branch (if needed)
```bash
git branch -M main
```

### Step 7: Push to GitHub Enterprise
```bash
git push -u origin main
```

**Note:** You'll be prompted for your GitHub Enterprise credentials (username and password/token)

---

## Complete Command Sequence (Copy-Paste Ready)

```bash
# Initialize repository
git init

# Add remote
git remote add origin https://github.iu.edu/shimate/talent_nexus.git

# Stage all files
git add .

# Commit
git commit -m "Initial commit: Talent Nexus Flask app with Render deployment config"

# Set branch name
git branch -M main

# Push to GitHub
git push -u origin main
```

---

## Authentication Notes

### If Using Password:
- Use your GitHub Enterprise username and password

### If Using Personal Access Token (Recommended):
1. Go to GitHub Enterprise → Settings → Developer settings → Personal access tokens
2. Generate a new token with `repo` permissions
3. Use the token as your password when prompted

### If Two-Factor Authentication is Enabled:
- You MUST use a Personal Access Token, not your password

---

## Troubleshooting

### Issue: "remote origin already exists"
**Solution:**
```bash
git remote remove origin
git remote add origin https://github.iu.edu/shimate/talent_nexus.git
```

### Issue: "Authentication failed"
**Solution:**
- Use Personal Access Token instead of password
- Ensure token has `repo` permissions

### Issue: "Permission denied"
**Solution:**
- Verify you have write access to the repository
- Check repository URL is correct
- Ensure you're using the correct GitHub Enterprise credentials

### Issue: "Branch 'main' does not exist"
**Solution:**
```bash
git checkout -b main
git push -u origin main
```

---

## After Pushing

Once pushed successfully, you can:
1. **View on GitHub**: Visit https://github.iu.edu/shimate/talent_nexus
2. **Deploy on Render**: Follow instructions in `RENDER_DEPLOYMENT.md`
3. **Future Updates**: Use these commands:
   ```bash
   git add .
   git commit -m "Your commit message"
   git push origin main
   ```

