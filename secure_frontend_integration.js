// ========================================
// SECURE API CONFIGURATION - FIXED VERSION
// Server running on 127.0.0.1:5000
// ========================================

const API_CONFIG = {
    BASE_URL: 'http://127.0.0.1:5000',  // ✅ FIXED: Use 127.0.0.1 instead of localhost
    API_KEY: 'aB3xK9mP2qR7sT4vW8yZ5nL1jH6fD0gC', // Same as server
    TIMEOUT: 30000, // 30 seconds
    CURRENT_USER: 'Claims Analyst' // Your name
};

// ========================================
// SECURE API FUNCTIONS
// ========================================

async function secureApiCall(endpoint, method = 'GET', data = null) {
    try {
        const options = {
            method: method,
            headers: {
                'Content-Type': 'application/json',
                'X-API-Key': API_CONFIG.API_KEY
            }
        };

        if (data && method !== 'GET') {
            options.body = JSON.stringify(data);
        }

        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), API_CONFIG.TIMEOUT);
        options.signal = controller.signal;

        const response = await fetch(`${API_CONFIG.BASE_URL}${endpoint}`, options);
        clearTimeout(timeoutId);
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }

        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        throw error;
    }
}

// ========================================
// BACKUP MANAGEMENT FUNCTIONS
// ========================================

async function createManualBackup() {
    try {
        showLoadingIndicator('Creating backup...');
        
        const result = await secureApiCall('/create-backup', 'POST', {
            user: API_CONFIG.CURRENT_USER
        });

        hideLoadingIndicator();

        if (result.success) {
            alert(`✅ Backup created successfully!\n\nFile: ${result.backup_file}`);
        } else {
            alert(`❌ Backup failed: ${result.error}`);
        }
    } catch (error) {
        hideLoadingIndicator();
        alert(`❌ Error creating backup: ${error.message}`);
    }
}

async function listAvailableBackups() {
    try {
        showLoadingIndicator('Loading backups...');
        
        const result = await secureApiCall('/list-backups', 'GET');
        
        hideLoadingIndicator();

        if (result.success) {
            showBackupListModal(result.backups);
        } else {
            alert(`❌ Error loading backups: ${result.error}`);
        }
    } catch (error) {
        hideLoadingIndicator();
        alert(`❌ Error: ${error.message}`);
    }
}

async function restoreFromBackup(backupFilename) {
    const confirmed = confirm(
        `⚠️ WARNING: This will restore the Excel file from backup.\n\n` +
        `Backup: ${backupFilename}\n\n` +
        `Current file will be backed up before restore.\n\n` +
        `Are you sure you want to continue?`
    );

    if (!confirmed) return;

    try {
        showLoadingIndicator('Restoring from backup...');
        
        const result = await secureApiCall('/restore-backup', 'POST', {
            backup_filename: backupFilename,
            user: API_CONFIG.CURRENT_USER
        });

        hideLoadingIndicator();

        if (result.success) {
            alert(`✅ ${result.message}`);
            closeBackupModal();
        } else {
            alert(`❌ Restore failed: ${result.error}`);
        }
    } catch (error) {
        hideLoadingIndicator();
        alert(`❌ Error: ${error.message}`);
    }
}

function showBackupListModal(backups) {
    const modal = document.getElementById('backupModal') || createBackupModal();
    const container = document.getElementById('backupListContainer');

    if (backups.length === 0) {
        container.innerHTML = `
            <div style="text-align: center; padding: 3rem; color: #6b7280;">
                <i class="fas fa-inbox" style="font-size: 3rem; margin-bottom: 1rem; color: #d1d5db;"></i>
                <p style="font-size: 1.125rem; font-weight: 600;">No backups found</p>
            </div>
        `;
    } else {
        container.innerHTML = backups.map(backup => `
            <div class="backup-item">
                <div class="backup-info">
                    <div class="backup-name">
                        <i class="fas fa-file-excel" style="color: #16a34a; margin-right: 0.5rem;"></i>
                        ${backup.filename}
                    </div>
                    <div class="backup-meta">
                        <span><i class="fas fa-clock"></i> ${backup.created}</span>
                        <span><i class="fas fa-hdd"></i> ${backup.size}</span>
                    </div>
                </div>
                <button 
                    onclick="restoreFromBackup('${backup.filename}')" 
                    class="btn btn-primary" 
                    style="padding: 0.5rem 1rem;">
                    <i class="fas fa-undo"></i> Restore
                </button>
            </div>
        `).join('');
    }

    modal.classList.add('show');
}

