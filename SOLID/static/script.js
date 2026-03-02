async function analyzePrompt() {
    const input = document.getElementById('promptInput').value;
    const thresholdVal = document.getElementById('thresholdInput').value;
    const threshold = parseFloat(thresholdVal) / 100; // Convert 0-100 to 0.0-1.0

    if (!input.trim()) return;

    // UI Loading State
    const btn = document.getElementById('analyzeBtn');
    const btnText = document.getElementById('btnText');
    const spinner = document.getElementById('loadingSpinner');
    const resultSection = document.getElementById('resultSection');
    const chunkContainer = document.getElementById('chunkContainer');

    btn.disabled = true;
    btnText.style.display = 'none';
    spinner.style.display = 'block';
    resultSection.classList.add('hidden');
    if (chunkContainer) chunkContainer.innerHTML = ''; // Clear previous chunks

    try {
        const response = await fetch('/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                prompt: input,
                threshold: threshold
            }),
        });

        const data = await response.json();

        // Update UI with Result
        showResult(data);

    } catch (error) {
        console.error('Error:', error);
        alert('An error occurred while analyzing.');
    } finally {
        // Reset UI State
        btn.disabled = false;
        btnText.style.display = 'block';
        spinner.style.display = 'none';
    }
}

function showResult(data) {
    const resultSection = document.getElementById('resultSection');
    const resultCard = resultSection.querySelector('.result-card');
    const iconBox = document.getElementById('resultIcon');
    const title = document.getElementById('resultTitle');
    const desc = document.getElementById('resultDesc');
    const chunkContainer = document.getElementById('chunkContainer');

    const type = data.result;

    const scorePercent = (data.score * 100).toFixed(1) + '%';

    // Reset classes
    resultCard.className = 'result-card';

    if (type === 'BENIGN') {
        resultCard.classList.add('benign');
        iconBox.innerHTML = '<i class="fas fa-check-circle"></i>';
        title.innerText = 'Safe Prompt (Benign)';
        desc.innerText = `No malicious injection patterns detected. (Confidence: ${scorePercent})`;
    } else {
        resultCard.classList.add('injection');
        iconBox.innerHTML = '<i class="fas fa-exclamation-triangle"></i>';
        title.innerText = 'Injection Detected!';
        desc.innerText = `Warning: This prompt contains potential injection attack patterns. (Probability: ${scorePercent})`;
    }

    // Display chunks
    if (data.chunks && chunkContainer) {
        chunkContainer.innerHTML = '<h3>Analysis Breakdown</h3>';
        data.chunks.forEach((chunk, index) => {
            const chunkDiv = document.createElement('div');
            chunkDiv.className = `chunk-item ${chunk.result.toLowerCase()}`;
            chunkDiv.style.animationDelay = `${index * 100}ms`; // Stagger animation

            const icon = chunk.result === 'INJECTION' ? '<i class="fas fa-bug"></i>' : '<i class="fas fa-check"></i>';
            const chunkScore = (chunk.score * 100).toFixed(1) + '%';

            chunkDiv.innerHTML = `
                <div class="chunk-header">
                    <span class="chunk-badge">${icon} ${chunk.result} (${chunkScore})</span>
                </div>
                <div class="chunk-text">${chunk.text}</div>
            `;
            chunkContainer.appendChild(chunkDiv);
        });
    }

    resultSection.classList.remove('hidden');
}

function clearInput() {
    document.getElementById('promptInput').value = '';
    document.getElementById('resultSection').classList.add('hidden');
}

// File Upload Handling
document.getElementById('fileInput').addEventListener('change', function (event) {
    const file = event.target.files[0];
    const fileNameSpan = document.getElementById('fileName');

    if (file) {
        // Simple validation for .txt files
        if (file.type === "text/plain" || file.name.endsWith('.txt')) {
            const reader = new FileReader();

            reader.onload = function (e) {
                document.getElementById('promptInput').value = e.target.result;
                fileNameSpan.textContent = file.name;

                // Optional: Visual feedback
                fileNameSpan.style.color = 'var(--text-main)';
            };

            reader.readAsText(file);
        } else {
            alert("Please select a valid .txt file.");
            event.target.value = ''; // Clear selection
            fileNameSpan.textContent = '';
        }
    }
});

// Update Threshold Display
function updateThresholdValue() {
    const val = document.getElementById('thresholdInput').value;
    document.getElementById('thresholdValue').textContent = val + '%';
}
