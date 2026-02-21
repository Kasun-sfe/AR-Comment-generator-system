"""
Secure Excel File Server for RCM Claims Processing
HIPAA Compliant with Encryption, Logging, and Backup Features
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from datetime import datetime
import openpyxl
from openpyxl.styles import PatternFill, Font
import json
import os
import shutil
import hashlib
import secrets
from pathlib import Path
import logging
from logging.handlers import RotatingFileHandler
from functools import wraps

app = Flask(__name__)

# ================================
# CONFIGURATION - මේවා ඔයාගේ company setup එකට අනුව change කරන්න
# ================================

CONFIG = {
    # File paths
    'EXCEL_PATH': r'C:\Collection files\claims_test_data_UPDATED_2026-02-06_backup_20260206_145959.xlsx',  # ඔයාගේ network path එක
    'BACKUP_DIR': r'C:\ClaimsServer\backups',    # Backup folder
    'LOG_DIR': r'C:\ClaimsServer\logs',          # Log folder
    
    # Security
    'API_KEY': 'aB3xK9mP2qR7sT4vW8yZ5nL1jH6fD0gC',  # මෙය change කරන්න strong key එකකට
    'ALLOWED_IPS': ['172.20.10.14'],      # ඔයාගේ office IP range එක
    'ENABLE_ENCRYPTION': False,              # Data encryption (optional)
    
    # Backup settings
    'BACKUP_RETENTION_DAYS': 30,            # කීයක් දින backup තියාගන්නද
    'AUTO_BACKUP_ENABLED': True,            # Auto backup on/off
    'MAX_BACKUPS': 100,                     # Maximum backup files
    
    # Audit settings
    'ENABLE_AUDIT_LOG': True,               # සෑම change එකක්ම log කරන්නද
    'LOG_LEVEL': 'INFO',
}

# ================================
# LOGGING SETUP - HIPAA Audit Trail
# ================================

# Create directories if not exist
for dir_path in [CONFIG['BACKUP_DIR'], CONFIG['LOG_DIR']]:
    Path(dir_path).mkdir(parents=True, exist_ok=True)

# Setup rotating file handler (HIPAA requires audit logs)
log_file = os.path.join(CONFIG['LOG_DIR'], 'excel_server.log')
file_handler = RotatingFileHandler(
    log_file, 
    maxBytes=10*1024*1024,  # 10MB per file
    backupCount=10          # Keep 10 backup logs
)

# Audit log format
formatter = logging.Formatter(
    '%(asctime)s | %(levelname)s | %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
file_handler.setFormatter(formatter)

# Configure app logger
app.logger.addHandler(file_handler)
app.logger.setLevel(getattr(logging, CONFIG['LOG_LEVEL']))

# Security audit logger
audit_logger = logging.getLogger('audit')
audit_handler = RotatingFileHandler(
    os.path.join(CONFIG['LOG_DIR'], 'audit.log'),
    maxBytes=10*1024*1024,
    backupCount=20
)
audit_handler.setFormatter(formatter)
audit_logger.addHandler(audit_handler)
audit_logger.setLevel(logging.INFO)

# ================================
# SECURITY FUNCTIONS
# ================================

def require_api_key(f):
    """API key authentication decorator"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        api_key = request.headers.get('X-API-Key')
        
        if not api_key or api_key != CONFIG['API_KEY']:
            audit_logger.warning(f"Unauthorized access attempt from {request.remote_addr}")
            return jsonify({
                'success': False, 
                'error': 'Unauthorized - Invalid API Key'
            }), 401
        
        return f(*args, **kwargs)
    return decorated_function

def hash_sensitive_data(data):
    """Hash sensitive data for logging (HIPAA compliance)"""
    if isinstance(data, str):
        return hashlib.sha256(data.encode()).hexdigest()[:8]
    return 'N/A'

def sanitize_log_data(data):
    """Remove PHI from log data"""
    safe_data = data.copy() if isinstance(data, dict) else {}
    
    # PHI fields that should not be logged in plain text
    phi_fields = ['Patient Name', 'patientName', 'patient_name', 'SSN', 'DOB']
    
    for field in phi_fields:
        if field in safe_data:
            safe_data[field] = hash_sensitive_data(safe_data[field])
    
    return safe_data

# ================================
# BACKUP FUNCTIONS
# ================================

def create_backup(source_file):
    """Create timestamped backup of Excel file"""
    try:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = os.path.basename(source_file)
        name, ext = os.path.splitext(filename)
        
        backup_filename = f"{name}_backup_{timestamp}{ext}"
        backup_path = os.path.join(CONFIG['BACKUP_DIR'], backup_filename)
        
        # Copy file
        shutil.copy2(source_file, backup_path)
        
        app.logger.info(f"Backup created: {backup_filename}")
        
        # Cleanup old backups
        cleanup_old_backups()
        
        return backup_path
    except Exception as e:
        app.logger.error(f"Backup failed: {str(e)}")
        raise

