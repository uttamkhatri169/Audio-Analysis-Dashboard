document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const browseBtn = document.getElementById('browse-btn');
    const fileNameDisplay = document.getElementById('file-name');
    const analyzeBtn = document.getElementById('analyze-btn');
    const resultsSection = document.getElementById('results-section');
    const loadingSpinner = document.getElementById('loading-spinner');
    const analyticsDashboard = document.getElementById('analytics-dashboard');

    let currentFile = null;

    // --- Drag & Drop Handlers ---
    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        if (e.dataTransfer.files.length > 0) {
            handleFileSelect(e.dataTransfer.files[0]);
        }
    });

    // --- Click Handlers ---
    browseBtn.addEventListener('click', () => {
        fileInput.click();
    });

    fileInput.addEventListener('change', () => {
        if (fileInput.files.length > 0) {
            handleFileSelect(fileInput.files[0]);
        }
    });

    function handleFileSelect(file) {
        if (!file.type.match('audio.*')) {
            alert("Please upload an audio file (MP3, WAV, etc.)");
            return;
        }
        currentFile = file;
        fileNameDisplay.textContent = `Selected: ${file.name}`;
        analyzeBtn.disabled = false;
        
        // Reset UI
        resultsSection.classList.add('hidden');
        analyticsDashboard.classList.add('hidden');
    }

    // --- UI Elements ---
    const mainLayout = document.getElementById('main-layout');
    const backNav = document.getElementById('back-nav');
    const backBtn = document.getElementById('back-btn');
    const loadingStatus = document.getElementById('loading-status');
    const resultsContainer = document.getElementById('results-container');
    const uploadContainer = document.getElementById('upload-container');

    // --- Analyze Handler ---
    analyzeBtn.addEventListener('click', async () => {
        if (!currentFile) return;

        // 1. Switch to Sidebar Layout
        document.body.classList.add('view-active');
        mainLayout.classList.add('active-view');
        
        analyzeBtn.disabled = true;
        // loadingSpinner removed, using sidebar loader
        loadingStatus.classList.remove('hidden');
        
        // Hide results initially (fade in later)
        resultsContainer.classList.remove('hidden'); 
        analyticsDashboard.classList.add('hidden'); // Content hidden inside container until ready

        backNav.classList.remove('hidden');

        try {
            // Upload & Poll logic...
            const formData = new FormData();
            formData.append('audio', currentFile);
            
            const uploadResponse = await fetch('/upload', { method: 'POST', body: formData });
            if (!uploadResponse.ok) throw new Error('Upload failed');
            const uploadResult = await uploadResponse.json();
            
            await pollForResults(uploadResult.filename);

        } catch (err) {
            console.error(err);
            alert("Error: " + err.message);
            resetLayout();
        }
    });

    // --- Back Button Handler ---
    backBtn.addEventListener('click', () => {
        resetLayout();
    });

    function resetLayout() {
        document.body.classList.remove('view-active');
        mainLayout.classList.remove('active-view');
        backNav.classList.add('hidden');
        loadingStatus.classList.add('hidden');
        resultsContainer.classList.add('hidden');
        analyzeBtn.disabled = false;
        
        // Allow re-upload
        currentFile = null;
        fileNameDisplay.textContent = '';
        fileInput.value = '';
    }

    async function pollForResults(filename) {
        let attempts = 0;
        const maxAttempts = 30; 
        
        while (attempts < maxAttempts) {
            try {
                const response = await fetch(`/analyze/${filename}`);
                if (response.status === 200) {
                    const data = await response.json();
                    if (data.error) throw new Error(data.error);
                    
                    displayAnalytics(data);
                    loadingStatus.classList.add('hidden'); // Hide sidebar loader
                    return;
                } else if (response.status === 202) {
                    // processing...
                } else {
                    throw new Error(`Status ${response.status}`);
                }
            } catch (e) {
                console.error(e);
            }
            attempts++;
            await new Promise(r => setTimeout(r, 2000));
        }
        throw new Error("Timeout");
    }

    function displayAnalytics(data) {
        analyticsDashboard.classList.remove('hidden');
        analyticsDashboard.classList.add('fade-in'); 
        
        // --- Populating Data (Same as before) ---
        
        // Left Panel
        const score = data.sentiment_score;
        document.getElementById('sentiment-score').textContent = score.toFixed(2);
        const labelEl = document.getElementById('sentiment-label');
        labelEl.textContent = data.sentiment_label;
        
        let color = '#eab308'; 
        if (score > 0.3) color = '#4ade80'; 
        if (score < -0.3) color = '#f87171'; 
        labelEl.style.color = color;
        
        const ring = document.getElementById('score-ring');
        ring.style.stroke = color;
        const normalized = (score + 1) / 2; 
        const circumference = 2 * Math.PI * 70;
        const offset = circumference - (normalized * circumference);
        ring.style.strokeDasharray = `${circumference} ${circumference}`;
        ring.style.strokeDashoffset = circumference; 
        setTimeout(() => ring.style.strokeDashoffset = offset, 100);

        const topicsContainer = document.getElementById('topics-container');
        topicsContainer.innerHTML = '';
        if (data.key_topics) {
            data.key_topics.forEach(t => {
                const d = document.createElement('div');
                d.className = 'tag'; 
                d.textContent = t; 
                topicsContainer.appendChild(d);
            });
        }

        // Right Panel
        document.getElementById('call-duration').textContent = data.call_duration_seconds ? `${data.call_duration_seconds} sec` : '--';
        document.getElementById('word-count').textContent = data.word_count ? `${data.word_count} words` : '--';
        
        const summaryEl = document.getElementById('call-summary');
        summaryEl.textContent = data.summary || "No summary available.";
    }

});
