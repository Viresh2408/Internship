# ==========================================
# HCP-CRM - How to Start the Application
# ==========================================

## 🚀 EASIEST METHOD (One Command)

1. Open PowerShell or Command Prompt
2. Navigate to project folder:
   ```
   cd C:\Project\Internship\hcp-crm
   ```
3. Double-click `start.bat` in File Explorer
   
   **OR** run from terminal:
   ```cmd
   start.bat
   ```

This will open TWO new windows:
- ✅ Window 1: Backend server (port 8000)
- ✅ Window 2: Frontend server (port 5173)

---

## 📝 MANUAL METHOD (If Script Doesn't Work)

### Step 1: Open Terminal #1 (Backend)
```powershell
cd C:\Project\Internship\hcp-crm\backend
python -m uvicorn main:app --reload
```

**Leave this terminal running!** You should see:
```
🚀 HCP-CRM API started successfully!
```

### Step 2: Open a NEW Terminal #2 (Frontend)
```powershell
cd C:\Project\Internship\hcp-crm\frontend
npm run dev
```

**Leave this terminal running too!** You should see:
```
VITE v5.4.21  ready in 802 ms
➜  Local:   http://localhost:5173/
```

---

## 🌐 Access the Application

Once both servers are running, open your browser:

**👉 http://localhost:5173**

You'll see:
- Left panel: Form to log HCP interactions
- Right panel: AI Assistant chat

---

## 🛑 How to Stop

- **Close the terminal windows** OR
- **Press `Ctrl+C`** in each terminal

---

## ⚠️ Common Mistakes

### ❌ DON'T DO THIS:
```powershell
# This tries to run both in ONE terminal - it won't work!
cd backend
python -m uvicorn main:app --reload
cd frontend  # ← This never runs because backend is still running
npm run dev
```

### ✅ DO THIS INSTEAD:
Use `start.bat` or open TWO separate terminal windows!

---

## 📊 You Have Mock Data!

The database already has 8 sample HCP interactions:
- Dr. Sarah Chen
- Dr. Michael Rodriguez  
- Dr. Emily Watson
- And 5 more...

Try the AI Assistant chat with:
> "Met Dr. Johnson today about new cardiac trial, very positive, shared brochure"

The form will auto-fill! ✨
