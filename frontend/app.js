/**
 * ISL Translator Frontend - Main Application Logic
 * 
 * Real-time multi-modal landmark extraction and translation
 * 
 * Architecture:
 * 1. Webcam Capture: WebRTC (getUserMedia)
 * 2. Landmark Detection: MediaPipe Hands + Face Mesh
 * 3. Feature Normalization: Normalize to [0, 1] range
 * 4. Backend Communication: WebSocket for real-time streaming
 * 5. UI Update: Display predictions and translation
 */

// ========================================================================
// GLOBAL STATE
// ========================================================================

const state = {
    isRunning: false,
    frameCount: 0,
    startTime: null,
    ws: null,
    wsReconnectTimer: null,
    wsConnected: false,
    lastPrediction: null,
    handDetector: null,
    faceDetector: null,
    videoReady: false,
    mediaStream: null,
    wsReconnectAttempts: 0,
    lastSpokenTranslation: '',
    lastSpeechTime: 0,
    lastFrameTime: 0,  // For FPS throttling
    guideTargetWord: 'HELLO',
    captureWindowMs: 60000,
    captureStabilityMs: 1200,
    captureTimerId: null,
    captureActive: false,
    captureRecords: [],
    captureStartTime: null,
    lastCapturedSignature: '',
    pendingCaptureSignature: '',
    pendingCaptureStartMs: 0,
    pendingCapturePrediction: null,
    
    // MediaPipe models
    models: {
        hand: null,
        face: null
    }
};

// DOM Elements - Initialize safely
function getDOMElements() {
    const elements = {
        video: document.getElementById('video'),
        overlay: document.getElementById('overlay'),
        loading: document.getElementById('loading'),
        status: document.getElementById('status'),
        statusText: document.getElementById('status-text'),
        
        // Buttons
        startBtn: document.getElementById('start-btn'),
        stopBtn: document.getElementById('stop-btn'),
        resetBtn: document.getElementById('reset-btn'),
        savePdfBtn: document.getElementById('save-pdf-btn'),

        // Guide mode
        guideWordSelect: document.getElementById('guide-word-select'),
        guideDescription: document.getElementById('guide-description'),
        guideMatchStatus: document.getElementById('guide-match-status'),
        
        // Output displays
        translation: document.getElementById('translation'),
        gesture: document.getElementById('gesture'),
        sentiment: document.getElementById('sentiment'),
        sentenceType: document.getElementById('sentence-type'),
        confidence: document.getElementById('confidence'),
        confidenceLabel: document.getElementById('confidence-label'),
        
        // Statistics
        frameCount: document.getElementById('frame-count'),
        inferenceTime: document.getElementById('inference-time'),
        handLandmarksCount: document.getElementById('hand-landmarks-count'),
        faceLandmarksCount: document.getElementById('face-landmarks-count')
    };
    
    // Verify critical elements exist
    const critical = ['video', 'overlay', 'status', 'statusText'];
    for (const elem of critical) {
        if (!elements[elem]) {
            console.error(`❌ Missing critical DOM element: ${elem}`);
        }
    }
    
    return elements;
}

let elements = null;

// Configuration
const config = {
    BACKEND_URL: 'http://localhost:8000',
    WS_URL: 'ws://localhost:8000/ws',
    VIDEO_WIDTH: 640,
    VIDEO_HEIGHT: 480,
    FPS: 15,
    ENABLE_FACE: true,
    ENABLE_VOICE_OUTPUT: false,
    VOICE_MIN_INTERVAL_MS: 1200,
    HAND_LANDMARKS_DIM: 63,  // 21 joints × 3 (x, y, z)
    FACE_LANDMARKS_DIM: 60   // 20 regions × 3 (x, y, z)
};

const mediapipeSources = {
    wasmRoots: [
        './assets/mediapipe/wasm',
        'https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision/wasm',
        'https://cdn.jsdelivr.net/npm/@mediapipe/tasks-vision@latest/wasm'
    ],
    handModelUrls: [
        './assets/mediapipe/models/hand_landmarker.task',
        'https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task'
    ],
    faceModelUrls: [
        './assets/mediapipe/models/face_landmarker.task',
        'https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task'
    ]
};

const signGuide = {
    HELLO: 'Open hand near forehead, then wave outward.',
    YES: 'Hold a fist and move it up and down once.',
    NO: 'Pinch index and middle finger toward the thumb.',
    BYE: 'Open hand, then wave side to side to say goodbye.',
    GOOD: 'Touch chin with fingertips and move the hand forward.',
    BAD: 'Move the hand downward from the chin with palm turning out.'
};

// ========================================================================
// INITIALIZATION
// ========================================================================

/**
 * Initialize application on page load
 */
async function initializeApp() {
    console.log('🚀 Initializing ISL Translator...');
    
    try {
        // Initialize DOM elements
        elements = getDOMElements();
        
        // Show loading state
        updateStatus('loading', 'Loading MediaPipe models...');
        
        // Initialize MediaPipe
        await initializeMediaPipe();
        console.log('✓ MediaPipe initialized');
        
        // Set up video capture
        try {
            await setupWebcam();
            console.log('✓ Webcam initialized');
        } catch (error) {
            console.error('Webcam error:', error);
            updateStatus('error', `Webcam Error: ${error.message}`);
            throw error;
        }
        
        // Establish WebSocket connection
        connectWebSocket();
        console.log('✓ WebSocket connection started');
        
        // Attach event listeners
        attachEventListeners();
        console.log('✓ Event listeners attached');
        
        // Update status
        updateStatus('ready', 'Ready - Click "Start Translation"');
        console.log('✓ Initialization complete');
        
    } catch (error) {
        console.error('❌ Initialization failed:', error);
        updateStatus('error', `Initialization Failed: ${error.message}`);
    }
}

