# HCP-CRM Quick Start Guide

## ⚠️ IMPORTANT: Navigate to the Project Directory First!

```powershell
cd c:\Project\Internship\hcp-crm
```

---

## 🚀 Start Both Servers (Choose ONE Method)

### **Method 1: Two Terminals (Recommended)**

**Terminal 1 - Backend:**
```powershell
cd c:\Project\Internship\hcp-crm\backend
python -m uvicorn main:app --reload
```

**Terminal 2 - Frontend (open a NEW terminal):**
```powershell
cd c:\Project\Internship\hcp-crm\frontend
npm run dev
```

---

### **Method 2: PowerShell Script**

```powershell
cd c:\Project\Internship\hcp-crm
.\start.ps1
```

**If you get execution policy error:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\start.ps1
```

---

### **Method 3: Command Prompt (.bat file)**

```cmd
cd c:\Project\Internship\hcp-crm
start.bat
```

---

## ✅ Verify Everything Works

Once both servers start, you should see:

**Backend:**
```
🚀 HCP-CRM API started successfully!
INFO: Uvicorn running on http://127.0.0.1:8000
```

**Frontend:**
```
VITE v5.4.21  ready in 802 ms
➜  Local:   http://localhost:5173/
```

**Then open:** http://localhost:5173

---

## 🐛 Troubleshooting

### "Cannot find path"
- **Problem:** You're in the wrong directory
- **Solution:** Run `cd c:\Project\Internship\hcp-crm` first

### "Could not import module 'main'"
- **Problem:** Running uvicorn from wrong directory
- **Solution:** Must be in `hcp-crm\backend` folder

### ".ps1 is not recognized"
- **Problem:** PowerShell execution policy
- **Solution:** Run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`
