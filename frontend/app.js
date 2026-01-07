/**
 * AETHER Frontend Application Logic
 * Handles form submission, API communication, and UI updates
 */

class AETHERApp {
    constructor() {
        this.apiBase = window.location.origin;
        this.currentJobId = null;
        this.pollInterval = null;

        this.initializeElements();
        this.attachEventListeners();
    }

    initializeElements() {
        // Form elements
        this.form = document.getElementById('reportForm');
        this.topicInput = document.getElementById('topicInput');
        this.generateBtn = document.getElementById('generateBtn');

        // Sections
        this.progressSection = document.getElementById('progressSection');
        this.resultsSection = document.getElementById('resultsSection');
        this.errorSection = document.getElementById('errorSection');

        // Progress elements
        this.progressFill = document.getElementById('progressFill');
        this.progressText = document.getElementById('progressText');
        this.progressStatus = document.getElementById('progressStatus');
        this.stages = {
            1: document.getElementById('stage-1'),
            2: document.getElementById('stage-2'),
            3: document.getElementById('stage-3')
        };

        // Results elements
        this.resultsMessage = document.getElementById('resultsMessage');
        this.downloadBtn = document.getElementById('downloadBtn');
        this.reportMetadata = document.getElementById('reportMetadata');
        this.newReportBtn = document.getElementById('newReportBtn');

        // Error elements
        this.errorMessage = document.getElementById('errorMessage');
        this.retryBtn = document.getElementById('retryBtn');
    }

    attachEventListeners() {
        this.form.addEventListener('submit', (e) => this.handleSubmit(e));
        this.newReportBtn.addEventListener('click', () => this.resetForm());
        this.retryBtn.addEventListener('click', () => this.resetForm());
    }

    async handleSubmit(event) {
        event.preventDefault();

        const topic = this.topicInput.value.trim();

        if (!topic || topic.length < 3) {
            this.showError('Please enter a valid topic (at least 3 characters)');
            return;
        }

        // Hide all sections
        this.hideAllSections();

        // Show progress
        this.progressSection.style.display = 'block';
        this.updateProgress(0, 'Submitting request...');

        try {
            // Call API to start generation
            const response = await fetch(`${this.apiBase}/api/generate`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ topic })
            });

            if (!response.ok) {
                throw new Error(`API error: ${response.status}`);
            }

            const data = await response.json();
            this.currentJobId = data.job_id;

            // Start polling for status
            this.startPolling();

        } catch (error) {
            console.error('Generation error:', error);
            this.showError(`Failed to start generation: ${error.message}`);
        }
    }

    startPolling() {
        // Poll every 2 seconds
        this.pollInterval = setInterval(() => {
            this.checkStatus();
        }, 2000);

        // Check immediately
        this.checkStatus();
    }

    stopPolling() {
        if (this.pollInterval) {
            clearInterval(this.pollInterval);
            this.pollInterval = null;
        }
    }

    async checkStatus() {
        if (!this.currentJobId) return;

        try {
            const response = await fetch(`${this.apiBase}/api/status/${this.currentJobId}`);

            if (!response.ok) {
                throw new Error(`Status check failed: ${response.status}`);
            }

            const status = await response.json();

            // Update UI based on status
            this.updateProgress(status.progress, status.message);

            // Update stage indicators
            this.updateStages(status.status, status.progress);

            // Check if completed or failed
            if (status.status === 'completed') {
                this.stopPolling();
                this.showResults(status);
            } else if (status.status === 'failed') {
                this.stopPolling();
                this.showError(status.error || 'Generation failed');
            }

        } catch (error) {
            console.error('Status check error:', error);
            // Don't stop polling on network errors, might be temporary
        }
    }

    updateProgress(progress, message) {
        this.progressFill.style.width = `${progress}%`;
        this.progressText.textContent = `${progress}%`;
        this.progressStatus.textContent = message;
    }

    updateStages(status, progress) {
        // Clear all active states
        Object.values(this.stages).forEach(stage => {
            stage.classList.remove('active');
        });

        // Activate stages based on progress
        if (progress >= 10 && progress < 85) {
            this.stages[1].classList.add('active');
        }

        if (progress >= 85 && progress < 95) {
            this.stages[2].classList.add('active');
        }

        if (progress >= 95) {
            this.stages[3].classList.add('active');
        }
    }

    showResults(status) {
        this.hideAllSections();
        this.resultsSection.style.display = 'block';

        // Set download URL
        if (status.pdf_url) {
            this.downloadBtn.href = `${this.apiBase}${status.pdf_url}`;

            // Extract filename for download attribute
            const filename = status.pdf_url.split('/').pop();
            this.downloadBtn.download = filename;
        }

        // Update message
        this.resultsMessage.textContent = status.message || 'Your expert analysis is ready!';

        // Show metadata (if available)
        // In future versions, could show word count, sections, etc.
    }

    showError(message) {
        this.hideAllSections();
        this.errorSection.style.display = 'block';
        this.errorMessage.textContent = message;
    }

    hideAllSections() {
        this.progressSection.style.display = 'none';
        this.resultsSection.style.display = 'none';
        this.errorSection.style.display = 'none';
    }

    resetForm() {
        this.hideAllSections();
        this.topicInput.value = '';
        this.topicInput.focus();
        this.currentJobId = null;
        this.stopPolling();
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.aetherApp = new AETHERApp();

    // Add some delightful micro-interactions
    const heroTitle = document.querySelector('.hero-title');
    if (heroTitle) {
        heroTitle.addEventListener('mouseenter', function () {
            this.style.transform = 'scale(1.02)';
        });

        heroTitle.addEventListener('mouseleave', function () {
            this.style.transform = 'scale(1)';
        });
    }
});