/**
 * Initialize MediaPipe models (Hands + Face Mesh)
 */
async function initializeMediaPipe() {
    console.log('📦 Loading MediaPipe models...');
    
    try {
        await waitForMediaPipeScript(30000);

        // Wait for MediaPipe to load
        if (!hasMediaPipeCore()) {
            console.warn('⏳ Waiting for MediaPipe to load...');
            await waitForMediaPipe(30000);
        }

        const mediaPipeApi = getMediaPipeApi();
        const filesetResolver = await createFilesetResolverWithFallback(mediaPipeApi);

        // Create Hand Landmarker (required)
        state.handDetector = await createHandDetectorWithFallback(filesetResolver, mediaPipeApi);
        
        // Create Face Landmarker (optional)
        if (config.ENABLE_FACE) {
            try {
                state.faceDetector = await createFaceDetectorWithFallback(filesetResolver, mediaPipeApi);
            } catch (error) {
                console.warn('⚠ Face detector unavailable, continuing with hand-only mode:', error);
                state.faceDetector = null;
                config.ENABLE_FACE = false;
            }
        } else {
            state.faceDetector = null;
        }
        
        console.log('✓ MediaPipe models loaded');
    } catch (error) {
        console.error('❌ MediaPipe initialization failed:', error);
        throw new Error(`Failed to load MediaPipe models: ${getErrorMessage(error)}`);
    }
}

async function waitForMediaPipeScript(timeoutMs = 15000) {
    if (!window.__mediapipeScriptReadyPromise) {
        return;
    }

    let timeoutHandle;
    const timeoutPromise = new Promise((_, reject) => {
        timeoutHandle = setTimeout(() => {
            const reason = window.__mediapipeScriptLoadError || 'MediaPipe script load timeout';
            reject(new Error(reason));
        }, timeoutMs);
    });

    await Promise.race([window.__mediapipeScriptReadyPromise, timeoutPromise]);
    clearTimeout(timeoutHandle);
}

function getErrorMessage(error) {
    if (!error) {
        return 'Unknown error';
    }
    if (typeof error === 'string') {
        return error;
    }
    return error.message || 'Unknown error';
}

function getMediaPipeApi() {
    const fromGlobal = {
        HandLandmarker: window.HandLandmarker,
        FaceLandmarker: window.FaceLandmarker,
        FilesetResolver: window.FilesetResolver
    };

    const fromVisionNamespace = window.vision
        ? {
            HandLandmarker: window.vision.HandLandmarker,
            FaceLandmarker: window.vision.FaceLandmarker,
            FilesetResolver: window.vision.FilesetResolver
        }
        : null;

    const api = {
        HandLandmarker: fromGlobal.HandLandmarker || fromVisionNamespace?.HandLandmarker,
        FaceLandmarker: fromGlobal.FaceLandmarker || fromVisionNamespace?.FaceLandmarker,
        FilesetResolver: fromGlobal.FilesetResolver || fromVisionNamespace?.FilesetResolver
    };

    return api;
}

function hasMediaPipeCore() {
    const api = getMediaPipeApi();
    return Boolean(api.HandLandmarker && api.FilesetResolver);
}

async function createFilesetResolverWithFallback(mediaPipeApi) {
    let lastError = null;

    for (const wasmRoot of mediapipeSources.wasmRoots) {
        try {
            console.log(`Trying MediaPipe WASM root: ${wasmRoot}`);
            return await mediaPipeApi.FilesetResolver.forVisionTasks(wasmRoot);
        } catch (error) {
            lastError = error;
            console.warn(`MediaPipe WASM root failed: ${wasmRoot}`, error);
        }
    }

    throw lastError || new Error('Unable to load MediaPipe WASM files');
}

async function createHandDetectorWithFallback(filesetResolver, mediaPipeApi) {
    let lastError = null;

    for (const modelUrl of mediapipeSources.handModelUrls) {
        try {
            console.log(`Trying hand model: ${modelUrl}`);
            return await mediaPipeApi.HandLandmarker.createFromOptions(filesetResolver, {
                baseOptions: {
                    modelAssetPath: modelUrl
                },
                runningMode: 'VIDEO',
                numHands: 2
            });
        } catch (error) {
            lastError = error;
            console.warn(`Hand model failed: ${modelUrl}`, error);
        }
    }

    throw lastError || new Error('Unable to load hand model');
}

async function createFaceDetectorWithFallback(filesetResolver, mediaPipeApi) {
    if (!mediaPipeApi.FaceLandmarker) {
        throw new Error('FaceLandmarker library unavailable');
    }

    let lastError = null;

    for (const modelUrl of mediapipeSources.faceModelUrls) {
        try {
            console.log(`Trying face model: ${modelUrl}`);
            return await mediaPipeApi.FaceLandmarker.createFromOptions(filesetResolver, {
                baseOptions: {
                    modelAssetPath: modelUrl
                },
                runningMode: 'VIDEO',
                numFaces: 1,
                outputFaceBlendshapes: false,
                outputFacialTransformationMatrixes: false
            });
        } catch (error) {
            lastError = error;
            console.warn(`Face model failed: ${modelUrl}`, error);
        }
    }

    throw lastError || new Error('Unable to load face model');
}

/**
 * Wait for MediaPipe libraries to be available
 */
