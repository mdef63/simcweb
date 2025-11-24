/**
 * Main JavaScript for SimulationCraft Web Interface
 */

class SimcWebInterface {
    constructor() {
        this.sampleData = '';
        this.slotNames = {};
        this.gearSetCounter = 0;
        this.parsedItems = [];
        this.currentTalents = "";
        this.savedLoadouts = [];
        this.bagItems = {};
        this.simulationId = null;
        this.progressInterval = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadConfig();
        this.setupTabs();
        this.setupTooltips();
        this.loadHistory();
    }

    bindEvents() {
        // Button events
        document.getElementById('loadSample')?.addEventListener('click', () => this.loadSampleData());
        document.getElementById('clearData')?.addEventListener('click', () => this.clearData());
        document.getElementById('parseItems')?.addEventListener('click', () => this.parseItems());
        document.getElementById('addGearSet')?.addEventListener('click', () => this.addGearSet());
        document.getElementById('simForm')?.addEventListener('submit', (e) => this.handleSubmit(e));
        document.getElementById('loadHistory')?.addEventListener('click', () => this.loadHistory());

        // Tab events
        document.querySelectorAll('.nav-tab').forEach(tab => {
            tab.addEventListener('click', () => this.switchTab(tab.dataset.tab));
        });

        // Real-time validation
        document.getElementById('character_data')?.addEventListener('input', () => this.validateCharacterData());
    }

    loadConfig() {
        // Load configuration from Flask template variables
        this.sampleData = window.sampleData || '';
        this.slotNames = window.slotNames || {};
    }

    setupTabs() {
        // Set first tab as active
        const firstTab = document.querySelector('.nav-tab');
        if (firstTab) {
            this.switchTab(firstTab.dataset.tab);
        }
    }

    switchTab(tabName) {
        // Hide all tab content
        document.querySelectorAll('.tab-content').forEach(content => {
            content.classList.add('hidden');
        });

        // Remove active class from all tabs
        document.querySelectorAll('.nav-tab').forEach(tab => {
            tab.classList.remove('active');
        });

        // Show selected tab content and mark as active
        document.getElementById(tabName)?.classList.remove('hidden');
        document.querySelector(`[data-tab="${tabName}"]`)?.classList.add('active');
    }

    setupTooltips() {
        // Add tooltip functionality
        document.querySelectorAll('[data-tooltip]').forEach(element => {
            const tooltip = document.createElement('div');
            tooltip.className = 'tooltiptext';
            tooltip.textContent = element.dataset.tooltip;
            element.appendChild(tooltip);
        });
    }

    loadSampleData() {
        document.getElementById('character_data').value = this.sampleData;
        this.validateCharacterData();
    }

    validateCharacterData() {
        const data = document.getElementById('character_data').value;
        const charLength = data.length;
        const maxLength = 5 * 1024 * 1024; // 5MB

        const counter = document.getElementById('charCounter');
        if (counter) {
            counter.textContent = `${charLength} / ${maxLength} characters`;
            counter.className = charLength > maxLength ? 'text-danger' : 'text-muted';
        }

        // Enable/disable parse button
        const parseBtn = document.getElementById('parseItems');
        if (parseBtn) {
            parseBtn.disabled = charLength === 0 || charLength > maxLength;
        }
    }

    clearData() {
        document.getElementById('character_data').value = '';
        document.getElementById('custom_options').value = '';
        document.getElementById('gearSetsContainer')?.classList.add('hidden');
        document.getElementById('submitBtn')?.classList.add('hidden');
        document.getElementById('gearSetsList').innerHTML = '';
        this.gearSetCounter = 0;
        this.parsedItems = [];
        this.currentTalents = "";
        this.savedLoadouts = [];
        this.bagItems = {};
        this.validateCharacterData();
    }

    async parseItems() {
        const characterData = document.getElementById('character_data').value.trim();
        if (!characterData) {
            this.showMessage('Please enter character data', 'warning');
            return;
        }

        // Show loading state
        const parseBtn = document.getElementById('parseItems');
        const originalText = parseBtn.textContent;
        parseBtn.textContent = 'Parsing...';
        parseBtn.disabled = true;

        try {
            const response = await fetch('/parse_items', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/x-www-form-urlencoded',
                },
                body: 'character_data=' + encodeURIComponent(characterData)
            });