function createBackupModal() {
    const modal = document.createElement('div');
    modal.id = 'backupModal';
    modal.className = 'modal';
    modal.innerHTML = `
        <div class="modal-content">
            <div class="modal-header">
                <h2 class="modal-title">
                    <i class="fas fa-history"></i>
                    Backup Management
                </h2>
                <button class="modal-close" onclick="closeBackupModal()">
                    <i class="fas fa-times"></i>
                </button>
            </div>
            <div class="modal-body">
                <div style="margin-bottom: 1.5rem;">
                    <button onclick="createManualBackup()" class="btn btn-success" style="width: 100%;">
                        <i class="fas fa-save"></i> Create New Backup
                    </button>
                </div>
                <div id="backupListContainer"></div>
            </div>
        </div>
    `;

    // Add styles
    const style = document.createElement('style');
    style.textContent = `
        .backup-item {
            background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
            border: 2px solid #e2e8f0;
            border-radius: 0.75rem;
            padding: 1.5rem;
            margin-bottom: 1rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            transition: all 0.3s;
        }
        .backup-item:hover {
            border-color: #3b82f6;
            box-shadow: 0 4px 12px rgba(59, 130, 246, 0.15);
        }
        .backup-info {
            flex: 1;
        }
        .backup-name {
            font-size: 1rem;
            font-weight: 600;
            color: #1f2937;
            margin-bottom: 0.5rem;
        }
        .backup-meta {
            font-size: 0.875rem;
            color: #6b7280;
            display: flex;
            gap: 1.5rem;
        }
        .backup-meta span {
            display: flex;
            align-items: center;
            gap: 0.25rem;
        }
    `;
    document.head.appendChild(style);
    document.body.appendChild(modal);
    
    return modal;
}

function closeBackupModal() {
    const modal = document.getElementById('backupModal');
    if (modal) modal.classList.remove('show');
}

// ========================================
// LOADING INDICATOR
// ========================================

function showLoadingIndicator(message = 'Processing...') {
    let loader = document.getElementById('loadingOverlay');
    
    if (!loader) {
        loader = document.createElement('div');
        loader.id = 'loadingOverlay';
        loader.innerHTML = `
            <div style="background: white; padding: 2rem 3rem; border-radius: 1rem; text-align: center; box-shadow: 0 20px 60px rgba(0,0,0,0.3);">
                <div class="spinner"></div>
                <p id="loadingMessage" style="margin-top: 1rem; font-weight: 600; color: #1f2937;"></p>
            </div>
        `;
        
        const style = document.createElement('style');
        style.textContent = `
            #loadingOverlay {
                position: fixed;
                top: 0;
                left: 0;
                right: 0;
                bottom: 0;
                background: rgba(0, 0, 0, 0.6);
                display: flex;
                align-items: center;
                justify-content: center;
                z-index: 10000;
                backdrop-filter: blur(4px);
            }
            .spinner {
                border: 4px solid #f3f4f6;
                border-top: 4px solid #3b82f6;
                border-radius: 50%;
                width: 50px;
                height: 50px;
                animation: spin 1s linear infinite;
                margin: 0 auto;
            }
            @keyframes spin {
                0% { transform: rotate(0deg); }
                100% { transform: rotate(360deg); }
            }
        `;
        document.head.appendChild(style);
        document.body.appendChild(loader);
    }
    
    document.getElementById('loadingMessage').textContent = message;
    loader.style.display = 'flex';
}

function hideLoadingIndicator() {
    const loader = document.getElementById('loadingOverlay');
    if (loader) loader.style.display = 'none';
}

// ========================================
// UPDATED SAVE WORK LOG WITH SERVER SYNC
// ========================================