function waitForMediaPipe(timeoutMs = 10000) {
    return new Promise((resolve, reject) => {
        const start = performance.now();
        const checkMediaPipe = setInterval(() => {
            if (hasMediaPipeCore()) {
                clearInterval(checkMediaPipe);
                resolve();
            } else if (performance.now() - start > timeoutMs) {
                clearInterval(checkMediaPipe);
                reject(new Error('MediaPipe API not available after script load')); 
            }
        }, 100);
    });
}

/**
 * Setup webcam capture with WebRTC
 */
async function setupWebcam() {
    console.log('📹 Setting up webcam...');
    
    try {
        // Check if camera access is available
        if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
            throw new Error('Camera not supported in this browser');
        }
        
        const stream = await navigator.mediaDevices.getUserMedia({
            video: {
                width: { ideal: config.VIDEO_WIDTH },
                height: { ideal: config.VIDEO_HEIGHT },
                facingMode: 'user'
            },
            audio: false
        });
        
        state.mediaStream = stream;
        elements.video.srcObject = stream;
        
        // Wait for video to load
        await new Promise((resolve, reject) => {
            const timeout = setTimeout(() => {
                reject(new Error('Video failed to load - timeout'));
            }, 5000);
            
            elements.video.onloadedmetadata = () => {
                clearTimeout(timeout);
                elements.video.play().then(resolve).catch(reject);
            };
        });
        
        state.videoReady = true;
        console.log('✓ Webcam ready');
        
    } catch (error) {
        console.error('❌ Webcam setup failed:', error);
        if (error.name === 'NotAllowedError') {
            throw new Error('Camera permission denied. Please allow camera access in browser settings.');
        } else if (error.name === 'NotFoundError') {
            throw new Error('No camera found. Please ensure a webcam is connected.');
        } else {
            throw new Error(`Camera error: ${error.message}`);
        }
    }
}

/**
 * Establish WebSocket connection with backend
 */
function connectWebSocket() {
    console.log('🔗 Connecting to backend...');
    
    try {
        if (state.ws && state.ws.readyState === WebSocket.OPEN) {
            return;
        }

        if (state.ws && state.ws.readyState !== WebSocket.CLOSED) {
            try {
                state.ws.close();
            } catch (closeError) {
                console.warn('WebSocket close warning before reconnect:', closeError);
            }
        }

        state.ws = new WebSocket(config.WS_URL);
        
        state.ws.onopen = () => {
            console.log('✓ WebSocket connected');
            state.wsConnected = true;
            state.wsReconnectAttempts = 0;
            if (state.wsReconnectTimer) {
                clearTimeout(state.wsReconnectTimer);
                state.wsReconnectTimer = null;
            }
            updateStatus(state.isRunning ? 'active' : 'ready', state.isRunning ? 'Translation running' : 'Ready - Click "Start Translation"');
        };
        
        state.ws.onmessage = (event) => {
            try {
                const prediction = JSON.parse(event.data);
                if (prediction.error) {
                    console.warn('Backend frame warning:', prediction.error);
                    return;
                }
                updatePredictionDisplay(prediction);
                state.lastPrediction = prediction;
            } catch (error) {
                console.error('Error parsing prediction:', error);
            }
        };
        
        state.ws.onerror = (error) => {
            console.error('WebSocket error:', error);
            state.wsConnected = false;
            updateStatus('waiting', 'Backend connection lost (retrying)');
        };
        
        state.ws.onclose = () => {
            console.log('WebSocket disconnected');
            state.wsConnected = false;
            updateStatus('waiting', 'Backend disconnected (reconnecting)');
            scheduleWebSocketReconnect();
        };
        
    } catch (error) {
        console.error('❌ WebSocket connection failed:', error);
        updateStatus('error', 'Backend unavailable');
        scheduleWebSocketReconnect();
    }
}

function scheduleWebSocketReconnect() {
    if (state.wsReconnectTimer) return;

    const delayMs = Math.min(2000 + state.wsReconnectAttempts * 1000, 7000);
    state.wsReconnectAttempts += 1;

    state.wsReconnectTimer = setTimeout(() => {
        state.wsReconnectTimer = null;
        connectWebSocket();
    }, delayMs);
}

/**
 * Attach event listeners to UI elements
 */
function attachEventListeners() {
    if (!elements.startBtn || !elements.stopBtn || !elements.resetBtn || !elements.savePdfBtn) {
        console.error('❌ Button elements not found');
        return;
    }
    
    elements.startBtn.addEventListener('click', startTranslation);
    elements.stopBtn.addEventListener('click', stopTranslation);
    elements.resetBtn.addEventListener('click', resetOutput);
    elements.savePdfBtn.addEventListener('click', saveTranslationAsPdf);

    if (elements.guideWordSelect) {
        elements.guideWordSelect.addEventListener('change', (event) => {
            state.guideTargetWord = event.target.value;
            updateGuideDisplay();
        });
    }

    updateGuideDisplay();
    
    console.log('✓ Event listeners attached');
}

// ========================================================================
// MAIN PROCESSING LOOP
// ========================================================================

/**
 * Start real-time translation
 */
function startTranslation() {
    if (state.isRunning) return;

    if (!state.videoReady) {
        updateStatus('error', 'Camera not ready');
        return;
    }

    if (!state.handDetector) {
        updateStatus('error', 'MediaPipe hand detector unavailable');
        return;
    }

    if (!state.wsConnected) {
        connectWebSocket();
    }
    
    console.log('▶️ Starting translation...');
    state.isRunning = true;
    state.frameCount = 0;
    state.startTime = performance.now();
    beginOneMinuteCapture();
    
    updateStatus('active', 'Translation running (capturing 1 minute)');
    elements.startBtn.classList.add('hidden');
    elements.stopBtn.classList.remove('hidden');
    
    processFrame();
}