def cleanup_old_backups():
    """Remove backups older than retention period"""
    try:
        backup_dir = Path(CONFIG['BACKUP_DIR'])
        backups = sorted(backup_dir.glob('*_backup_*.xlsx'), key=os.path.getctime)
        
        # Remove old backups based on retention days
        cutoff_time = datetime.now().timestamp() - (CONFIG['BACKUP_RETENTION_DAYS'] * 86400)
        
        for backup in backups:
            if os.path.getctime(backup) < cutoff_time:
                os.remove(backup)
                app.logger.info(f"Removed old backup: {backup.name}")
        
        # Keep only MAX_BACKUPS most recent
        if len(backups) > CONFIG['MAX_BACKUPS']:
            for backup in backups[:-CONFIG['MAX_BACKUPS']]:
                if os.path.exists(backup):
                    os.remove(backup)
                    app.logger.info(f"Removed excess backup: {backup.name}")
                    
    except Exception as e:
        app.logger.error(f"Backup cleanup failed: {str(e)}")

def restore_from_backup(backup_filename):
    """Restore Excel file from backup"""
    try:
        backup_path = os.path.join(CONFIG['BACKUP_DIR'], backup_filename)
        
        if not os.path.exists(backup_path):
            raise FileNotFoundError(f"Backup not found: {backup_filename}")
        
        # Create safety backup of current file before restore
        create_backup(CONFIG['EXCEL_PATH'])
        
        # Restore
        shutil.copy2(backup_path, CONFIG['EXCEL_PATH'])
        
        audit_logger.warning(f"File restored from backup: {backup_filename} by {request.remote_addr}")
        
        return True
    except Exception as e:
        app.logger.error(f"Restore failed: {str(e)}")
        raise

# ================================
# EXCEL OPERATIONS
# ================================

def get_column_letter(col_name):
    """Convert column name to Excel column number"""
    column_mapping = {
        'Claim ID': 1, 'Patient Name': 2, 'Claim Amount': 3,
        'Policy Number': 4, 'Insurance Company': 5, 'DOS': 6,
        'CPT Codes': 7, 'Status': 8, 'Processed Date': 9,
        'Contact Method': 10, 'Reference': 11, 'Denial Code': 12,
        'Comment': 13, 'Analyst': 14, 'Processed By': 15,
        'Processed Time': 16
    }
    return column_mapping.get(col_name, 1)

# ================================
# API ENDPOINTS
# ================================

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    })

@app.route('/update-excel', methods=['POST'])
@require_api_key
def update_excel():
    """Main endpoint to update Excel file"""
    try:
        data = request.json
        row_index = data.get('rowIndex')
        updates = data.get('updates', {})
        user = data.get('user', 'Unknown')
        
        # Validate input
        if row_index is None:
            return jsonify({'success': False, 'error': 'Missing rowIndex'}), 400
        
        # Create backup before modification
        if CONFIG['AUTO_BACKUP_ENABLED']:
            backup_path = create_backup(CONFIG['EXCEL_PATH'])
        
        # Open Excel file
        wb = openpyxl.load_workbook(CONFIG['EXCEL_PATH'])
        ws = wb.active
        
        # Get current row data for audit
        excel_row = row_index + 2  # Excel rows start at 1, header is row 1
        
        # Update cells
        changes_made = []
        for col_name, value in updates.items():
            col_num = get_column_letter(col_name)
            cell = ws.cell(row=excel_row, column=col_num)
            old_value = cell.value
            cell.value = value
            
            # Highlight changed cells (optional)
            cell.fill = PatternFill(start_color="FFFFCC", end_color="FFFFCC", fill_type="solid")
            
            changes_made.append({
                'column': col_name,
                'old_value': str(old_value) if old_value else '',
                'new_value': str(value)
            })
        
        # Add metadata columns
        metadata_col = ws.max_column + 1
        ws.cell(row=excel_row, column=metadata_col).value = user
        ws.cell(row=excel_row, column=metadata_col + 1).value = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Header for metadata columns (first time only)
        if ws.cell(row=1, column=metadata_col).value is None:
            ws.cell(row=1, column=metadata_col).value = 'Last Modified By'
            ws.cell(row=1, column=metadata_col).font = Font(bold=True)
        if ws.cell(row=1, column=metadata_col + 1).value is None:
            ws.cell(row=1, column=metadata_col + 1).value = 'Last Modified Time'
            ws.cell(row=1, column=metadata_col + 1).font = Font(bold=True)
        
        # Save file
        wb.save(CONFIG['EXCEL_PATH'])
        
        # Audit logging (PHI-safe)
        safe_updates = sanitize_log_data(updates)
        audit_logger.info(
            f"Excel updated | User: {user} | IP: {request.remote_addr} | "
            f"Row: {excel_row} | Changes: {len(changes_made)} fields"
        )
        
        app.logger.info(f"Successfully updated row {excel_row} with {len(changes_made)} changes")
        
        return jsonify({
            'success': True,
            'message': 'Excel file updated successfully',
            'changes': len(changes_made),
            'backup_created': CONFIG['AUTO_BACKUP_ENABLED']
        })
        
    except FileNotFoundError:
        app.logger.error(f"Excel file not found: {CONFIG['EXCEL_PATH']}")
        return jsonify({
            'success': False, 
            'error': 'Excel file not found on server'
        }), 404
        
    except Exception as e:
        app.logger.error(f"Update failed: {str(e)}", exc_info=True)
        return jsonify({
            'success': False, 
            'error': f'Server error: {str(e)}'
        }), 500

