# 🔒 Secure Excel Server Setup Guide
## RCM Claims Processing System - HIPAA Compliant

---

## 📋 Overview / සාරාංශය

මේ system එක ඔයාගේ company network file server එකේ තියෙන Excel file එක secure විදියට update කරන්න හදලා තියෙනවා. HIPAA compliance සහ data security වලට priority දීලා.

### Features:
- ✅ Automatic backups before every update
- ✅ Audit logging (කවුද, කවදාද, මොනවද update කළේ)
- ✅ API key authentication
- ✅ PHI data hashing in logs (HIPAA requirement)
- ✅ Manual backup & restore options
- ✅ Old backup cleanup (retention policy)
- ✅ Network file share support

---

## 🖥️ System Requirements

### Server Computer එකට:
- Windows Server 2016+ හෝ Windows 10/11
- Python 3.8 හෝ ඊට වැඩි version එකක්
- Network file share access (\\fileserver\shared\...)
- Minimum 2GB RAM
- 10GB free disk space (backups වලට)

### Client Computers වලට:
- Modern web browser (Chrome, Edge, Firefox)
- Company network access
- HTML file එක open කරන්න පුළුවන් විදියට

---

## 📦 Installation Steps / ස්ථාපන පියවර

### Step 1: Python Install කරන්න

1. Python download කරන්න: https://www.python.org/downloads/
2. Install කරන විට **"Add Python to PATH"** checkbox එක tick කරන්න
3. Install වුණාද test කරන්න:
   ```cmd
   python --version
   ```

### Step 2: Project Files Setup කරන්න

1. Server computer එකේ folder එකක් හදන්න:
   ```
   C:\ClaimsServer\
   ```

2. මේ files තුනම ඒ folder එකට copy කරන්න:
   - `secure_excel_server.py`
   - `requirements.txt`
   - `secure_frontend_integration.js`

### Step 3: Python Packages Install කරන්න

1. Command Prompt එක **Administrator** විදියට open කරන්න
2. Project folder එකට යන්න:
   ```cmd
   cd C:\ClaimsServer
   ```

3. Dependencies install කරන්න:
   ```cmd
   pip install -r requirements.txt
   ```

### Step 4: Configuration / සැකසුම්

#### A) Server Configuration (secure_excel_server.py)

File එක open කරලා මේ lines edit කරන්න:

```python
CONFIG = {
    # ඔයාගේ network paths මෙතන දාන්න
    'EXCEL_PATH': r'\\fileserver\shared\claims\data.xlsx',  # ✏️ CHANGE THIS
    'BACKUP_DIR': r'\\fileserver\shared\claims\backups',    # ✏️ CHANGE THIS
    'LOG_DIR': r'\\fileserver\shared\claims\logs',          # ✏️ CHANGE THIS
    
    # Strong API key එකක් හදාගන්න (random letters/numbers)
    'API_KEY': 'abc123XYZ789-SECRET-KEY-HERE',  # ✏️ CHANGE THIS
    
    # Security settings
    'BACKUP_RETENTION_DAYS': 30,  # කීයක් දින backup තියාගන්නද
    'MAX_BACKUPS': 100,           # Maximum backup files
}
```

**⚠️ Important:**
- API_KEY එක strong එකක් දාන්න (අක්ෂර + numbers + symbols)
- File paths මෙතන ඔයාගේ company server paths දාන්න
- Backup folder එකට write permission තියෙනවද බලන්න

#### B) Frontend Configuration (secure_frontend_integration.js)

```javascript
const API_CONFIG = {
    BASE_URL: 'http://192.168.1.100:5000',  // ✏️ Server IP එක මෙතන
    API_KEY: 'abc123XYZ789-SECRET-KEY-HERE', // ✏️ Python file එකේ තියෙන key එකම
    CURRENT_USER: 'Claims Analyst'           // ✏️ User name
};
```

**Server IP එක හොයාගන්නේ කොහොමද:**
Server computer එකේ Command Prompt එකේ type කරන්න:
```cmd
ipconfig
```
"IPv4 Address" එක copy කරන්න (e.g., 192.168.1.100)

### Step 5: HTML File එක Update කරන්න

Original HTML file එකේ `</body>` tag එකට පෙර මේ line එක add කරන්න:

```html
<script src="secure_frontend_integration.js"></script>
</body>
```

---

## 🚀 Running the Server

### Development / Testing:

```cmd
cd C:\ClaimsServer
python secure_excel_server.py
```

Server එක run වුණාම මේ විදියට පෙන්වයි:
```
============================================================
🔒 Secure Excel Server for RCM Claims Processing
============================================================
Excel Path: \\fileserver\shared\claims\data.xlsx
Backup Dir: \\fileserver\shared\claims\backups
Log Dir: \\fileserver\shared\claims\logs
API Key Required: Yes
Audit Logging: Enabled
Auto Backup: Enabled
============================================================
 * Running on http://0.0.0.0:5000
```

### Production Setup (Windows Service)

Production එකට server එක Windows Service එකක් විදියට run කරන්න ඕන. මේකට NSSM (Non-Sucking Service Manager) use කරන්න පුළුවන්:

1. NSSM download කරන්න: https://nssm.cc/download
2. Extract කරලා nssm.exe run කරන්න (Administrator)
3. Install service:
   ```cmd
   nssm install ClaimsExcelServer
   ```
4. Settings:
   - Path: `C:\Python39\python.exe` (ඔයාගේ Python path)
   - Startup directory: `C:\ClaimsServer`
   - Arguments: `secure_excel_server.py`
5. Service start කරන්න:
   ```cmd
   nssm start ClaimsExcelServer
   ```

---

## 🔒 Security Best Practices