/**
 * Stop real-time translation
 */
function stopTranslation(saveCapture = true) {
    state.isRunning = false;
    if (saveCapture) {
        finalizeCaptureAndSave('stopped');
    } else {
        resetCaptureState();
    }
    updateStatus('ready', 'Translation stopped');
    elements.stopBtn.classList.add('hidden');
    elements.startBtn.classList.remove('hidden');

    if (config.ENABLE_VOICE_OUTPUT && window.speechSynthesis) {
        window.speechSynthesis.cancel();
    }

    console.log('⏹️ Translation stopped');
}

/**
 * Reset output displays
 */
function resetOutput() {
    elements.translation.textContent = 'Waiting for input...';
    elements.gesture.textContent = '---';
    elements.sentiment.textContent = '---';
    elements.sentenceType.textContent = '---';
    elements.confidence.textContent = '---';
    elements.confidenceLabel.textContent = '';
    elements.frameCount.textContent = '0';
    elements.inferenceTime.textContent = '0 ms';
    state.frameCount = 0;
    resetCaptureState();
    setGuideMatchStatus('waiting', 'Show this sign in frame to compare.');
    console.log('🔄 Output reset');
}

function updateGuideDisplay() {
    if (!elements.guideDescription || !elements.guideWordSelect) {
        return;
    }

    const selectedWord = elements.guideWordSelect.value || 'HELLO';
    state.guideTargetWord = selectedWord;
    elements.guideDescription.textContent = signGuide[selectedWord] || '';
    setGuideMatchStatus('waiting', 'Show this sign in frame to compare.');
}

function setGuideMatchStatus(status, text) {
    if (!elements.guideMatchStatus) {
        return;
    }

    elements.guideMatchStatus.className = `guide-match ${status}`;
    elements.guideMatchStatus.textContent = text;
}

function beginOneMinuteCapture() {
    resetCaptureState();
    state.captureActive = true;
    state.captureStartTime = new Date();

    state.captureTimerId = setTimeout(() => {
        const saved = finalizeCaptureAndSave('completed');
        if (!state.isRunning) {
            return;
        }
        if (saved) {
            updateStatus('active', 'Translation running (1-minute capture saved)');
        } else {
            updateStatus('waiting', '1-minute capture finished (no sentence detected)');
        }
    }, state.captureWindowMs);
}

function resetCaptureState() {
    if (state.captureTimerId) {
        clearTimeout(state.captureTimerId);
        state.captureTimerId = null;
    }

    state.captureActive = false;
    state.captureRecords = [];
    state.captureStartTime = null;
    state.lastCapturedSignature = '';
    state.pendingCaptureSignature = '';
    state.pendingCaptureStartMs = 0;
    state.pendingCapturePrediction = null;
}

function capturePredictionRecord(prediction) {
    if (!state.captureActive || !prediction || !prediction.translation) {
        return;
    }

    const confidence = Number(prediction.confidence || 0);
    if (confidence < 0.6) {
        return;
    }

    const sentiment = prediction.sentiment || 'neutral';
    const grammar = prediction.sentence_type || 'statement';
    const tone = sentimentToTone(sentiment);
    const sentence = String(prediction.translation).trim();
    if (!sentence || sentence === 'Processing...' || sentence === 'Waiting for input...') {
        return;
    }

    const signature = `${sentence}|${sentiment}|${grammar}`;
    const nowMs = performance.now();

    if (signature !== state.pendingCaptureSignature) {
        state.pendingCaptureSignature = signature;
        state.pendingCaptureStartMs = nowMs;
        state.pendingCapturePrediction = {
            sentence,
            tone,
            grammar,
            sentiment
        };
        return;
    }

    const stableForMs = nowMs - state.pendingCaptureStartMs;
    if (stableForMs < state.captureStabilityMs) {
        return;
    }

    if (signature === state.lastCapturedSignature) {
        return;
    }

    state.lastCapturedSignature = signature;
    const accepted = state.pendingCapturePrediction || {
        sentence,
        tone,
        grammar,
        sentiment
    };

    state.captureRecords.push({
        timestamp: new Date().toLocaleTimeString(),
        sentence: accepted.sentence,
        tone: accepted.tone,
        grammar: accepted.grammar,
        sentiment: accepted.sentiment
    });

    if (state.captureRecords.length > 40) {
        state.captureRecords = state.captureRecords.slice(-40);
    }
}

function sentimentToTone(sentiment) {
    const toneMap = {
        happy: 'positive',
        neutral: 'neutral',
        angry: 'assertive',
        questioning: 'interrogative'
    };

    return toneMap[sentiment] || 'neutral';
}