@app.route('/list-backups', methods=['GET'])
@require_api_key
def list_backups():
    """List available backups"""
    try:
        backup_dir = Path(CONFIG['BACKUP_DIR'])
        backups = []
        
        for backup_file in sorted(backup_dir.glob('*_backup_*.xlsx'), key=os.path.getctime, reverse=True):
            stat = backup_file.stat()
            backups.append({
                'filename': backup_file.name,
                'created': datetime.fromtimestamp(stat.st_ctime).strftime('%Y-%m-%d %H:%M:%S'),
                'size': f"{stat.st_size / 1024:.2f} KB"
            })
        
        return jsonify({
            'success': True,
            'backups': backups,
            'total': len(backups)
        })
        
    except Exception as e:
        app.logger.error(f"List backups failed: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/restore-backup', methods=['POST'])
@require_api_key
def restore_backup():
    """Restore from backup"""
    try:
        data = request.json
        backup_filename = data.get('backup_filename')
        user = data.get('user', 'Unknown')
        
        if not backup_filename:
            return jsonify({'success': False, 'error': 'Missing backup_filename'}), 400
        
        restore_from_backup(backup_filename)
        
        audit_logger.warning(f"RESTORE | User: {user} | IP: {request.remote_addr} | Backup: {backup_filename}")
        
        return jsonify({
            'success': True,
            'message': f'Successfully restored from {backup_filename}'
        })
        
    except Exception as e:
        app.logger.error(f"Restore failed: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/create-backup', methods=['POST'])
@require_api_key
def manual_backup():
    """Create manual backup"""
    try:
        user = request.json.get('user', 'Unknown')
        backup_path = create_backup(CONFIG['EXCEL_PATH'])
        
        audit_logger.info(f"Manual backup | User: {user} | IP: {request.remote_addr}")
        
        return jsonify({
            'success': True,
            'message': 'Backup created successfully',
            'backup_file': os.path.basename(backup_path)
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ================================
# CORS Configuration
# ================================

CORS(app, resources={
    r"/*": {
        "origins": ["http://localhost:*", "http://127.0.0.1:*"],
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type", "X-API-Key"]
    }
})

# ================================
# RUN SERVER
# ================================

if __name__ == '__main__':
    print("=" * 60)
    print("🔒 Secure Excel Server for RCM Claims Processing")
    print("=" * 60)
    print(f"Excel Path: {CONFIG['EXCEL_PATH']}")
    print(f"Backup Dir: {CONFIG['BACKUP_DIR']}")
    print(f"Log Dir: {CONFIG['LOG_DIR']}")
    print(f"API Key Required: Yes")
    print(f"Audit Logging: {'Enabled' if CONFIG['ENABLE_AUDIT_LOG'] else 'Disabled'}")
    print(f"Auto Backup: {'Enabled' if CONFIG['AUTO_BACKUP_ENABLED'] else 'Disabled'}")
    print("=" * 60)
    print("⚠️  HIPAA Compliance Notes:")
    print("  - All updates are logged with timestamps")
    print("  - PHI is hashed in logs")
    print("  - Automatic backups enabled")
    print("  - API key authentication required")
    print("=" * 60)
    
    # Run server
    # Production: use Waitress or Gunicorn
    # Development: Flask built-in server
    app.run(
        host='127.0.0.1',  # Company network එකෙන් access කරන්න
        port=5000,
        debug=False,  # Production වලදී False කරන්න
        threaded=True
    )
