# Railway Deployment - Quick Start 🚀

## যদি আপনার অ্যাপ Railway এ চালাতে চান:

### **দ্রুত ৫ ধাপ:**

#### **1️⃣ GitHub এ Push করুন**
```bash
cd StatusCheckerStandalone
git init
git add .
git commit -m "Deploy to Railway"
git remote add origin https://github.com/YOUR_USERNAME/parahex-console.git
git push -u origin main
```

#### **2️⃣ Railway এ লগইন করুন**
- https://railway.app যান
- GitHub দিয়ে সাইন আপ করুন

#### **3️⃣ নতুন প্রজেক্ট তৈরি করুন**
- **"New Project"** → **"Deploy from GitHub repo"** ক্লিক করুন
- আপনার repository সিলেক্ট করুন

#### **4️⃣ Environment ভেরিয়েবল সেট করুন**
Railway ড্যাশবোর্ডে **Variables** tab এ যান এবং এটি যোগ করুন:

```
CONFIG_JSON={"bot_uid":"4372387930","bot_password":"DELTA_ZS80F_BY_KALLU_CODEX_3YW59","admin_password":"JIHAD121"}
```

#### **5️⃣ Deploy হবে স্বয়ংক্রিয়ভাবে! ✓**

---

## **Access করুন:**
- **Admin Panel:** `https://your-railway-domain.railway.app/admin`
  - **Password:** `JIHAD121`
- **Viewer:** `https://your-railway-domain.railway.app/`

---

## **বিস্তারিত গাইড দেখুন:**
👉 [RAILWAY_DEPLOYMENT.md](./RAILWAY_DEPLOYMENT.md) খুলুন

---

## **সতর্কতা ⚠️**
- `config.json` GitHub এ যাবে না (.gitignore এ আছে)
- সবসময় Railway Variables ব্যবহার করুন sensitive data এর জন্য
- `Procfile` স্বয়ংক্রিয়ভাবে Railway এর জন্য কনফিগার করা আছে

---

## **ডেভেলপমেন্টের সময় লোকালি টেস্ট করুন:**
```bash
pip install -r requirements.txt
python app.py
```
তারপর: http://127.0.0.1:5000 এ যান

---

**কোনো সমস্যা হলে Railway ড্যাশবোর্ডে লগ দেখুন! 📋**