function finalizeCaptureAndSave(reason) {
    if (!state.captureActive) {
        return false;
    }

    const startedAt = state.captureStartTime || new Date();
    const finishedAt = new Date();
    const records = [...state.captureRecords];
    resetCaptureState();

    if (records.length === 0) {
        return false;
    }

    const sentenceFrequency = new Map();
    for (const record of records) {
        const count = sentenceFrequency.get(record.sentence) || 0;
        sentenceFrequency.set(record.sentence, count + 1);
    }

    let primarySentence = records[records.length - 1].sentence;
    let maxCount = 0;
    for (const [sentence, count] of sentenceFrequency.entries()) {
        if (count > maxCount) {
            maxCount = count;
            primarySentence = sentence;
        }
    }

    const lines = [
        'ISL Translator - 1 Minute Capture Report',
        '========================================',
        `Capture End Reason: ${reason}`,
        `Capture Start: ${startedAt.toLocaleString()}`,
        `Capture End:   ${finishedAt.toLocaleString()}`,
        `Primary Sentence: ${primarySentence}`,
        `Total Records: ${records.length}`,
        ''
    ];

    records.forEach((record, index) => {
        lines.push(`Record ${index + 1}`);
        lines.push(`Time: ${record.timestamp}`);
        lines.push(`Sentence: ${record.sentence}`);
        lines.push(`Tone: ${record.tone}`);
        lines.push(`Grammar: ${record.grammar}`);
        lines.push(`Sentiment: ${record.sentiment}`);
        lines.push('');
    });

    const reportContent = lines.join('\n');
    const blob = new Blob([reportContent], { type: 'text/plain;charset=utf-8' });
    const downloadUrl = URL.createObjectURL(blob);
    const anchor = document.createElement('a');
    const fileStamp = new Date().toISOString().replace(/[:.]/g, '-');
    anchor.href = downloadUrl;
    anchor.download = `isl_capture_${fileStamp}.txt`;
    document.body.appendChild(anchor);
    anchor.click();
    document.body.removeChild(anchor);
    URL.revokeObjectURL(downloadUrl);

    return true;
}

function saveTranslationAsPdf() {
    const translation = (elements.translation?.textContent || '').trim();
    if (!translation || translation === 'Waiting for input...' || translation === 'Processing...') {
        updateStatus('waiting', 'No translated text to save yet');
        return;
    }

    const escapedTranslation = translation
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/\n/g, '<br>');

    const timestamp = new Date().toLocaleString();
    const popup = window.open('', '_blank', 'width=900,height=700');

    if (!popup) {
        updateStatus('error', 'Popup blocked. Allow popups to save PDF.');
        return;
    }

    popup.document.open();
    popup.document.write(`
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>ISL Translation Export</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            margin: 32px;
            color: #111827;
            line-height: 1.5;
        }
        h1 {
            margin: 0 0 8px;
            font-size: 24px;
        }
        .meta {
            margin-bottom: 20px;
            color: #4b5563;
            font-size: 14px;
        }
        .box {
            border: 1px solid #d1d5db;
            border-radius: 8px;
            padding: 16px;
            font-size: 18px;
        }
    </style>
</head>
<body>
    <h1>ISL Translator - Export</h1>
    <div class="meta">Generated: ${timestamp}</div>
    <div class="box">${escapedTranslation}</div>
</body>
</html>
    `);
    popup.document.close();

    // Trigger print only after popup content is ready (browser-compatible)
    popup.onload = () => {
        popup.focus();
        popup.print();
    };

    // Close after print dialog flow completes
    popup.onafterprint = () => {
        popup.close();
    };

    updateStatus('ready', 'Print dialog opened. Choose Save as PDF.');
}

/**
 * Main processing frame loop
 * Captures landmarks and sends to backend for inference
 */
async function processFrame() {
    if (!state.isRunning || !state.videoReady) {
        return;
    }
    
    // Throttle to config.FPS to avoid flooding the backend
    const now = performance.now();
    const frameDuration = 1000 / config.FPS;
    if (now - state.lastFrameTime < frameDuration) {
        requestAnimationFrame(processFrame);
        return;
    }
    state.lastFrameTime = now;
    
    const frameStartTime = now;
    
    try {
        // Detect hand landmarks
        const handResults = (state.handDetector)
            ? state.handDetector.detectForVideo(elements.video, performance.now())
            : { landmarks: [] };
        
        // Detect face landmarks (optional)
        const faceResults = (config.ENABLE_FACE && state.faceDetector)
            ? state.faceDetector.detectForVideo(elements.video, performance.now())
            : { landmarks: [] };
        
        // Visualize landmarks on canvas
        drawLandmarks(handResults, faceResults);
        
        // Extract normalized landmarks
        const {
            handLandmarks,
            faceLandmarks,
            handDetected,
            faceDetected,
            handPointCount,
            facePointCount,
            faceExpression
        } = extractLandmarks(handResults, faceResults);
        
        // Update statistics
        elements.handLandmarksCount.textContent = `${handPointCount}/21`;
        elements.faceLandmarksCount.textContent = config.ENABLE_FACE
            ? `${facePointCount}/20`
            : 'disabled';
        
        // Send to backend if we have sufficient landmarks
        if (handDetected) {
            if (state.ws && state.ws.readyState === WebSocket.OPEN) {
                state.ws.send(JSON.stringify({
                    hand_landmarks: handLandmarks,
                    face_landmarks: faceLandmarks,
                    face_expression: faceExpression,
                    hand_detected: true,
                    face_detected: faceDetected,
                    frame_id: state.frameCount
                }));
            }
        } else {
            elements.translation.textContent = 'Show a hand sign to start detection...';
            elements.gesture.textContent = '---';
            elements.sentiment.textContent = '---';
            elements.sentenceType.textContent = '---';
            elements.confidence.textContent = '---';
            elements.confidenceLabel.textContent = '';
            setGuideMatchStatus('waiting', 'Show this sign in frame to compare.');
        }
        
        // Update statistics
        state.frameCount++;
        const inferenceTime = performance.now() - frameStartTime;
        elements.inferenceTime.textContent = Math.round(inferenceTime) + ' ms';
        elements.frameCount.textContent = state.frameCount;
        
        // Schedule next frame
        requestAnimationFrame(processFrame);
        
    } catch (error) {
        console.error('Error in processFrame:', error);
        requestAnimationFrame(processFrame);
    }
}

