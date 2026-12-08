# 🚀 Railway Deployment Guide

## Prerequisites
- GitHub account
- Railway account (https://railway.app)
- Your code pushed to GitHub

---

## **Step 1: Push to GitHub**

```bash
cd c:\Users\jihad\Desktop\NoPcLogo\StatusCheckerStandalone

git init
git add .
git commit -m "Initial commit - PARAHEX Status Console"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/NoPcLogo.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username and create a new repo named `NoPcLogo` on GitHub first.

---

## **Step 2: Create Railway Project**

1. Go to https://railway.app
2. Sign in with GitHub
3. Click **"New Project"** → **"Deploy from GitHub repo"**
4. Select your **NoPcLogo** repository
5. Select the **StatusCheckerStandalone** directory as root (if prompted)

---

## **Step 3: Add Environment Variables**

Railway will auto-detect the Procfile and deploy. But add these variables:

1. Click on your service
2. Go to **Variables** tab
3. Add:

```
PORT=5000  # Railway sets this automatically, but ensure it's set
FLASK_ENV=production
```

---

## **Step 4: Configure config.json**

Your `config.json` is local only. You need to either:

**Option A: Store in Railway Variables (Recommended)**
- Add a `CONFIG_JSON` variable with the full JSON content
- Modify `app.py` to read from environment variable

**Option B: Commit config.json to GitHub**
```bash
git add config.json
git commit -m "Add config"
git push
```
⚠️ **WARNING**: Don't expose sensitive passwords on GitHub! Use environment variables instead.

---

## **Step 5: Deploy**

1. Railway will auto-deploy on every push to main
2. Check deployment logs in Railway dashboard
3. Click **"View Logs"** to debug any issues

---

## **Option: Store config.json as Railway Variable**

Modify `app.py` to support environment variable:

```python
import json
import os

def load_config() -> tuple[str, str]:
    # Try environment variable first
    config_json_str = os.environ.get("CONFIG_JSON")
    
    if config_json_str:
        try:
            cfg = json.loads(config_json_str)
        except json.JSONDecodeError:
            raise ValueError("Invalid CONFIG_JSON environment variable")
    else:
        # Fallback to local config.json
        config_path = os.path.join(os.path.dirname(__file__), "config.json")
        with open(config_path, "r") as f:
            cfg = json.load(f)
    
    uid = str(cfg.get("bot_uid", "")).strip()
    pwd = str(cfg.get("bot_password", "")).strip()
    if not uid or not pwd:
        raise ValueError("bot_uid or bot_password missing in config")
    return uid, pwd
```

Then in Railway Variables, add:
```
CONFIG_JSON={"bot_uid":"4372387930","bot_password":"DELTA_ZS80F_BY_KALLU_CODEX_3YW59","admin_password":"JIHAD121"}
```

---

## **Access Your App**

After deployment:
- **Public URL**: Click the domain link in Railway
- **Admin Panel**: `https://your-railway-domain.railway.app/admin`
- **Viewer**: `https://your-railway-domain.railway.app/`

---

## **Common Issues**

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError` | Check `requirements.txt` has all imports |
| `config.json not found` | Use `CONFIG_JSON` environment variable (Option A) |
| `Port binding error` | Railway auto-assigns PORT, ensure Procfile uses `$PORT` |
| `Socket connection failed` | Free tier may have network restrictions |

---

## **Testing Before Railway**

Test production locally:
```bash
pip install gunicorn
gunicorn --worker-class=gthread --workers=2 --threads=4 --bind 0.0.0.0:5000 app:app
```

Then open: http://127.0.0.1:5000

---

## **Need Help?**

- Railway Docs: https://docs.railway.app
- Flask + Railway: https://docs.railway.app/guides/flask
- Check logs in Railway dashboard for error messages