### 1. API Key Security
- Strong, random API key එකක් use කරන්න
- API key එක source code repositories වලට commit නොකරන්න
- කලින්කලට API key එක change කරන්න (quarterly)

### 2. Network Security
- Server එක company internal network එකේ විතරක් run කරන්න
- Firewall rules configure කරලා port 5000 external access block කරන්න
- VPN use කරන්න remote access වලට

### 3. File Permissions
- Excel file, backup folder, log folder වලට proper NTFS permissions set කරන්න
- Read/Write access තියෙන්න ඕන service account එකට විතරක්
- Audit logging enable කරන්න Windows level එකේ

### 4. HIPAA Compliance
- Audit logs monthly review කරන්න
- Backup retention policy follow කරන්න (CONFIG එකේ set කරලා තියෙනවා)
- PHI data plain text logs වලට යන්නේ නෑ (hashed වෙනවා)

---

## 📊 Monitoring & Maintenance

### Log Files Location:
```
\\fileserver\shared\claims\logs\
  ├── excel_server.log    (Application logs)
  └── audit.log           (HIPAA audit trail)
```

### Backup Files Location:
```
\\fileserver\shared\claims\backups\
  ├── data_backup_20250206_141530.xlsx
  ├── data_backup_20250206_153045.xlsx
  └── ...
```

### Daily Checks:
1. Server running වෙනවද බලන්න
2. Disk space available වෙනවද check කරන්න (backups වලට)
3. Log files හැමදාම review කරන්න

### Weekly Tasks:
1. Test backup restoration
2. Review audit logs
3. Check for errors in excel_server.log

### Monthly Tasks:
1. Verify backup cleanup working වෙනවද
2. Review access logs
3. Update API key (quarterly)

---

## 🐛 Troubleshooting

### Problem: Server එක start වෙන්නේ නෑ

**Solution:**
```cmd
# Check Python installed වෙලාද
python --version

# Check packages installed වෙලාද
pip list | findstr Flask

# Check file paths valid වෙනවද
# CONFIG එකේ paths real paths එක්ක match වෙනවද බලන්න
```

### Problem: "Unauthorized - Invalid API Key"

**Solution:**
- Frontend JS file එකේ API_KEY එක Python file එකේ API_KEY එකට match වෙනවද බලන්න
- Case-sensitive! එකම විදියට type කරලා තියෙනවද බලන්න

### Problem: "Excel file not found on server"

**Solution:**
```python
# Python file එකේ path එක check කරන්න
'EXCEL_PATH': r'\\fileserver\shared\claims\data.xlsx'

# File එක really තියෙනවද test කරන්න:
# Python එකෙන් run කරන්න:
import os
print(os.path.exists(r'\\fileserver\shared\claims\data.xlsx'))
# True එන්න ඕන
```

### Problem: Client computer එකෙන් connect වෙන්නේ නෑ

**Solution:**
1. Server IP එක correct ද බලන්න
2. Port 5000 firewall එකෙන් block වෙලාද බලන්න:
   ```cmd
   netstat -an | findstr :5000
   ```
3. Browser console එකේ errors තියෙනවද බලන්න (F12)

---

## 📞 Support & Contact

### Error Logs මෙතන තියෙනවා:
```
C:\ClaimsServer\logs\excel_server.log
C:\ClaimsServer\logs\audit.log
```

### Common Error Codes:
- 401: API Key invalid
- 404: File not found
- 500: Server error (check excel_server.log)

---

## ✅ Testing Checklist

Setup කරලා පස්සේ මේවා test කරන්න:

- [ ] Server start වෙනවද
- [ ] Health check endpoint work කරනවද (`http://SERVER:5000/health`)
- [ ] Frontend එකෙන් connect වෙනවද
- [ ] Claim එකක් update කරන්න පුළුවන්ද
- [ ] Backup automatically create වෙනවද
- [ ] Backup list එක load වෙනවද
- [ ] Manual backup create කරන්න පුළුවන්ද
- [ ] Restore from backup work කරනවද
- [ ] Audit logs write වෙනවද
- [ ] Old backups auto-delete වෙනවද (30 days පස්සේ)

---

## 📄 File Structure

```
\\fileserver\shared\claims\
│
├── data.xlsx                    (Main Excel file)
│
├── backups\
│   ├── data_backup_20250206_141530.xlsx
│   ├── data_backup_20250206_153045.xlsx
│   └── ...
│
└── logs\
    ├── excel_server.log         (Application logs)
    └── audit.log                (HIPAA audit trail)

C:\ClaimsServer\                 (Server computer)
├── secure_excel_server.py       (Backend server)
├── requirements.txt             (Python dependencies)
└── secure_frontend_integration.js

User Computers:                  (Any computer)
├── claims_app.html              (Original HTML file)
└── secure_frontend_integration.js (Copy කරලා දාන්න)
```

---

## 🎯 Next Steps

1. ✅ Python install කරන්න
2. ✅ Files setup කරන්න
3. ✅ Configuration edit කරන්න
4. ✅ Server run කරන්න
5. ✅ Test කරන්න
6. ✅ Production service setup කරන්න
7. ✅ Team එකට train කරන්න

---

## 📝 License & Compliance

මේ system එක HIPAA compliance requirements තියෙන RCM companies වලට design කරලා තියෙනවා:

- ✅ Audit logging (45 CFR § 164.312(b))
- ✅ Data backup (45 CFR § 164.308(a)(7))
- ✅ Access controls (45 CFR § 164.312(a))
- ✅ PHI protection (PHI logs වලට යන්නේ නෑ)

---

**Questions? Issues?**
Logs check කරලා error messages copy කරලා IT team එකට දාන්න.

Good luck! 🚀