// ========================================================================
// LANDMARK EXTRACTION
// ========================================================================

/**
 * Extract and normalize landmarks from MediaPipe results
 * 
 * Normalization: Scale coordinates to [0, 1] range relative to video
 */
function extractLandmarks(handResults, faceResults) {
    let handLandmarks = [];
    let faceLandmarks = [];
    let faceExpression = {
        brow_raise: 0,
        eye_opening: 0,
        mouth_opening: 0,
        smile_width: 0,
        expression_strength: 0
    };
    let handDetected = false;
    let faceDetected = false;
    let handPointCount = 0;
    let facePointCount = 0;
    
    // Extract hand landmarks (choose primary hand when multiple present)
    if (handResults.landmarks && handResults.landmarks.length > 0) {
        handDetected = true;

        // Choose primary hand: prefer hand with largest horizontal spread (closest/largest in frame)
        let primaryHand = handResults.landmarks[0];
        if (handResults.landmarks.length > 1) {
            let best = primaryHand;
            let bestSpread = 0;
            for (const h of handResults.landmarks) {
                const xs = h.map(p => p.x || 0);
                const spread = Math.max(...xs) - Math.min(...xs);
                if (spread > bestSpread) {
                    bestSpread = spread;
                    best = h;
                }
            }
            primaryHand = best;
        }

        for (const landmark of primaryHand) {
            handLandmarks.push(landmark.x);
            handLandmarks.push(landmark.y);
            handLandmarks.push(landmark.z || 0);
            handPointCount += 1;
        }
    }
    
    // Pad hand landmarks to fixed size (63 dims for max 1 hand)
    while (handLandmarks.length < config.HAND_LANDMARKS_DIM) {
        handLandmarks.push(0);
    }
    handLandmarks = handLandmarks.slice(0, config.HAND_LANDMARKS_DIM);
    
    // Extract face landmarks (key regions)
    if (faceResults.landmarks && faceResults.landmarks.length > 0) {
        faceDetected = true;
        const face = faceResults.landmarks[0];

        faceExpression = extractFaceExpressionMetrics(face);
        
        // Use key facial landmarks: eyebrows, eyes, mouth
        const keyIndices = [
            10, 152,  // Left eyebrow
            109, 338, // Right eyebrow
            33, 133,  // Left eye
            362, 263, // Right eye
            61, 291,  // Mouth corners
            ...Array.from({length: 10}, (_, i) => 160 + i)  // Additional face regions
        ];
        
        for (const idx of keyIndices) {
            if (idx < face.length) {
                const lm = face[idx];
                faceLandmarks.push(lm.x);
                faceLandmarks.push(lm.y);
                faceLandmarks.push(lm.z || 0);
                facePointCount += 1;
            }
        }
    }
    
    // Pad face landmarks to fixed size (60 dims)
    while (faceLandmarks.length < config.FACE_LANDMARKS_DIM) {
        faceLandmarks.push(0);
    }
    faceLandmarks = faceLandmarks.slice(0, config.FACE_LANDMARKS_DIM);
    
    return {
        handLandmarks,
        faceLandmarks,
        faceExpression,
        handDetected,
        faceDetected,
        handPointCount,
        facePointCount
    };
}

function extractFaceExpressionMetrics(face) {
    if (!face || face.length === 0) {
        return {
            face_width: 0,
            face_height: 0,
            brow_raise: 0,
            eye_opening: 0,
            mouth_opening: 0,
            smile_width: 0,
            expression_strength: 0
        };
    }

    const safePoint = (index) => (index < face.length ? face[index] : null);
    const distance = (a, b) => {
        if (!a || !b) return 0;
        const dx = a.x - b.x;
        const dy = a.y - b.y;
        return Math.sqrt((dx * dx) + (dy * dy));
    };

    let minX = 1;
    let minY = 1;
    let maxX = 0;
    let maxY = 0;

    for (const landmark of face) {
        if (landmark && landmark.x !== undefined && landmark.y !== undefined) {
            if (landmark.x < minX) minX = landmark.x;
            if (landmark.y < minY) minY = landmark.y;
            if (landmark.x > maxX) maxX = landmark.x;
            if (landmark.y > maxY) maxY = landmark.y;
        }
    }

    const faceWidth = Math.max(0.001, maxX - minX);
    const faceHeight = Math.max(0.001, maxY - minY);

    // Use more robust landmark indices with fallbacks
    const leftBrow = safePoint(70) || safePoint(63) || safePoint(52);
    const rightBrow = safePoint(300) || safePoint(293) || safePoint(282);
    const leftEyeUpper = safePoint(159) || safePoint(145) || safePoint(133);
    const leftEyeLower = safePoint(145) || safePoint(159) || safePoint(163);
    const rightEyeUpper = safePoint(386) || safePoint(374) || safePoint(362);
    const rightEyeLower = safePoint(374) || safePoint(386) || safePoint(390);
    const mouthUpper = safePoint(13) || safePoint(12) || safePoint(0);
    const mouthLower = safePoint(14) || safePoint(17) || safePoint(0);
    const mouthLeft = safePoint(61) || safePoint(66) || safePoint(0);
    const mouthRight = safePoint(291) || safePoint(296) || safePoint(0);

    const browRaise = Math.max(0.001, 
        ((distance(leftBrow, leftEyeUpper) + distance(rightBrow, rightEyeUpper)) / 2) / faceHeight
    );
    const eyeOpening = Math.max(0.001,
        ((distance(leftEyeUpper, leftEyeLower) + distance(rightEyeUpper, rightEyeLower)) / 2) / faceHeight
    );
    const mouthOpening = Math.max(0, distance(mouthUpper, mouthLower) / faceHeight);
    const smileWidth = Math.max(0.001, distance(mouthLeft, mouthRight) / faceWidth);
    
    // Improved expression strength calculation with better amplification
    const expressionStrength = Math.min(1, (browRaise * 3.0) + (eyeOpening * 2.8) + (mouthOpening * 3.2) + (smileWidth * 2.0));

    return {
        face_width: Number(faceWidth.toFixed(4)),
        face_height: Number(faceHeight.toFixed(4)),
        brow_raise: Number(browRaise.toFixed(4)),
        eye_opening: Number(eyeOpening.toFixed(4)),
        mouth_opening: Number(mouthOpening.toFixed(4)),
        smile_width: Number(smileWidth.toFixed(4)),
        expression_strength: Number(expressionStrength.toFixed(4))
    };
}

