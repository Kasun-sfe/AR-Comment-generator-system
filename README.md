# 🏥 Secure RCM Claims Excel Server
## HIPAA-Compliant Backend for Claims Processing Application

---

## 📦 Package Contents

මේ package එකේ තියෙන files:

```
📁 SecureClaimsExcelServer/
│
├── 📄 README.md                          (මේ file එක)
├── 📄 SETUP_GUIDE.md                     (සම්පූර්ණ setup instructions)
├── 📄 QUICK_REFERENCE.md                 (Daily operations guide)
│
├── 🐍 secure_excel_server.py             (Backend server - Python)
├── 📋 requirements.txt                   (Python dependencies)
├── ⚙️ START_SERVER.bat                   (Windows startup script)
│
└── 📜 secure_frontend_integration.js     (Frontend API integration)
```

---

## 🎯 Purpose / අරමුණ

මේ system එක ඔයාගේ existing Claims Processing HTML application එකට backend support එකක් add කරන්න හදලා තියෙනවා. මෙයින්:

- ✅ Company network file server එකේ තියෙන Excel file direct update කරන්න පුළුවන්
- ✅ HIPAA compliance requirements වලට අනුකූල විදියට audit logging
- ✅ Automatic backups every update එකට පෙර
- ✅ Secure API key authentication
- ✅ PHI data protection (logs වලට sensitive data යන්නේ නෑ)
- ✅ Backup management (manual/automatic)
- ✅ Old backup cleanup (retention policy)

---

## 🚀 Quick Start (5 Minutes)

### 1. Install Python
- Download: https://python.org/downloads/
- ✅ "Add Python to PATH" enable කරන්න

### 2. Extract Files
```
C:\ClaimsServer\  (මෙතන files extract කරන්න)
```

### 3. Configure
Edit කරන්න ඕන files 2ක්:

**A) `secure_excel_server.py`** - Line 31-35:
```python
'EXCEL_PATH': r'\\YOUR-SERVER\shared\claims\data.xlsx',
'BACKUP_DIR': r'\\YOUR-SERVER\shared\claims\backups',
'LOG_DIR': r'\\YOUR-SERVER\shared\claims\logs',
'API_KEY': 'YOUR-RANDOM-SECRET-KEY-HERE',
```

**B) `secure_frontend_integration.js`** - Line 7-10:
```javascript
BASE_URL: 'http://YOUR-SERVER-IP:5000',
API_KEY: 'SAME-KEY-AS-ABOVE',
CURRENT_USER: 'Your Name'
```

### 4. Start Server
Double-click: `START_SERVER.bat`

### 5. Update HTML File
Original HTML file එකේ `</body>` tag එකට පෙර:
```html
<script src="secure_frontend_integration.js"></script>
</body>
```

**Done!** 🎉

---

## 📚 Documentation

විස්තරාත්මක instructions වලට:

1. **Setup Guide** → `SETUP_GUIDE.md`
   - Complete installation steps
   - Configuration details
   - Production deployment
   - Troubleshooting

2. **Quick Reference** → `QUICK_REFERENCE.md`
   - Daily operations
   - Common commands
   - Emergency procedures
   - Maintenance schedule

---

## 🔐 Security Features

### HIPAA Compliance:
- ✅ **Audit Logging**: කවුද, කවදාද, මොනවද update කළේ - හැම change එකක්ම log වෙනවා
- ✅ **Data Backup**: Auto backup before every update
- ✅ **Access Control**: API key authentication
- ✅ **PHI Protection**: Patient names, SSN, etc. logs වලට plain text එකෙන් යන්නේ නෑ

### Backup System:
- Automatic backup before every update
- Manual backup creation
- 30-day retention policy (configurable)
- Maximum 100 backups limit
- One-click restore functionality

### Audit Trail:
```
2025-02-06 14:30:16 | INFO | Excel updated | 
User: John Doe | IP: 192.168.1.55 | Row: 5 | Changes: 8 fields
```

---

## ⚙️ System Requirements

### Server Computer:
- Windows Server 2016+ / Windows 10/11
- Python 3.8+
- Network file share access
- 2GB RAM minimum
- 10GB free disk space

### Client Computers:
- Modern web browser
- Company network access

---

## 🏗️ Architecture

