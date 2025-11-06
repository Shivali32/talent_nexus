# Render.com Deployment Guide for Talent Nexus Flask App

## ✅ Why Render.com?

Render.com is an excellent choice for Flask applications because:
- **Free tier available** for web services (no credit card required!)
- **Native Python/Flask support** - no serverless limitations
- **Automatic HTTPS** with custom domains
- **Zero-downtime deployments**
- **Persistent environments** - perfect for Flask apps
- **Easy MongoDB Atlas integration**

## 📋 Prerequisites

1. **GitHub/GitLab/Bitbucket Account** - Your code needs to be in a Git repository
2. **Render.com Account** - Sign up at [render.com](https://render.com)
3. **MongoDB Atlas Account** - Already configured ✅

## 🚀 Deployment Steps (Free Tier - No Credit Card Required)

### Step 1: Prepare Your Repository

1. **Commit all files** to your Git repository:
   ```bash
   git add .
   git commit -m "Prepare for Render deployment"
   git push origin main
   ```

2. **Verify these files exist** in your repository:
   - ✅ `requirements.txt`
   - ✅ `Procfile`
   - ✅ `run.py`
   - ✅ `config.py`

### Step 2: Create Web Service on Render (Manual Setup - Free Tier)

**Important:** Skip the Blueprint option (it requires a credit card). Use Manual Setup instead!

1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click **"New +"** → **"Web Service"** (NOT Blueprint)
3. Connect your Git repository (GitHub/GitLab/Bitbucket)
4. Configure the service:
   - **Name**: `talent-nexus` (or your preferred name)
   - **Environment**: `Python 3`
   - **Region**: Choose closest to you (e.g., `Oregon (US West)`)
   - **Branch**: `main` (or your default branch)
   - **Root Directory**: Leave empty (or `.` if needed)
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn run:app --bind 0.0.0.0:$PORT`
   - **Instance Type**: **Free** ⭐ (This is the free tier - no credit card required!)
5. Click **"Create Web Service"**

### Step 3: Configure Environment Variables

**Important:** You can add environment variables AFTER creating the service (or before if you want to set them up first).

In Render Dashboard → Your Service → **Environment** tab, click **"Add Environment Variable"** and add:

```
APPSEED_CONFIG_MODE=Production
SECRET_KEY=<generate-a-strong-secret-key-here>
```

**To generate a SECRET_KEY:**
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

**Important:** Keep your SECRET_KEY secure and never commit it to Git!

After adding environment variables, click **"Manual Deploy"** → **"Deploy latest commit"** to restart with new variables.

### Step 4: MongoDB Atlas Configuration

Your MongoDB connection is already configured in `app/admin/mongodb.py`. Ensure:

1. **MongoDB Atlas IP Whitelist**: 
   - Go to MongoDB Atlas → Network Access
   - Add `0.0.0.0/0` to allow all IPs (Render's IPs change)
   - Or add Render's specific IP ranges (check Render docs)

2. **Connection String**: Already configured ✅
   - If you want to use environment variables for better security, update `app/admin/mongodb.py`:
     ```python
     MONGO_URI = os.environ.get('MONGO_URI', 'mongodb+srv://root:root@talent-nexus.g8stfhr.mongodb.net/?appName=talent-nexus')
     ```
   - Then add `MONGO_URI` to Render environment variables

### Step 5: Deploy & Verify

1. After clicking **"Create Web Service"**, Render will automatically:
   - Clone your repository
   - Install dependencies from `requirements.txt`
   - Build your application
   - Start the web service
2. **Wait for deployment** (usually 2-5 minutes)
3. Your app will be available at: `https://talent-nexus.onrender.com` (or your custom name)
4. **Note**: On free tier, the service may spin down after 15 minutes of inactivity. It will auto-start when you visit the URL (may take ~30 seconds)

### Step 6: Verify Deployment

Test these URLs:
- ✅ Main page: `https://your-app.onrender.com/index`
- ✅ Admin login: `https://your-app.onrender.com/admin/login`
- ✅ Jobs list: `https://your-app.onrender.com/admin/jobs` (after login)

## 🔧 Configuration Files

### Updated `Procfile`
- Updated to use `$PORT` environment variable (Render sets this automatically)
- Works with Render's dynamic port assignment

### Updated `gunicorn-cfg.py`
- Reads PORT from environment variable
- Optimized for production (2 workers, proper timeouts)

### Updated `config.py`
- SECRET_KEY now reads from environment variable (more secure)

## 📝 Optional: Custom Domain

1. In Render Dashboard → Your Service → **Settings**
2. Scroll to **"Custom Domains"**
3. Add your domain and follow DNS instructions
4. Render will automatically provision SSL certificate

## 🔍 Troubleshooting

### Issue: Build fails with "Module not found"
- **Solution**: Check `requirements.txt` includes all dependencies
- Verify all imports are correct

### Issue: App crashes on startup
- **Solution**: Check Render logs (Dashboard → Logs)
- Verify environment variables are set correctly
- Check MongoDB connection string is correct

### Issue: MongoDB connection timeout
- **Solution**: 
  - Ensure MongoDB Atlas IP whitelist includes `0.0.0.0/0`
  - Check MongoDB connection string in logs
  - Verify network access in MongoDB Atlas

### Issue: Static files not loading
- **Solution**: 
  - Verify Flask static folder path is correct
  - Check `app/__init__.py` - static_folder should be `'base/static'`
  - Clear browser cache

### Issue: Port binding errors
- **Solution**: 
  - Verify `Procfile` uses `$PORT`
  - Check `gunicorn-cfg.py` reads PORT from environment
  - Render automatically sets PORT, don't hardcode it

## 📊 Monitoring

- **Logs**: View real-time logs in Render Dashboard → Logs
- **Metrics**: Monitor CPU, Memory, and Request metrics
- **Alerts**: Set up alerts for service downtime

## 💰 Pricing

- **Free Tier**: 
  - 750 hours/month (enough for 24/7 operation)
  - Spins down after 15 minutes of inactivity
  - Spins up automatically on first request (may take ~30 seconds)
  - **No credit card required** ✅

- **Starter Plan ($7/month)**:
  - Always-on service
  - No spin-down delays
  - Better performance

## ✅ Production Checklist

- [ ] Set `APPSEED_CONFIG_MODE=Production` in environment variables
- [ ] Set a strong `SECRET_KEY` in environment variables
- [ ] MongoDB Atlas IP whitelist configured (`0.0.0.0/0` or Render IPs)
- [ ] Test all routes after deployment
- [ ] Verify MongoDB connections work
- [ ] Test admin authentication
- [ ] Check static assets load correctly
- [ ] Monitor logs for errors
- [ ] Set up custom domain (optional)
- [ ] Configure auto-deploy from Git (enabled by default)

## 🎉 You're Done!

Your Flask app should now be live on Render.com! 

**Next Steps:**
1. Test all functionality
2. Monitor logs for any issues
3. Consider upgrading to Starter plan for production use (optional)
4. Set up custom domain if needed

## 📚 Additional Resources

- [Render Python Documentation](https://render.com/docs/python)
- [Render Environment Variables](https://render.com/docs/environment-variables)
- [Render Custom Domains](https://render.com/docs/custom-domains)