/**
 * Visualize landmarks on canvas overlay
 */
function drawLandmarks(handResults, faceResults) {
    const canvas = elements.overlay;
    const ctx = canvas.getContext('2d');
    
    // Set canvas size
    canvas.width = elements.video.videoWidth;
    canvas.height = elements.video.videoHeight;
    
    // Clear canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    
    // Draw hand landmarks
    if (handResults.landmarks) {
        for (const hand of handResults.landmarks) {
            drawConnections(ctx, hand, getHandConnections());
            drawPoints(ctx, hand, '#00FF00', 3);
        }
    }
    
    // Draw face landmarks (optional)
    if (config.ENABLE_FACE && faceResults.landmarks) {
        for (const face of faceResults.landmarks) {
            drawFaceContours(ctx, face);
            drawFaceBoundingBox(ctx, face);
            drawPoints(ctx, face, '#FF00FF', 2);
        }
    }
    
    // Draw info text
    ctx.fillStyle = '#FFFFFF';
    ctx.font = 'bold 14px Arial';
    ctx.fillText(`Frame: ${state.frameCount}`, 10, 25);
    ctx.fillText(`Hands: ${handResults.landmarks?.length || 0}`, 10, 45);
    ctx.fillText(`Face: ${config.ENABLE_FACE ? (faceResults.landmarks?.length || 0) : 'off'}`, 10, 65);
    if (config.ENABLE_FACE && faceResults.landmarks && faceResults.landmarks.length > 0) {
        ctx.fillStyle = '#FFB3E6';
        ctx.fillText('Face expression tracking active', 10, 85);
    }
}

function drawFaceContours(ctx, face) {
    const contours = [
        // Face outline and cheeks
        [
            10, 338, 297, 332, 284, 251, 389, 356,
            454, 323, 361, 288, 397, 365, 379, 378,
            400, 377, 152, 148, 176, 149, 150, 136,
            172, 58, 132, 93, 234, 127, 162, 21, 54
        ],
        // Left eyebrow
        [70, 63, 105, 66, 107, 55, 65],
        // Right eyebrow
        [300, 293, 334, 296, 336, 285, 295],
        // Left eye
        [33, 7, 163, 144, 145, 153, 154, 155, 33],
        // Right eye
        [263, 249, 390, 373, 374, 380, 381, 382, 263],
        // Mouth outer lip
        [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 61],
        // Mouth inner lip
        [78, 95, 88, 178, 87, 14, 317, 402, 318, 324, 308, 78],
        // Nose bridge and tip
        [168, 6, 197, 195, 5, 4, 1, 2, 98, 327]
    ];

    const safePoint = (index) => (index < face.length ? face[index] : null);

    ctx.save();
    ctx.strokeStyle = 'rgba(255, 82, 82, 0.98)';
    ctx.lineWidth = 4;
    ctx.shadowColor = 'rgba(255, 82, 82, 0.45)';
    ctx.shadowBlur = 8;

    for (const contour of contours) {
        const points = contour.map(safePoint).filter(Boolean);
        if (points.length < 2) {
            continue;
        }

        ctx.beginPath();
        ctx.moveTo(points[0].x * ctx.canvas.width, points[0].y * ctx.canvas.height);
        for (let i = 1; i < points.length; i += 1) {
            ctx.lineTo(points[i].x * ctx.canvas.width, points[i].y * ctx.canvas.height);
        }
        ctx.stroke();
    }

    ctx.restore();
}

function drawFaceBoundingBox(ctx, face) {
    if (!face || face.length === 0) {
        return;
    }

    let minX = 1;
    let minY = 1;
    let maxX = 0;
    let maxY = 0;

    for (const landmark of face) {
        if (landmark.x < minX) minX = landmark.x;
        if (landmark.y < minY) minY = landmark.y;
        if (landmark.x > maxX) maxX = landmark.x;
        if (landmark.y > maxY) maxY = landmark.y;
    }

    const paddingX = Math.max(0.015, (maxX - minX) * 0.06);
    const paddingY = Math.max(0.02, (maxY - minY) * 0.08);
    const x = Math.max(0, (minX - paddingX) * ctx.canvas.width);
    const y = Math.max(0, (minY - paddingY) * ctx.canvas.height);
    const width = Math.min(ctx.canvas.width - x, (maxX - minX + paddingX * 2) * ctx.canvas.width);
    const height = Math.min(ctx.canvas.height - y, (maxY - minY + paddingY * 2) * ctx.canvas.height);

    ctx.save();
    ctx.strokeStyle = 'rgba(255, 215, 0, 0.98)';
    ctx.lineWidth = 4;
    ctx.setLineDash([10, 6]);
    ctx.shadowColor = 'rgba(255, 215, 0, 0.35)';
    ctx.shadowBlur = 10;
    ctx.strokeRect(x, y, width, height);
    ctx.setLineDash([]);
    ctx.fillStyle = 'rgba(255, 215, 0, 0.95)';
    ctx.font = 'bold 14px Arial';
    ctx.fillText('FACE', x + 8, Math.max(16, y - 8));
    ctx.restore();
}

