// Admin Dashboard JavaScript
let isAuthenticated = false;
let adminKey = null;

// Initialize
document.addEventListener('DOMContentLoaded', function() {
    setupEventListeners();
    updateLastUpdated();
});

// Setup event listeners
function setupEventListeners() {
    document.getElementById('authenticateBtn').addEventListener('click', authenticate);
    document.getElementById('adminKey').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') authenticate();
    });
    document.getElementById('refreshBtn').addEventListener('click', loadAllData);
    document.getElementById('exportBtn').addEventListener('click', exportData);
    document.getElementById('backBtn').addEventListener('click', function() {
        window.location.href = '/';
    });
}

// Authenticate admin
async function authenticate() {
    const keyInput = document.getElementById('adminKey').value;
    const statusElement = document.getElementById('authStatus');
    
    if (!keyInput) {
        statusElement.textContent = 'Please enter admin key';
        statusElement.className = 'auth-status error';
        return;
    }
    
    try {
        // Test authentication with a simple API call
        const response = await fetch(`/admin/dashboard/overview?admin_key=${encodeURIComponent(keyInput)}`);
        
        if (response.status === 403) {
            statusElement.textContent = '❌ Invalid admin key';
            statusElement.className = 'auth-status error';
            isAuthenticated = false;
        } else if (response.ok) {
            adminKey = keyInput;
            isAuthenticated = true;
            statusElement.textContent = '✅ Authenticated';
            statusElement.className = 'auth-status authenticated';
            
            // Load all data after authentication
            loadAllData();
        } else {
            statusElement.textContent = '⚠️ Error checking credentials';
            statusElement.className = 'auth-status error';
        }
    } catch (error) {
        statusElement.textContent = '⚠️ Connection error';
        statusElement.className = 'auth-status error';
        console.error('Authentication error:', error);
    }
}

// Load all dashboard data
async function loadAllData() {
    if (!isAuthenticated || !adminKey) {
        alert('Please authenticate first');
        return;
    }
    
    await Promise.all([
        loadOverview(),
        loadActivityStats(),
        loadPopularActivities(),
        loadParticipationStats()
    ]);
    
    updateLastUpdated();
}

// Load overview data
async function loadOverview() {
    try {
        const response = await fetch(`/admin/dashboard/overview?admin_key=${encodeURIComponent(adminKey)}`);
        const data = await response.json();
        
        const container = document.getElementById('overviewCards');
        container.innerHTML = `
            <div class="card">
                <div class="card-label">Total Activities</div>
                <div class="card-value">${data.total_activities}</div>
            </div>
            <div class="card">
                <div class="card-label">Unique Students</div>
                <div class="card-value">${data.total_unique_students}</div>
            </div>
            <div class="card">
                <div class="card-label">Total Registrations</div>
                <div class="card-value">${data.total_registrations}</div>
            </div>
            <div class="card">
                <div class="card-label">Avg per Activity</div>
                <div class="card-value">${data.average_participants_per_activity}</div>
            </div>
        `;
    } catch (error) {
        console.error('Error loading overview:', error);
        document.getElementById('overviewCards').innerHTML = '<div class="card"><p>Error loading data</p></div>';
    }
}

// Load activity statistics
async function loadActivityStats() {
    try {
        const response = await fetch(`/admin/dashboard/activity-stats?admin_key=${encodeURIComponent(adminKey)}`);
        const data = await response.json();
        
        const tbody = document.getElementById('activityTableBody');
        tbody.innerHTML = '';
        
        data.activities.forEach(activity => {
            const occupancyClass = 
                activity.occupancy_percentage >= 80 ? 'occupancy-high' :
                activity.occupancy_percentage >= 50 ? 'occupancy-medium' :
                'occupancy-low';
            
            const row = document.createElement('tr');
            row.innerHTML = `
                <td><strong>${activity.name}</strong></td>
                <td>${activity.current_participants}</td>
                <td>${activity.max_capacity}</td>
                <td>${activity.available_slots}</td>
                <td class="${occupancyClass}">${activity.occupancy_percentage}%</td>
                <td><small>${activity.schedule}</small></td>
            `;
            tbody.appendChild(row);
        });
    } catch (error) {
        console.error('Error loading activity stats:', error);
        document.getElementById('activityTableBody').innerHTML = '<tr><td colspan="6">Error loading activity statistics</td></tr>';
    }
}

