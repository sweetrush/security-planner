// Main JavaScript for Security Planner

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'))
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl)
    });

    // Auto-hide flash messages
    setTimeout(function() {
        const alerts = document.querySelectorAll('.alert');
        alerts.forEach(function(alert) {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);

    // Initialize security score charts
    initializeSecurityCharts();

    // Initialize risk matrix
    initializeRiskMatrix();

    // Handle plan item status updates
    initializePlanItemUpdates();

    // Handle security control updates
    initializeSecurityControlUpdates();

    // Handle dynamic form submissions
    initializeDynamicForms();
});

// Security Charts
function initializeSecurityCharts() {
    const chartElements = document.querySelectorAll('[data-chart-type]');

    chartElements.forEach(element => {
        const chartType = element.dataset.chartType;
        const chartData = JSON.parse(element.dataset.chartData || '{}');

        const ctx = element.getContext('2d');

        switch(chartType) {
            case 'security-score':
                createSecurityScoreChart(ctx, chartData);
                break;
            case 'risk-distribution':
                createRiskDistributionChart(ctx, chartData);
                break;
            case 'implementation-progress':
                createImplementationProgressChart(ctx, chartData);
                break;
        }
    });
}

function createSecurityScoreChart(ctx, data) {
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.labels || [],
            datasets: [{
                label: 'Security Score',
                data: data.scores || [],
                borderColor: 'rgb(75, 192, 192)',
                backgroundColor: 'rgba(75, 192, 192, 0.2)',
                tension: 0.1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100
                }
            }
        }
    });
}

function createRiskDistributionChart(ctx, data) {
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Low', 'Medium', 'High', 'Critical'],
            datasets: [{
                data: data.risks || [0, 0, 0, 0],
                backgroundColor: [
                    '#28a745',
                    '#ffc107',
                    '#fd7e14',
                    '#dc3545'
                ]
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false
        }
    });
}

function createImplementationProgressChart(ctx, data) {
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.categories || [],
            datasets: [{
                label: 'Completed',
                data: data.completed || [],
                backgroundColor: '#28a745'
            }, {
                label: 'In Progress',
                data: data.in_progress || [],
                backgroundColor: '#ffc107'
            }, {
                label: 'Not Started',
                data: data.not_started || [],
                backgroundColor: '#6c757d'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            scales: {
                x: {
                    stacked: true
                },
                y: {
                    stacked: true,
                    beginAtZero: true
                }
            }
        }
    });
}

// Risk Matrix
function initializeRiskMatrix() {
    const riskMatrixElements = document.querySelectorAll('.risk-matrix');

    riskMatrixElements.forEach(matrix => {
        const cells = matrix.querySelectorAll('.risk-cell');

        cells.forEach(cell => {
            cell.addEventListener('click', function() {
                const likelihood = parseInt(this.dataset.likelihood);
                const impact = parseInt(this.dataset.impact);

                updateRiskValue(likelihood, impact);
            });
        });
    });
}

function updateRiskValue(likelihood, impact) {
    const riskScore = likelihood * impact;
    const riskLevel = getRiskLevel(riskScore);

    const riskScoreElement = document.getElementById('risk-score');
    const riskLevelElement = document.getElementById('risk-level');

    if (riskScoreElement) {
        riskScoreElement.textContent = riskScore;
    }

    if (riskLevelElement) {
        riskLevelElement.textContent = riskLevel;
        riskLevelElement.className = `badge bg-${getRiskLevelColor(riskLevel)}`;
    }
}

function getRiskLevel(score) {
    if (score <= 2) return 'Low';
    if (score <= 6) return 'Medium';
    if (score <= 12) return 'High';
    return 'Critical';
}

function getRiskLevelColor(level) {
    const colors = {
        'Low': 'success',
        'Medium': 'warning',
        'High': 'danger',
        'Critical': 'dark'
    };
    return colors[level] || 'secondary';
}

// Plan Item Updates
function initializePlanItemUpdates() {
    const statusSelects = document.querySelectorAll('.plan-item-status');

    statusSelects.forEach(select => {
        select.addEventListener('change', function() {
            const itemId = this.dataset.itemId;
            const newStatus = this.value;

            updatePlanItemStatus(itemId, newStatus);
        });
    });
}

function updatePlanItemStatus(itemId, status) {
    const url = `/api/plan_item/${itemId}/status`;
    const csrfToken = document.querySelector('meta[name=csrf-token]')?.getAttribute('content');

    fetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken
        },
        body: JSON.stringify({ status: status })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            showNotification('Plan item status updated successfully', 'success');

            // Update UI elements
            const statusBadge = document.getElementById(`status-badge-${itemId}`);
            if (statusBadge) {
                statusBadge.className = `badge bg-${getStatusColor(status)}`;
                statusBadge.textContent = formatStatus(status);
            }
        } else {
            showNotification('Error updating plan item status', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('Error updating plan item status', 'error');
    });
}

