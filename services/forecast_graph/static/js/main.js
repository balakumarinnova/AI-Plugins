// Main JavaScript for Forecast Visualization Plugin

class ForecastApp {
    constructor() {
        this.apiBase = '';
        this.currentFilters = {};
        this.init();
    }

    async init() {
        // Load initial data
        await this.loadStats();
        await this.loadParts();
        await this.loadChart();

        // Setup event listeners
        this.setupEventListeners();
    }

    setupEventListeners() {
        document.getElementById('updateBtn').addEventListener('click', () => this.loadChart());
        document.getElementById('resetBtn').addEventListener('click', () => this.resetFilters());

        // Auto-update on part selection
        document.getElementById('partSelect').addEventListener('change', () => this.loadChart());
    }

    async loadStats() {
        try {
            const response = await fetch('/api/stats');
            const data = await response.json();

            if (data.success) {
                const stats = data.stats;
                document.getElementById('totalRecords').textContent = stats.total_records.toLocaleString();
                document.getElementById('uniqueParts').textContent = stats.unique_parts.toLocaleString();

                if (stats.date_range && stats.date_range.length === 2) {
                    document.getElementById('dateRange').textContent =
                        `${stats.date_range[0]} to ${stats.date_range[1]}`;

                    // Set default date inputs
                    document.getElementById('startDate').value = stats.date_range[0];
                    document.getElementById('endDate').value = stats.date_range[1];
                }
            }
        } catch (error) {
            console.error('Error loading stats:', error);
        }
    }

    async loadParts() {
        try {
            const response = await fetch('/api/parts');
            const data = await response.json();

            if (data.success) {
                const select = document.getElementById('partSelect');
                data.parts.forEach(part => {
                    const option = document.createElement('option');
                    option.value = part;
                    option.textContent = part;
                    select.appendChild(option);
                });
            }
        } catch (error) {
            console.error('Error loading parts:', error);
        }
    }

    async loadChart() {
        const loadingEl = document.getElementById('chartLoading');
        const contentEl = document.getElementById('chartContent');

        // Show loading
        loadingEl.style.display = 'flex';
        contentEl.style.display = 'none';

        try {
            // Get filter values
            const partNumber = document.getElementById('partSelect').value;
            const startDate = document.getElementById('startDate').value;
            const endDate = document.getElementById('endDate').value;

            // Build query string
            const params = new URLSearchParams();
            if (partNumber) params.append('part_number', partNumber);
            if (startDate) params.append('start_date', startDate);
            if (endDate) params.append('end_date', endDate);
            params.append('format', 'html');

            // Fetch chart
            const response = await fetch(`/api/forecast?${params.toString()}`);
            const html = await response.text();

            // Display chart
            contentEl.innerHTML = html;
            contentEl.style.display = 'block';
            loadingEl.style.display = 'none';

            // Add smooth fade-in animation
            contentEl.style.opacity = '0';
            setTimeout(() => {
                contentEl.style.transition = 'opacity 0.5s ease';
                contentEl.style.opacity = '1';
            }, 50);

        } catch (error) {
            console.error('Error loading chart:', error);
            contentEl.innerHTML = `
                <div style="text-align: center; padding: 60px; color: #ef4444;">
                    <h3 style="margin-bottom: 10px;">⚠️ Error Loading Chart</h3>
                    <p style="color: #cbd5e1;">${error.message}</p>
                </div>
            `;
            contentEl.style.display = 'block';
            loadingEl.style.display = 'none';
        }
    }

    resetFilters() {
        document.getElementById('partSelect').value = '';

        // Reset to full date range
        this.loadStats().then(() => {
            this.loadChart();
        });
    }
}

// Initialize app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new ForecastApp();
});
