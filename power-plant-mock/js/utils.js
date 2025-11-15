// Utility functions

// Show notification
function showNotification(message, type = 'info') {
    // Remove any existing notifications
    const existingNotifications = document.querySelectorAll('.custom-notification');
    existingNotifications.forEach(notification => notification.remove());
    
    const notification = document.createElement('div');
    notification.className = `custom-notification alert alert-${type === 'error' ? 'danger' : 'success'} alert-dismissible fade show`;
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(notification);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

// Show chart error
function showChartError(elementId, chartName) {
    const element = document.getElementById(elementId);
    if (element) {
        element.innerHTML = `
            <div class="chart-loading">
                <i class="fas fa-exclamation-triangle fa-2x mb-3"></i>
                <p><strong>${chartName}</strong></p>
                <p style="font-size: 0.9rem;">Chart data not available</p>
            </div>
        `;
    }
}

// Show chart loading states
function showChartLoadingStates() {
    const chartContainers = [
        'loadPowerChart', 'pressureTempChart', 'pressureAnalysisChart', 
        'temperatureAnalysisChart', 'stressLoadChart', 'stressLimitsChart'
    ];
    
    chartContainers.forEach(containerId => {
        const container = document.getElementById(containerId);
        if (container) {
            container.innerHTML = `
                <div class="chart-loading">
                    <div class="spinner"></div>
                    <p class="mt-2">Loading chart data...</p>
                </div>
            `;
        }
    });
}

// Clear chart
function clearChart(elementId, chartName) {
    const element = document.getElementById(elementId);
    if (element) {
        element.innerHTML = `
            <div class="chart-loading">
                <i class="fas fa-chart-line fa-2x mb-3"></i>
                <p><strong>${chartName}</strong></p>
                <p style="font-size: 0.9rem;">Enable stress analysis to view this chart</p>
            </div>
        `;
    }
}

// Update legend
function updateLegend(legendId, series) {
    const legend = document.getElementById(legendId);
    if (!legend) return;
    
    legend.innerHTML = '';
    
    series.forEach(serie => {
        const item = document.createElement('div');
        item.className = 'legend-item';
        item.innerHTML = `
            <div class="legend-color" style="background-color: ${serie.stroke}"></div>
            <span style="font-size: 0.8rem;">${serie.label}</span>
        `;
        legend.appendChild(item);
    });
}

// Clean chart data
function cleanChartData(dataArrays) {
    return dataArrays.map(arr => {
        if (!Array.isArray(arr)) {
            console.log('Warning: Non-array data provided to chart');
            return [];
        }
        
        // Ensure all values are valid numbers
        const cleaned = arr.map(val => {
            if (val === null || val === undefined) return 0;
            const num = Number(val);
            if (isNaN(num) || !isFinite(num)) {
                console.log('Warning: Invalid number in chart data:', val);
                return 0;
            }
            return num;
        });
        
        if (cleaned.length === 0) {
            console.log('Warning: Empty data array after cleaning');
            return [0];
        }
        
        return cleaned;
    });
}

// Handle window resize for responsive charts
function handleResize() {
    Object.values(charts).forEach(chart => {
        if (chart && chart.root) {
            const width = chart.root.offsetWidth;
            chart.setSize({ width, height: 300 });
        }
    });
}

// Load HTML components
async function loadHTMLComponent(elementId, filePath) {
    try {
        const response = await fetch(filePath);
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        const html = await response.text();
        document.getElementById(elementId).innerHTML = html;
        console.log(`✅ Loaded ${filePath} into ${elementId}`);
        return true;
    } catch (error) {
        console.error(`❌ Failed to load ${filePath}:`, error);
        // Show fallback content
        document.getElementById(elementId).innerHTML = `
            <div class="alert alert-warning">
                <i class="fas fa-exclamation-triangle me-2"></i>
                Failed to load component: ${filePath}
            </div>
        `;
        return false;
    }
}

// Load all HTML components
async function loadAllComponents() {
    console.log('🔄 Loading HTML components...');
    
    const components = [
        { id: 'headerSection', file: 'components/header.html' },
        { id: 'inputPanel', file: 'components/input-panel.html' },
        { id: 'outputPanel', file: 'components/output-panel.html' }
    ];
    
    for (const component of components) {
        await loadHTMLComponent(component.id, component.file);
        // Small delay to ensure DOM is updated
        await new Promise(resolve => setTimeout(resolve, 50));
    }
    
    console.log('✅ All HTML components loaded');
}

// Debounce function for performance
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Format number with precision
function formatNumber(value, precision = 3) {
    if (value === null || value === undefined) return '0';
    return Number(value).toFixed(precision);
}

// Validate input parameters
function validateParameters(parameters) {
    const errors = [];
    
    if (parameters.initial_load < 0.1 || parameters.initial_load > 1.0) {
        errors.push('Initial load must be between 0.1 and 1.0 pu');
    }
    
    if (parameters.final_load < 0.1 || parameters.final_load > 1.0) {
        errors.push('Final load must be between 0.1 and 1.0 pu');
    }
    
    if (parameters.duration < 10 || parameters.duration > 3600) {
        errors.push('Duration must be between 10 and 3600 seconds');
    }
    
    if (parameters.time_step < 0.1 || parameters.time_step > 5.0) {
        errors.push('Time step must be between 0.1 and 5.0 seconds');
    }
    
    if (parameters.initial_temperature < 400 || parameters.initial_temperature > 600) {
        errors.push('Initial temperature must be between 400 and 600 °C');
    }
    
    return errors;
}

// Export simulation data
function exportSimulationData(simulationData) {
    if (!simulationData) {
        showNotification('No simulation data to export', 'error');
        return;
    }
    
    try {
        const dataStr = JSON.stringify(simulationData, null, 2);
        const dataBlob = new Blob([dataStr], { type: 'application/json' });
        
        const url = URL.createObjectURL(dataBlob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `simulation_${simulationData.simulation_id || Date.now()}.json`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        URL.revokeObjectURL(url);
        
        showNotification('Simulation data exported successfully!', 'success');
    } catch (error) {
        console.error('Export failed:', error);
        showNotification('Failed to export simulation data', 'error');
    }
}

// Generate random ID
function generateId() {
    return 'id_' + Math.random().toString(36).substr(2, 9);
}

// Check if element exists
function elementExists(id) {
    return document.getElementById(id) !== null;
}

// Safe element getter
function getElement(id) {
    const element = document.getElementById(id);
    if (!element) {
        console.warn(`Element with id '${id}' not found`);
    }
    return element;
}

// Initialize tooltips
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    const tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    return tooltipList;
}

// Format time for display
function formatTime(seconds) {
    if (seconds < 60) {
        return `${seconds.toFixed(1)}s`;
    } else if (seconds < 3600) {
        const minutes = Math.floor(seconds / 60);
        const remainingSeconds = seconds % 60;
        return `${minutes}m ${remainingSeconds.toFixed(0)}s`;
    } else {
        const hours = Math.floor(seconds / 3600);
        const minutes = Math.floor((seconds % 3600) / 60);
        return `${hours}h ${minutes}m`;
    }
}

// Color utilities
function lightenColor(color, percent) {
    const num = parseInt(color.replace("#", ""), 16);
    const amt = Math.round(2.55 * percent);
    const R = (num >> 16) + amt;
    const G = (num >> 8 & 0x00FF) + amt;
    const B = (num & 0x0000FF) + amt;
    return "#" + (0x1000000 + (R < 255 ? R < 1 ? 0 : R : 255) * 0x10000 +
        (G < 255 ? G < 1 ? 0 : G : 255) * 0x100 +
        (B < 255 ? B < 1 ? 0 : B : 255)).toString(16).slice(1);
}

// Performance monitoring
function measurePerformance(name, fn) {
    const start = performance.now();
    const result = fn();
    const end = performance.now();
    console.log(`⏱️ ${name} took ${(end - start).toFixed(2)}ms`);
    return result;
}

// Error boundary for chart creation
function safeChartCreation(fn, chartName) {
    try {
        return fn();
    } catch (error) {
        console.error(`Chart creation failed for ${chartName}:`, error);
        showNotification(`Failed to create ${chartName} chart`, 'error');
        return null;
    }
}