/**
 * Draw landmark connections (skeleton)
 */
function drawConnections(ctx, landmarks, connections) {
    ctx.strokeStyle = '#00FFFF';
    ctx.lineWidth = 1.5;
    
    for (const [start, end] of connections) {
        if (start < landmarks.length && end < landmarks.length) {
            const p1 = landmarks[start];
            const p2 = landmarks[end];
            ctx.beginPath();
            ctx.moveTo(p1.x * ctx.canvas.width, p1.y * ctx.canvas.height);
            ctx.lineTo(p2.x * ctx.canvas.width, p2.y * ctx.canvas.height);
            ctx.stroke();
        }
    }
}

/**
 * Draw landmark points
 */
function drawPoints(ctx, landmarks, color, size) {
    ctx.fillStyle = color;
    for (const landmark of landmarks) {
        ctx.beginPath();
        ctx.arc(
            landmark.x * ctx.canvas.width,
            landmark.y * ctx.canvas.height,
            size,
            0,
            2 * Math.PI
        );
        ctx.fill();
    }
}

/**
 * Get hand skeleton connections (MediaPipe standard)
 */
function getHandConnections() {
    return [
        [0, 1], [1, 2], [2, 3], [3, 4],
        [0, 5], [5, 6], [6, 7], [7, 8],
        [0, 9], [9, 10], [10, 11], [11, 12],
        [0, 13], [13, 14], [14, 15], [15, 16],
        [0, 17], [17, 18], [18, 19], [19, 20],
        [5, 9], [9, 13], [13, 17]
    ];
}

// ========================================================================
// UI UPDATES
// ========================================================================

/**
 * Update status indicator
 */
function updateStatus(status, message) {
    if (!elements || !elements.status) {
        console.error('Status element not initialized');
        console.log(`[${status}] ${message}`);
        return;
    }
    
    elements.status.className = 'status-badge ' + status;
    if (elements.statusText) {
        elements.statusText.textContent = message;
    }
    if (elements.loading) {
        if (status === 'loading') {
            elements.loading.classList.remove('hidden');
        } else {
            elements.loading.classList.add('hidden');
        }
    }
    console.log(`Status: [${status}] ${message}`);
}

/**
 * Update prediction display from backend
 */
function updatePredictionDisplay(prediction) {
    if (!prediction) return;
    
    // Update translation
    elements.translation.textContent = prediction.translation || 'Processing...';
    
    // Update gesture
    elements.gesture.textContent = prediction.gesture || '---';
    
    // Update sentiment
    elements.sentiment.textContent = prediction.sentiment || '---';
    
    // Update sentence type
    elements.sentenceType.textContent = prediction.sentence_type || '---';
    
    // Update confidence
    const confidence = (prediction.confidence * 100).toFixed(1);
    elements.confidence.textContent = confidence + '%';
    elements.confidenceLabel.textContent = prediction.confidence_label || '';

    capturePredictionRecord(prediction);

    if (prediction.gesture && state.guideTargetWord) {
        if (prediction.gesture === state.guideTargetWord) {
            setGuideMatchStatus('success', `Matched: ${prediction.gesture}`);
        } else {
            setGuideMatchStatus('error', `Detected ${prediction.gesture}. Target is ${state.guideTargetWord}.`);
        }
    }
    
    maybeSpeakPrediction(prediction);

    // Add animation
    addUpdateAnimation();
}

function maybeSpeakPrediction(prediction) {
    if (!config.ENABLE_VOICE_OUTPUT || !window.speechSynthesis || !prediction) {
        return;
    }

    const translation = prediction.translation || '';
    if (!translation) {
        return;
    }

    const now = performance.now();
    if (
        translation === state.lastSpokenTranslation &&
        now - state.lastSpeechTime < config.VOICE_MIN_INTERVAL_MS
    ) {
        return;
    }

    const utterance = new SpeechSynthesisUtterance(translation);
    utterance.rate = prediction.sentence_type === 'question' ? 0.92 : 0.96;
    utterance.pitch = prediction.sentiment === 'happy'
        ? 1.12
        : prediction.sentiment === 'angry'
            ? 0.88
            : prediction.sentiment === 'questioning'
                ? 1.04
                : 1.0;

    window.speechSynthesis.cancel();
    window.speechSynthesis.speak(utterance);

    state.lastSpokenTranslation = translation;
    state.lastSpeechTime = now;
}

/**
 * Add visual feedback animation on update
 */
function addUpdateAnimation() {
    const cards = document.querySelectorAll('.prediction-card');
    cards.forEach(card => {
        card.classList.add('updated');
        setTimeout(() => card.classList.remove('updated'), 300);
    });
}

// ========================================================================
// STARTUP
// ========================================================================

// Initialize app when page loads
window.addEventListener('DOMContentLoaded', initializeApp);

// Cleanup on page unload
window.addEventListener('beforeunload', () => {
    if (state.ws) {
        state.ws.close();
    }

    if (state.mediaStream) {
        state.mediaStream.getTracks().forEach(track => track.stop());
    }

    if (config.ENABLE_VOICE_OUTPUT && window.speechSynthesis) {
        window.speechSynthesis.cancel();
    }

    stopTranslation(false);
});

console.log('📍 ISL Translator Frontend loaded');
