// File Upload Logic
const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');

if (dropZone) {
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
        if (e.dataTransfer.files.length) {
            handleUpload(e.dataTransfer.files[0]);
        }
    });

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length) {
            handleUpload(e.target.files[0]);
        }
    });
}

function handleUpload(file) {
    const formData = new FormData();
    formData.append('file', file);

    document.getElementById('upload-progress').style.display = 'block';
    document.getElementById('drop-zone').style.display = 'none';
    
    // Simulate progress
    let width = 0;
    const interval = setInterval(() => {
        if (width >= 90) clearInterval(interval);
        width += 5;
        document.getElementById('progress-bar').style.width = width + '%';
    }, 100);

    fetch('/predict', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        clearInterval(interval);
        document.getElementById('progress-bar').style.width = '100%';
        
        setTimeout(() => {
            document.getElementById('upload-progress').style.display = 'none';
            document.getElementById('result-card').style.display = 'block';
            
            const predText = document.getElementById('prediction-text');
            predText.textContent = data.prediction;
            
            // Color coding
            if (data.prediction === 'Normal') predText.style.color = '#4ade80'; // Green
            else predText.style.color = '#f87171'; // Red
            
            document.getElementById('confidence-text').textContent = data.confidence;
            document.getElementById('filename-text').textContent = data.filename;
        }, 500);
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Upload failed');
        location.reload();
    });
}

// Live Monitor Logic
let isLive = false;
let animationId;
const canvas = document.getElementById('signalChart');
let ctx;
let dataPoints = [];
const maxPoints = 200;

if (canvas) {
    ctx = canvas.getContext('2d');
    resizeCanvas();
    window.addEventListener('resize', resizeCanvas);
}

function resizeCanvas() {
    if (!canvas) return;
    canvas.width = canvas.parentElement.clientWidth;
    canvas.height = canvas.parentElement.clientHeight;
}

function toggleLive() {
    isLive = !isLive;
    const btn = document.getElementById('toggle-btn');
    const status = document.getElementById('connection-status');
    
    if (isLive) {
        btn.textContent = 'Stop Monitoring';
        btn.style.background = 'var(--surface)';
        btn.style.border = '1px solid var(--accent)';
        status.textContent = 'Connected - Receiving Data';
        status.style.color = '#4ade80';
        animate();
        startPredictionLoop();
    } else {
        btn.textContent = 'Start Monitoring';
        btn.style.background = '';
        btn.style.border = 'none';
        status.textContent = 'Disconnected';
        status.style.color = 'var(--secondary)';
        cancelAnimationFrame(animationId);
        stopPredictionLoop();
    }
}

function animate() {
    if (!isLive) return;
    
    // Generate mock data
    const point = Math.sin(Date.now() / 100) * 50 + Math.random() * 20 + canvas.height / 2;
    dataPoints.push(point);
    if (dataPoints.length > maxPoints) dataPoints.shift();
    
    // Draw
    ctx.fillStyle = 'rgba(0, 0, 0, 0.1)';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    
    ctx.beginPath();
    ctx.strokeStyle = '#6366f1';
    ctx.lineWidth = 2;
    
    for (let i = 0; i < dataPoints.length; i++) {
        const x = (i / maxPoints) * canvas.width;
        const y = dataPoints[i];
        if (i === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
    }
    
    ctx.stroke();
    animationId = requestAnimationFrame(animate);
}

let predInterval;
function startPredictionLoop() {
    predInterval = setInterval(() => {
        const conditions = ['Normal', 'ADHD', 'Seizure', 'Anxiety'];
        const pred = conditions[Math.floor(Math.random() * conditions.length)];
        const el = document.getElementById('live-prediction');
        el.textContent = pred;
        
        if (pred === 'Normal') el.style.background = 'rgba(74, 222, 128, 0.2)';
        else el.style.background = 'rgba(248, 113, 113, 0.2)';
    }, 2000);
}

function stopPredictionLoop() {
    clearInterval(predInterval);
    document.getElementById('live-prediction').textContent = 'Waiting for signal...';
    document.getElementById('live-prediction').style.background = 'rgba(255, 255, 255, 0.1)';
}