// Security Control Updates
function initializeSecurityControlUpdates() {
    const controlForms = document.querySelectorAll('.security-control-form');

    controlForms.forEach(form => {
        form.addEventListener('submit', function(e) {
            e.preventDefault();

            const formData = new FormData(this);
            const controlId = this.dataset.controlId;

            updateSecurityControl(controlId, formData);
        });
    });
}

function updateSecurityControl(controlId, formData) {
    const url = `/api/control/${controlId}/update`;
    const csrfToken = document.querySelector('meta[name=csrf-token]')?.getAttribute('content');

    const data = Object.fromEntries(formData.entries());

    fetch(url, {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken
        },
        body: JSON.stringify(data)
    })
    .then(response => response.json())
    .then(data => {
        if (data.id) {
            showNotification('Security control updated successfully', 'success');

            // Update assessment score if provided
            if (data.assessment_score !== undefined) {
                updateAssessmentScore(data.assessment_score);
            }
        } else {
            showNotification('Error updating security control', 'error');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showNotification('Error updating security control', 'error');
    });
}

function updateAssessmentScore(score) {
    const scoreElements = document.querySelectorAll('.assessment-score');
    scoreElements.forEach(element => {
        element.textContent = score.toFixed(1);
        element.className = `assessment-score ${getScoreClass(score)}`;
    });
}

function getScoreClass(score) {
    if (score >= 80) return 'high';
    if (score >= 60) return 'medium';
    return 'low';
}

// Dynamic Forms
function initializeDynamicForms() {
    // Handle dynamic field additions
    const addFieldButtons = document.querySelectorAll('.add-field-btn');

    addFieldButtons.forEach(button => {
        button.addEventListener('click', function() {
            const container = this.dataset.container;
            const template = this.dataset.template;

            addDynamicField(container, template);
        });
    });

    // Handle field removals
    document.addEventListener('click', function(e) {
        if (e.target.matches('.remove-field-btn')) {
            e.target.closest('.dynamic-field').remove();
        }
    });
}

function addDynamicField(containerId, template) {
    const container = document.getElementById(containerId);
    const fieldCount = container.children.length;
    const fieldHtml = template.replace(/__INDEX__/g, fieldCount);

    const tempDiv = document.createElement('div');
    tempDiv.innerHTML = fieldHtml;

    container.appendChild(tempDiv.firstElementChild);
}

// Utility Functions
function getStatusColor(status) {
    const colors = {
        'not_started': 'secondary',
        'in_progress': 'primary',
        'completed': 'success',
        'blocked': 'danger',
        'not_implemented': 'danger',
        'partially_implemented': 'warning',
        'implemented': 'success',
        'exceeds_requirements': 'info'
    };
    return colors[status] || 'secondary';
}

function formatStatus(status) {
    return status.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
}

function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification ${type}`;
    notification.textContent = message;

    document.body.appendChild(notification);

    setTimeout(() => {
        notification.remove();
    }, 3000);
}

// Auto-save functionality
function initializeAutoSave() {
    const autoSaveElements = document.querySelectorAll('[data-auto-save]');

    autoSaveElements.forEach(element => {
        let saveTimeout;

        element.addEventListener('input', function() {
            clearTimeout(saveTimeout);

            saveTimeout = setTimeout(() => {
                autoSaveField(this);
            }, 1000);
        });
    });
}

function autoSaveField(element) {
    const url = element.dataset.autoSave;
    const value = element.value;
    const field = element.dataset.field;

    fetch(url, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({ [field]: value })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            element.classList.add('auto-saved');
            setTimeout(() => {
                element.classList.remove('auto-saved');
            }, 2000);
        }
    })
    .catch(error => {
        console.error('Auto-save error:', error);
    });
}

// Export functionality
function exportData(type, format = 'json') {
    const url = `/api/export/${type}?format=${format}`;

    fetch(url)
    .then(response => response.blob())
    .then(blob => {
        const downloadUrl = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = downloadUrl;
        a.download = `${type}_export.${format}`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(downloadUrl);
        document.body.removeChild(a);
    })
    .catch(error => {
        console.error('Export error:', error);
        showNotification('Error exporting data', 'error');
    });
}

// Initialize auto-save when page loads
document.addEventListener('DOMContentLoaded', initializeAutoSave);