async function saveWorkLogSecure() {
    const workLog = {
        date: new Date().toISOString(),
        category: currentCategory,
        claimId: formData.claimId,
        patientName: formData.patientName,
        claimAmount: formData.claimAmount,
        policyNumber: formData.policyNumber,
        cptCodes: formData.cptCodes,
        analystName: API_CONFIG.CURRENT_USER,
        insuranceCompany: formData.insuranceCompany,
        contactMethod: formData.contactMethod,
        comment: formData.generatedComment
    };

    // Save locally first
    workedClaims.push(workLog);
    saveWorkedClaims();

    // If Excel was imported, update server file
    if (excelWorkbook && selectedClaimIndex >= 0) {
        try {
            showLoadingIndicator('Updating server file...');

            const updateData = {
                rowIndex: selectedClaimIndex,
                user: API_CONFIG.CURRENT_USER,
                updates: {
                    'Status': currentCategory,
                    'Processed Date': new Date().toLocaleDateString('en-US'),
                    'Contact Method': formData.contactMethod,
                    'Reference': formData.callReference || formData.chatReference || formData.ivrReference || 'N/A',
                    'Denial Code': formData.denialCode || 'N/A',
                    'Comment': formData.generatedComment,
                    'Analyst': API_CONFIG.CURRENT_USER,
                    'CPT Codes': formData.cptCodes.join(', ')
                }
            };

            const result = await secureApiCall('/update-excel', 'POST', updateData);

            hideLoadingIndicator();

            if (result.success) {
                alert(
                    `✅ Work log saved successfully!\n\n` +
                    `${result.changes} fields updated\n` +
                    `${result.backup_created ? '✓ Backup created automatically' : ''}`
                );
            } else {
                throw new Error(result.error);
            }

        } catch (error) {
            hideLoadingIndicator();
            
            const retry = confirm(
                `⚠️ Server update failed: ${error.message}\n\n` +
                `Local save was successful, but server file was not updated.\n\n` +
                `Would you like to retry?`
            );

            if (retry) {
                return saveWorkLogSecure();
            }
        }
    } else {
        alert('✅ Work log saved locally!');
    }

    resetForm();
    showStep('basicInfoStep');
    updateExportButton();
}

// ========================================
// SERVER HEALTH CHECK
// ========================================

async function checkServerHealth() {
    try {
        const result = await secureApiCall('/health', 'GET');
        
        if (result.status === 'healthy') {
            console.log('✅ Server connection OK');
            showNotification('Server connected', 'success');
            return true;
        }
    } catch (error) {
        console.warn('⚠️ Server not reachable:', error.message);
        showNotification('Server offline - using local mode', 'warning');
        return false;
    }
}

// ========================================
// ADD BACKUP BUTTON TO UI
// ========================================

function addBackupButton() {
    const floatingActions = document.querySelector('.floating-actions');
    if (!floatingActions) return;
    
    const backupBtn = document.createElement('button');
    backupBtn.className = 'action-btn';
    backupBtn.style.backgroundColor = '#8b5cf6';
    backupBtn.innerHTML = `
        <i class="fas fa-database"></i>
        <span>Manage Backups</span>
    `;
    backupBtn.onclick = listAvailableBackups;
    
    floatingActions.insertBefore(backupBtn, floatingActions.firstChild);
}

// ========================================
// INITIALIZE ON PAGE LOAD
// ========================================

document.addEventListener('DOMContentLoaded', function() {
    // Add backup management
    addBackupButton();
    
    // Check server connection
    checkServerHealth();
    
    // Replace old save button handler
    const oldSaveBtn = document.getElementById('saveWorkLogBtn');
    if (oldSaveBtn) {
        oldSaveBtn.onclick = saveWorkLogSecure;
    }
});

// ========================================
// NOTIFICATION HELPER
// ========================================

function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${type === 'success' ? '#10b981' : type === 'warning' ? '#f59e0b' : '#3b82f6'};
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 0.5rem;
        box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        z-index: 10001;
        animation: slideIn 0.3s ease;
        font-weight: 600;
    `;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => notification.remove(), 300);
    }, 3000);
}

// Add animation styles
const animStyle = document.createElement('style');
animStyle.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(400px);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(400px);
            opacity: 0;
        }
    }
`;
document.head.appendChild(animStyle);