            const data = await response.json();

            if (data.error) {
                this.showMessage('Error: ' + data.error, 'danger');
                return;
            }

            this.parsedItems = data.items;
            this.currentTalents = data.talents || "";
            this.savedLoadouts = data.loadouts || [];
            this.bagItems = data.bag_items || {};

            document.getElementById('gearSetsContainer')?.classList.remove('hidden');
            document.getElementById('submitBtn')?.classList.remove('hidden');

            // Add initial gear set
            if (this.gearSetCounter === 0) {
                this.addGearSet();
            }

            this.showMessage('Character data parsed successfully!', 'success');
        } catch (error) {
            this.showMessage('Error: ' + error.message, 'danger');
        } finally {
            parseBtn.textContent = originalText;
            parseBtn.disabled = false;
        }
    }

    addGearSet() {
        const setName = this.gearSetCounter === 0 ? 'Baseline' : `Set ${this.gearSetCounter + 1}`;
        const setId = this.gearSetCounter;

        // Create loadout options
        let loadoutOptions = '<option value="">No Saved Talents</option>';
        this.savedLoadouts.forEach((loadout, index) => {
            loadoutOptions += `<option value="${loadout.talents}">${loadout.name}</option>`;
        });

        const gearSetDiv = document.createElement('div');
        gearSetDiv.className = 'gear-set';
        gearSetDiv.id = `gearSet_${setId}`;
        gearSetDiv.innerHTML = this.generateGearSetHTML(setId, setName, loadoutOptions);

        document.getElementById('gearSetsList').appendChild(gearSetDiv);
        document.getElementById('setCount').value = ++this.gearSetCounter;

        // Initialize hidden fields
        this.updateHiddenFields(setId);
        this.updateReplacementFields(setId);

        // Add remove button for non-first sets
        if (this.gearSetCounter > 1) {
            const removeBtn = document.createElement('button');
            removeBtn.type = 'button';
            removeBtn.className = 'btn btn-danger btn-sm';
            removeBtn.textContent = 'Remove Set';
            removeBtn.onclick = () => this.removeGearSet(setId);
            document.querySelector(`#gearSet_${setId} .gear-set-header`).appendChild(removeBtn);
        }
    }

    generateGearSetHTML(setId, setName, loadoutOptions) {
        return `
            <div class="gear-set-header">
                <div class="gear-set-title">${setName}</div>
                <input type="hidden" name="set_name_${setId}" value="${setName}">
            </div>
            
            <div class="form-group">
                <label class="form-label">Talents:</label>
                ${this.savedLoadouts.length > 0 ? `
                    <select class="form-select loadout-select" onchange="simcInterface.updateTalentsFromLoadout(${setId}, this.value)">
                        ${loadoutOptions}
                    </select>
                    <div class="form-text text-muted">Or select saved talents above</div>
                ` : ''}
                <input type="text" name="talents_${setId}" class="form-control talents-input" value="${this.currentTalents}" placeholder="Enter talents string">
            </div>
            
            <div class="item-controls">
                ${this.parsedItems.map(item => this.generateItemControlHTML(setId, item)).join('')}
            </div>
        `;
    }

    generateItemControlHTML(setId, item) {
        const ilevelInfo = item.ilevel ? ` (ilevel: ${item.ilevel})` : ' (ilevel: 400)';
        const itemId = item.data.match(/id=(\d+)/)[1];
        const slot = item.slot;

        // Generate bag items dropdown for this slot
        let bagItemsOptions = '<option value="">Keep current item</option>';
        if (this.bagItems[slot] && this.bagItems[slot].length > 0) {
            this.bagItems[slot].forEach(bagItem => {
                bagItemsOptions += `<option value="${bagItem.data}">${bagItem.name} (${bagItem.ilevel})</option>`;
            });
        }

        return `
        <div class="item-control">
            <div class="item-header">
                <div class="item-name">${item.name}</div>
                <div class="item-info">ID: ${itemId}${ilevelInfo}</div>
            </div>
            
            <div class="form-group mb-10">
                <label class="form-label">Enhancement:</label>
                <select name="enhancement_${setId}_${item.slot}" class="form-select" onchange="simcInterface.updateHiddenFields(${setId})">
                    <option value="">No Enhancement</option>
                    <option value="upgrade">Upgrade (+15 ilevel)</option>
                    <option value="heroic">Heroic (+30 ilevel)</option>
                    <option value="mythic">Mythic (+35 ilevel)</option>
                    <option value="crafted">Crafted (+10 ilevel)</option>
                    <option value="timewarped">Timewarped (+10 ilevel)</option>
                    <option value="vault">Vault (+20 ilevel)</option>
                </select>
                <input type="hidden" name="enhancement_slots_${setId}" value="${item.slot}">
                <input type="hidden" name="enhancement_types_${setId}" value="">
            </div>
            
            <div class="form-group">
                <label class="form-label">Replace with bag item:</label>
                <select name="replacement_${setId}_${item.slot}" class="form-select bag-items-select" onchange="simcInterface.updateReplacementFields(${setId})">
                    ${bagItemsOptions}
                </select>
                <input type="hidden" name="item_replacements_${setId}" value="${item.slot}">
                <input type="hidden" name="item_replacement_data_${setId}" value="">
            </div>
        </div>
        `;
    }

    updateTalentsFromLoadout(setId, talents) {
        if (talents) {
            document.querySelector(`input[name="talents_${setId}"]`).value = talents;
        }
    }

    updateReplacementFields(setId) {
        // Update replacement hidden fields
        document.querySelectorAll(`select[name^="replacement_${setId}_"]`).forEach(select => {
            const slot = select.name.split('_')[2];
            // Find the corresponding hidden input
            const allReplacements = document.querySelectorAll(`input[name="item_replacement_data_${setId}"]`);
            const slotInputs = document.querySelectorAll(`input[name="item_replacements_${setId}"]`);

            for (let i = 0; i < slotInputs.length; i++) {
                if (slotInputs[i].value === slot && i < allReplacements.length) {
                    allReplacements[i].value = select.value;
                    break;
                }
            }
        });
    }

    removeGearSet(setId) {
        const gearSetDiv = document.getElementById(`gearSet_${setId}`);
        if (gearSetDiv) {
            gearSetDiv.remove();
            // Update set count
            document.getElementById('setCount').value = --this.gearSetCounter;
        }
    }

    updateHiddenFields(setId) {
        // Update enhancement hidden fields
        document.querySelectorAll(`select[name^="enhancement_${setId}_"]`).forEach(select => {
            const slot = select.name.split('_')[2];
            const hiddenType = document.querySelector(`input[name="enhancement_types_${setId}"][value="${slot}"]`);
            if (hiddenType) {
                const selectedIndex = select.selectedIndex;
                hiddenType.value = select.options[selectedIndex].value;
            }
        });

        // Update replacement fields
        this.updateReplacementFields(setId);
    }

    async handleSubmit(e) {
        e.preventDefault();

        const formData = new FormData(e.target);
        const resultDiv = document.getElementById('result');
        const submitBtn = document.getElementById('submitBtn');

        // Validate input
        if (!formData.get('character_data').trim()) {
            this.showMessage('Please enter character data', 'warning');
            return;
        }

        // Show loading state
        submitBtn.disabled = true;
        const originalText = submitBtn.textContent;
        submitBtn.textContent = 'Running Simulation...';
        resultDiv.innerHTML = this.getLoadingHTML();

        // Start progress tracking
        this.startProgressTracking();

        try {
            const response = await fetch('/simulate', {
                method: 'POST',
                body: formData
            });

            // Stop progress tracking
            this.stopProgressTracking();

            const data = await response.json();

            if (data.error) {
                resultDiv.innerHTML = this.getErrorHTML(data.error);
            } else {
                resultDiv.innerHTML = this.getResultsHTML(data);
                // Save to history
                this.saveToHistory(data, formData);
            }
        } catch (error) {
            // Stop progress tracking
            this.stopProgressTracking();
            resultDiv.innerHTML = this.getErrorHTML('Network error: ' + error.message);
        } finally {
            submitBtn.disabled = false;
            submitBtn.textContent = originalText;
        }
    }

    startProgressTracking() {
        // Clear any existing interval
        if (this.progressInterval) {
            clearInterval(this.progressInterval);
        }

        // Start new interval to update progress
        let progress = 0;
        const progressBar = document.querySelector('.progress-bar');
        const progressText = document.querySelector('.progress-text');

        if (progressBar && progressText) {
            this.progressInterval = setInterval(() => {
                progress = Math.min(progress + 2, 95); // Cap at 95% until completion
                progressBar.style.width = progress + '%';
                progressText.textContent = `Running simulation... ${progress}%`;
            }, 500);
        }
    }

    stopProgressTracking() {
        if (this.progressInterval) {
            clearInterval(this.progressInterval);
            this.progressInterval = null;

            // Set to 100% completion
            const progressBar = document.querySelector('.progress-bar');
            const progressText = document.querySelector('.progress-text');

            if (progressBar && progressText) {
                progressBar.style.width = '100%';
                progressText.textContent = 'Simulation complete!';
            }
        }
    }

    getLoadingHTML() {
        return `
        <div class="loading">
            <div class="loading-spinner"></div>
            <h3>Running Simulation</h3>
            <p>This may take several minutes. Please wait...</p>
            <div class="progress">
                <div class="progress-bar" style="width: 0%"></div>
            </div>
            <div class="progress-text">Preparing simulation...</div>
        </div>
        `;
    }

    getErrorHTML(error) {
        return `
        <div class="alert alert-danger">
            <h4>Error</h4>
            <p>${error}</p>
            <button class="btn btn-primary" onclick="simcInterface.clearResults()">Try Again</button>
        </div>
        `;
    }

    getResultsHTML(data) {
        let html = `
        <div class="results-container">
            <div class="card">
                <div class="card-header">
                    <h3>Simulation Results</h3>
                </div>
                <div class="card-body">
                    <div class="results-summary">
                        <div class="results-grid">
                            <div class="result-card">
                                <div class="result-value">${data.summary.fight_style}</div>
                                <div class="result-label">Fight Style</div>
                            </div>
                            <div class="result-card">
                                <div class="result-value">${data.summary.iterations}</div>
                                <div class="result-label">Iterations</div>
                            </div>
                            <div class="result-card">
                                <div class="result-value">${data.summary.target_error}</div>
                                <div class="result-label">Target Error</div>
                            </div>
                        </div>
                    </div>
                    
                    <h4>Comparison Results</h4>
                    <div class="table-responsive">
                        <table class="comparison-table">
                            <thead>
                                <tr>
                                    <th>Set Name</th>
                                    <th>Talents</th>
                                    <th>Average DPS</th>
                                    <th>Min DPS</th>
                                    <th>Max DPS</th>
                                    <th>Delta</th>
                                </tr>
                            </thead>
                            <tbody>
        `;

        // Sort results by DPS (highest first)
        const sortedResults = [...data.results].sort((a, b) => b.dps.mean - a.dps.mean);
        const bestDPS = sortedResults[0].dps.mean;

        sortedResults.forEach((result, index) => {
            const isWinner = index === 0;
            const delta = result.dps.mean - bestDPS;
            const deltaClass = delta >= 0 ? 'delta-positive' : 'delta-negative';
            const rowClass = isWinner ? 'winner' : '';

            // Truncate talents for display
            const truncatedTalents = result.talents ?
                (result.talents.length > 20 ? result.talents.substring(0, 20) + '...' : result.talents) :
                'N/A';

            html += `
                <tr class="${rowClass}">
                    <td>${result.set_name}</td>
                    <td title="${result.talents || 'N/A'}">${truncatedTalents}</td>
                    <td>${result.dps.mean.toLocaleString('en-US', {maximumFractionDigits: 2})}</td>
                    <td>${result.dps.min.toLocaleString('en-US', {maximumFractionDigits: 2})}</td>
                    <td>${result.dps.max.toLocaleString('en-US', {maximumFractionDigits: 2})}</td>
                    <td class="${deltaClass}">${delta >= 0 ? '+' : ''}${delta.toLocaleString('en-US', {maximumFractionDigits: 2})}</td>
                </tr>
            `;
        });

        html += `
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
        </div>
        `;

        return html;
    }

    async saveToHistory(data, formData) {
        // Extract character info from form data
        const characterData = formData.get('character_data');
        const fightStyle = formData.get('fight_style') || 'Patchwerk';
        const iterations = parseInt(formData.get('iterations') || '5000');
        const targetError = parseFloat(formData.get('target_error') || '0.2');

        // Extract character name from data (simplified)
        let characterName = 'Unknown';
        let className = 'Unknown';
        let spec = 'Unknown';

        if (characterData) {
            const lines = characterData.split('\n');
            for (const line of lines) {
                if (line.includes('=')) {
                    const [key, value] = line.split('=');
                    if (key.includes('="')) {
                        characterName = value.replace(/"/g, '');
                        break;
                    }
                }
            }
        }

        // Save to history (this would be done server-side in a real implementation)
        console.log('Would save to history:', {
            characterName,
            className,
            spec,
            fightStyle,
            iterations,
            targetError,
            results: data.results
        });
    }

    async loadHistory() {
        try {
            const response = await fetch('/history');
            const data = await response.json();

            const historyDiv = document.getElementById('history-content');
            if (historyDiv) {
                historyDiv.innerHTML = this.getHistoryHTML(data.simulations);
            }
        } catch (error) {
            console.error('Error loading history:', error);
        }
    }

    getHistoryHTML(simulations) {
        if (!simulations || simulations.length === 0) {
            return '<p class="text-muted">No simulation history found.</p>';
        }

        let html = `
        <div class="table-responsive">
            <table class="comparison-table">
                <thead>
                    <tr>
                        <th>Date</th>
                        <th>Character</th>
                        <th>Fight Style</th>
                        <th>Iterations</th>
                        <th>Best DPS</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
        `;

        simulations.forEach(sim => {
            const bestDPS = sim.results && sim.results.length > 0 ?
                Math.max(...sim.results.map(r => r.dps.mean)) : 0;

            html += `
                <tr>
                    <td>${new Date(sim.timestamp).toLocaleString()}</td>
                    <td>${sim.character_name || 'Unknown'}</td>
                    <td>${sim.fight_style}</td>
                    <td>${sim.iterations.toLocaleString()}</td>
                    <td>${bestDPS.toLocaleString('en-US', {maximumFractionDigits: 2})}</td>
                    <td>
                        <button class="btn btn-sm btn-outline" onclick="simcInterface.viewHistoryItem(${sim.id})">View</button>
                        <button class="btn btn-sm btn-danger" onclick="simcInterface.deleteHistoryItem(${sim.id})">Delete</button>
                    </td>
                </tr>
            `;
        });

        html += `
                </tbody>
            </table>
        </div>
        `;

        return html;
    }

    async viewHistoryItem(id) {
        try {
            const response = await fetch(`/history/${id}`);
            const data = await response.json();

            if (data.simulation) {
                document.getElementById('result').innerHTML = this.getResultsHTML({
                    summary: {
                        fight_style: data.simulation.fight_style,
                        iterations: data.simulation.iterations.toLocaleString(),
                        target_error: `${data.simulation.target_error * 100}%`
                    },
                    results: data.simulation.results
                });

                // Switch to results tab
                this.switchTab('results-tab');
            }
        } catch (error) {
            this.showMessage('Error loading history item: ' + error.message, 'danger');
        }
    }

    async deleteHistoryItem(id) {
        if (confirm('Are you sure you want to delete this simulation?')) {
            try {
                const response = await fetch(`/history/${id}`, {
                    method: 'DELETE'
                });

                if (response.ok) {
                    this.showMessage('Simulation deleted successfully', 'success');
                    this.loadHistory();
                } else {
                    this.showMessage('Error deleting simulation', 'danger');
                }
            } catch (error) {
                this.showMessage('Error deleting simulation: ' + error.message, 'danger');
            }
        }
    }

    showMessage(message, type = 'info') {
        // Remove existing alerts
        document.querySelectorAll('.alert').forEach(alert => alert.remove());

        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type}`;
        alertDiv.innerHTML = `<p>${message}</p>`;

        const form = document.getElementById('simForm');
        form.parentNode.insertBefore(alertDiv, form);

        // Auto-remove after 5 seconds
        setTimeout(() => {
            if (alertDiv.parentNode) {
                alertDiv.remove();
            }
        }, 5000);
    }

    clearResults() {
        document.getElementById('result').innerHTML = '';
    }
}

// Initialize the interface when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.simcInterface = new SimcWebInterface();
});
