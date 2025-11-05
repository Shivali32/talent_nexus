# Render.com Deployment Guide for Talent Nexus Flask App

## ✅ Why Render.com?

Render.com is an excellent choice for Flask applications because:
- **Free tier available** for web services
- **Native Python/Flask support** - no serverless limitations
- **Automatic HTTPS** with custom domains
- **Zero-downtime deployments**
- **Persistent environments** - perfect for Flask apps
- **Easy MongoDB Atlas integration**

## 📋 Prerequisites

1. **GitHub/GitLab/Bitbucket Account** - Your code needs to be in a Git repository
2. **Render.com Account** - Sign up at [render.com](https://render.com)
3. **MongoDB Atlas Account** - Already configured ✅

## 🚀 Deployment Steps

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
   - ✅ `render.yaml` (optional, but recommended)
   - ✅ `run.py`
   - ✅ `config.py`

### Step 2: Create Web Service on Render

**Option A: Using render.yaml (Recommended - Automatic Setup)**

1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click **"New +"** → **"Blueprint"**
3. Connect your Git repository
4. Render will automatically detect `render.yaml` and configure everything
5. Review and click **"Apply"**

**Option B: Manual Setup**

1. Go to [Render Dashboard](https://dashboard.render.com)
2. Click **"New +"** → **"Web Service"**
3. Connect your Git repository (GitHub/GitLab/Bitbucket)
4. Configure:
   - **Name**: `talent-nexus` (or your preferred name)
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn run:app --bind 0.0.0.0:$PORT`
   - **Instance Type**: Free (or Paid for better performance)

### Step 3: Configure Environment Variables

In Render Dashboard → Your Service → **Environment** tab, add:

```
APPSEED_CONFIG_MODE=Production
SECRET_KEY=<generate-a-strong-secret-key-here>
```

**To generate a SECRET_KEY:**
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

**Important:** Keep your SECRET_KEY secure and never commit it to Git!

### Step 4: MongoDB Atlas Configuration

Your MongoDB connection is already configured in `app/admin/mongodb.py`. Ensure:

1. **MongoDB Atlas IP Whitelist**: 
   - Go to MongoDB Atlas → Network Access
   - Add `0.0.0.0/0` to allow all IPs (Render's IPs change)
   - Or add Render's specific IP ranges (check Render docs)

2. **Connection String**: Already configured ✅
   - If you want to use environment variables, update `app/admin/mongodb.py`:
     ```python
     MONGO_URI = os.environ.get('MONGO_URI', 'mongodb+srv://root:root@talent-nexus.g8stfhr.mongodb.net/?appName=talent-nexus')
     ```
   - Then add `MONGO_URI` to Render environment variables

### Step 5: Deploy

1. Click **"Create Web Service"** (or **"Apply"** if using Blueprint)
2. Render will:
   - Clone your repository
   - Install dependencies from `requirements.txt`
   - Build your application
   - Start the web service
3. **Wait for deployment** (usually 2-5 minutes)
4. Your app will be available at: `https://talent-nexus.onrender.com` (or your custom name)

### Step 6: Verify Deployment

Test these URLs:
- ✅ Main page: `https://your-app.onrender.com/index`
- ✅ Admin login: `https://your-app.onrender.com/admin/login`
- ✅ Jobs list: `https://your-app.onrender.com/admin/jobs` (after login)

## 🔧 Configuration Files Created

### `render.yaml`
- Defines your web service configuration
- Automatically sets up environment variables
- Uses Render's auto-generated PORT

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

### Issue: Database migration errors
- **Solution**: 
  - SQLite database won't persist on Render (you're using MongoDB, so this is fine)
  - If using PostgreSQL, ensure database is provisioned first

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
3. Consider upgrading to Starter plan for production use
4. Set up custom domain if needed

## 📚 Additional Resources

- [Render Python Documentation](https://render.com/docs/python)
- [Render Environment Variables](https://render.com/docs/environment-variables)
- [Render Custom Domains](https://render.com/docs/custom-domains)