// Load popular activities
async function loadPopularActivities() {
    try {
        const response = await fetch(`/admin/dashboard/popular-activities?admin_key=${encodeURIComponent(adminKey)}&limit=5`);
        const data = await response.json();
        
        const chart = document.getElementById('popularActivitiesChart');
        
        if (data.top_activities.length === 0) {
            chart.innerHTML = '<p>No activities data available</p>';
            return;
        }
        
        // Find max value for scaling
        const maxParticipants = Math.max(...data.top_activities.map(a => a.participants)) || 1;
        
        // Create bar chart
        let chartHTML = '';
        data.top_activities.forEach(activity => {
            const percentage = (activity.participants / maxParticipants) * 100;
            chartHTML += `
                <div class="bar-item" title="${activity.name}: ${activity.participants} students">
                    <div class="bar" style="height: ${Math.max(percentage, 20)}%;"></div>
                    <div class="bar-value">${activity.participants}</div>
                    <div class="bar-label">${activity.name}</div>
                </div>
            `;
        });
        
        chart.innerHTML = chartHTML;
    } catch (error) {
        console.error('Error loading popular activities:', error);
        document.getElementById('popularActivitiesChart').innerHTML = '<p>Error loading chart data</p>';
    }
}

// Load participation statistics
async function loadParticipationStats() {
    try {
        const response = await fetch(`/admin/dashboard/student-participation?admin_key=${encodeURIComponent(adminKey)}`);
        const data = await response.json();
        
        const container = document.getElementById('participationStats');
        container.innerHTML = `
            <div class="stat-box">
                <div class="stat-label">Total Students</div>
                <div class="stat-value">${data.total_unique_students}</div>
            </div>
            <div class="stat-box" style="background: linear-gradient(135deg, #f39c12, #e67e22);">
                <div class="stat-label">Avg Activities/Student</div>
                <div class="stat-value">${data.average_activities_per_student}</div>
            </div>
            <div class="stat-box" style="background: linear-gradient(135deg, #e74c3c, #c0392b);">
                <div class="stat-label">Total Participation</div>
                <div class="stat-value">${data.total_unique_students > 0 ? (data.average_activities_per_student * data.total_unique_students).toFixed(0) : 0}</div>
            </div>
        `;
        
        // Create distribution chart
        const chart = document.getElementById('distributionChart');
        if (data.distribution.length === 0) {
            chart.innerHTML = '<p>No distribution data available</p>';
            return;
        }
        
        const maxCount = Math.max(...data.distribution.map(d => d.student_count)) || 1;
        
        let chartHTML = '';
        data.distribution.forEach(dist => {
            const percentage = (dist.student_count / maxCount) * 100;
            chartHTML += `
                <div class="bar-item" title="${dist.activity_count} activities: ${dist.student_count} students">
                    <div class="bar" style="height: ${Math.max(percentage, 20)}%;"></div>
                    <div class="bar-value">${dist.student_count}</div>
                    <div class="bar-label">${dist.activity_count} activity${dist.activity_count !== 1 ? 'ies' : ''}</div>
                </div>
            `;
        });
        
        chart.innerHTML = chartHTML;
    } catch (error) {
        console.error('Error loading participation stats:', error);
        document.getElementById('participationStats').innerHTML = '<p>Error loading participation data</p>';
    }
}

// Export data
async function exportData() {
    if (!isAuthenticated || !adminKey) {
        alert('Please authenticate first');
        return;
    }
    
    try {
        const response = await fetch(`/admin/dashboard/export?admin_key=${encodeURIComponent(adminKey)}`);
        const data = await response.json();
        
        // Create JSON file for download
        const dataStr = JSON.stringify(data, null, 2);
        const dataBlob = new Blob([dataStr], { type: 'application/json' });
        const url = URL.createObjectURL(dataBlob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `dashboard_export_${new Date().toISOString().split('T')[0]}.json`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        URL.revokeObjectURL(url);
        
        alert('Data exported successfully!');
    } catch (error) {
        console.error('Error exporting data:', error);
        alert('Error exporting data');
    }
}

// Update last updated time
function updateLastUpdated() {
    const now = new Date();
    const timeString = now.toLocaleString();
    document.getElementById('lastUpdated').textContent = timeString;
}
