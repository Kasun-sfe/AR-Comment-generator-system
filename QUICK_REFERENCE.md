# 📋 Quick Reference Card
## Claims Excel Server - Daily Operations

---

## 🚀 Starting the Server

**Method 1: Double-click**
```
START_SERVER.bat
```

**Method 2: Command Line**
```cmd
cd C:\ClaimsServer
python secure_excel_server.py
```

**Check if running:**
Browser එකෙන් යන්න: `http://localhost:5000/health`

---

## 👥 For Claims Analysts (Users)

### Opening the Application:
1. Open `claims_app.html` in browser
2. Click "Choose Excel File"
3. Select claim from dropdown
4. Fill remaining info
5. Generate comment
6. **Save Work Log** ← මෙකෙන් server file update වෙනවා

### If Server is Down:
- App එක local mode එකෙන් වැඩ කරයි
- Save කරද්දී server update වෙන්නේ නෑ
- IT team එකට කියන්න server restart කරන්න

---

## 🔧 For IT/Admin

### Daily Checks:
```cmd
# 1. Server running වෙනවද
netstat -an | findstr :5000

# 2. Disk space තියෙනවද
dir "\\fileserver\shared\claims\backups"

# 3. Recent errors තියෙනවද
type "\\fileserver\shared\claims\logs\excel_server.log" | findstr ERROR
```

### Restart Server:
```cmd
# If running as service
nssm restart ClaimsExcelServer

# If running manually
Ctrl+C (stop)
START_SERVER.bat (start)
```

### View Logs:
```cmd
# Application logs
notepad "\\fileserver\shared\claims\logs\excel_server.log"

# Audit logs (HIPAA)
notepad "\\fileserver\shared\claims\logs\audit.log"
```

---

## 🔄 Backup Operations

### List All Backups:
Application තුළ:
1. Click "Manage Backups" button
2. View list of all backups

### Create Manual Backup:
1. Click "Manage Backups"
2. Click "Create New Backup"

### Restore from Backup:
1. Click "Manage Backups"
2. Select backup file
3. Click "Restore"
4. ⚠️ Confirm restoration

---

## 🆘 Emergency Procedures

### If Excel File Gets Corrupted:

**Step 1: Stop all updates**
```cmd
nssm stop ClaimsExcelServer
```

**Step 2: Restore from backup**
1. Go to backups folder
2. Find most recent good backup
3. Copy & rename to original filename
4. Restart server

**Step 3: Verify**
- Open Excel file manually
- Check data integrity
- Restart server

### If Server Won't Start:

**Check 1: Python**
```cmd
python --version
```

**Check 2: Dependencies**
```cmd
pip install -r requirements.txt --upgrade
```

**Check 3: File Paths**
- Open `secure_excel_server.py`
- Verify CONFIG paths exist

**Check 4: Permissions**
- Can server account access network share?
- Test: Copy a file to backup folder manually

---

## 📊 Understanding Logs

### Application Log (excel_server.log):
```
2025-02-06 14:30:15 | INFO | Backup created: data_backup_20250206_143015.xlsx
2025-02-06 14:30:16 | INFO | Successfully updated row 5 with 8 changes
2025-02-06 14:35:20 | ERROR | Excel file not found: \\fileserver\...
```

### Audit Log (audit.log):
```
2025-02-06 14:30:16 | INFO | Excel updated | User: John Doe | IP: 192.168.1.55 | Row: 5 | Changes: 8 fields
2025-02-06 15:45:30 | WARNING | RESTORE | User: Admin | IP: 192.168.1.10 | Backup: data_backup_20250206_143015.xlsx
```

---

## 🔐 Security Reminders

### API Key:
- Never share API key via email/chat
- Change quarterly
- Update in both server & frontend files

### Access Control:
- Only authorized IPs can connect
- Monitor audit.log for suspicious activity
- Report unauthorized access immediately

### Data Protection:
- PHI data never in plain text logs
- All changes tracked with user & timestamp
- Automatic backups before every update

---

## 📞 Who to Contact

### Server Down:
→ IT Helpdesk: ext. XXXX

### Data Issues:
→ Claims Manager: ext. XXXX

### Security Concerns:
→ Security Officer: ext. XXXX

### HIPAA Compliance:
→ Compliance Officer: ext. XXXX

---

## ⚡ Quick Troubleshooting

| Problem | Quick Fix |
|---------|-----------|
| "Server offline" message | Check if START_SERVER.bat is running |
| "Unauthorized" error | Verify API key matches in both files |
| Slow performance | Check network connection to file server |
| Backup not created | Check disk space in backup folder |
| Can't restore backup | Stop server first, then retry |

---

## 📅 Maintenance Schedule

### Daily:
- [ ] Verify server is running
- [ ] Check error logs

### Weekly:
- [ ] Review audit logs
- [ ] Test backup restoration
- [ ] Check disk space

### Monthly:
- [ ] Verify backup cleanup working
- [ ] Review security access
- [ ] Update documentation if needed

### Quarterly:
- [ ] Change API key
- [ ] Review retention policies
- [ ] IT security audit

---

## 💡 Pro Tips

1. **Keep browser tab open**: Server එක background එකේ run වෙද්දී browser tab එක close කරන්න එපා

2. **Regular backups**: දවසකට 2-3 වතාරක් manual backup create කරන්න

3. **Monitor logs**: Weekly එකක් audit.log review කරලා suspicious activity තියෙනවද බලන්න

4. **Test restores**: මාසෙකට වතාවක backup restoration test කරන්න

5. **Document changes**: API key හෝ paths change කරද්දී team එකට දන්වන්න

---

**Last Updated:** February 2025
**Version:** 1.0