```
┌─────────────────┐
│  User Browser   │
│  (HTML + JS)    │
└────────┬────────┘
         │ HTTPS (API Key)
         ▼
┌─────────────────┐
│  Python Server  │
│  (Flask API)    │
└────────┬────────┘
         │
         ├─────────────► Excel File (\\fileserver\...)
         ├─────────────► Backups (\\fileserver\backups\...)
         └─────────────► Logs (\\fileserver\logs\...)
```

---

## 🔄 Workflow

1. User fills claim info in HTML app
2. Clicks "Save Work Log"
3. Frontend sends data to Python server (with API key)
4. Server creates automatic backup
5. Server updates Excel file
6. Server logs the change (audit trail)
7. User gets success confirmation

---

## 📊 What Gets Logged

### Application Log (`excel_server.log`):
- Server start/stop events
- File updates (row number, change count)
- Backup creation
- Errors and warnings

### Audit Log (`audit.log`):
- User name (who)
- IP address (from where)
- Timestamp (when)
- Row updated (what)
- Number of changes
- Hashed PHI data (compliance)

---

## 🆘 Support

### Common Issues:

**"Server offline"**
→ Check if `START_SERVER.bat` is running

**"Unauthorized"**
→ API keys match වෙනවද බලන්න

**"File not found"**
→ Network path correct ද බලන්න

**Full troubleshooting:** See `SETUP_GUIDE.md` Section 9

---

## 📝 Configuration Options

### Backup Settings:
```python
'BACKUP_RETENTION_DAYS': 30,  # කීයක් දින backups keep කරන්නද
'MAX_BACKUPS': 100,           # Maximum backup files
'AUTO_BACKUP_ENABLED': True,  # Auto backup on/off
```

### Security Settings:
```python
'API_KEY': 'secret-key',          # API authentication
'ALLOWED_IPS': ['192.168.1.0/24'], # IP whitelist (future use)
'ENABLE_AUDIT_LOG': True,         # Audit logging on/off
```

---

## 🎓 Training Materials

### For Claims Analysts (5 min read):
1. How to use the application
2. What happens when you click "Save"
3. What to do if server is down

### For IT Admins (15 min read):
1. Installation & configuration
2. Daily monitoring
3. Backup management
4. Security best practices

**Full training guide:** `SETUP_GUIDE.md`

---

## 📅 Maintenance

### Daily:
- Verify server running
- Check error logs

### Weekly:
- Review audit logs
- Test backup restore
- Check disk space

### Monthly:
- Verify backup cleanup
- Security review

### Quarterly:
- Change API key
- Update dependencies

---

## 🔄 Version History

**v1.0.0** (February 2025)
- Initial release
- HIPAA-compliant audit logging
- Automatic backup system
- API key authentication
- Network file share support
- Backup management UI

---

## 📄 License

මේ system එක ඔයාගේ company internal use එකට පමණක්. 
External distribution කරන්න එපා without proper review.

---

## ⚠️ Important Notes

1. **API Key Security**: Strong key එකක් use කරන්න, කිසිවිටෙක share නොකරන්න
2. **Network Security**: Internal network එකේ විතරක් run කරන්න
3. **Backup Testing**: මාසෙකට වතාවක් restore test කරන්න
4. **Audit Review**: Weekly audit logs review කරන්න
5. **Updates**: Python packages regularly update කරන්න

---

## 📞 Next Steps

1. ✅ Read `SETUP_GUIDE.md` completely
2. ✅ Install and configure
3. ✅ Test with sample data
4. ✅ Train your team
5. ✅ Go live!

**Questions?** 
Check `SETUP_GUIDE.md` Troubleshooting section or contact IT team.

---

**Built for RCM Companies with HIPAA Compliance in Mind** 🔒

---

## 🌟 Features Summary

| Feature | Description | Status |
|---------|-------------|--------|
| Auto Backup | Before every update | ✅ |
| Manual Backup | On-demand backup creation | ✅ |
| Backup Restore | One-click restoration | ✅ |
| Audit Logging | HIPAA-compliant logs | ✅ |
| API Security | API key authentication | ✅ |
| PHI Protection | Hashed in logs | ✅ |
| Old Backup Cleanup | Auto-delete after 30 days | ✅ |
| Network Share Support | \\server\share paths | ✅ |
| Error Logging | Detailed error tracking | ✅ |
| Multi-user Support | Concurrent access | ✅ |

---

Good luck with your implementation! 🚀
