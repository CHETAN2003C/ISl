# Multi-Modal ISL Translator - Prototype

🤟 **A web-based prototype for real-time Indian Sign Language (ISL) translation with multi-modal feature fusion, sentiment awareness, and grammar-aware text generation.**

**Status**: Academic Prototype | **Version**: 0.1.0 | **License**: MIT

## 📌 Review Notes

- [First Review](first%20review.md)
- [Second Review](second%20review.md)
- [Third Review](third%20review.md)
- [Fourth Review](fourth%20review.md)
- [Final Review README](FINAL_REVIEW_README.md)
- [IEEE Information](IEEE_INFORMATION.md)

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [Features](#features)
3. [System Architecture](#system-architecture)
4. [Quick Start](#quick-start)
5. [Project Structure](#project-structure)
6. [Technical Stack](#technical-stack)
7. [Usage Guide](#usage-guide)
8. [API Documentation](#api-documentation)
9. [Dataset](#dataset)
10. [Future Enhancements](#future-enhancements)
11. [Troubleshooting](#troubleshooting)
12. [References](#references)

---

## 🎯 Overview

This system performs **real-time translation** of Indian Sign Language (ISL) into English text by analyzing:

- **Hand Gestures** (Manual Features): 21-point hand skeleton extracted via MediaPipe
- **Facial Expressions** (Non-Manual Features): ~20 key facial landmarks for emotion and grammatical context

### Why Multi-Modal?

ISL is inherently **multi-modal**:
- ✋ **Hands** convey the primary meaning (gesture/verb)
- 😊 **Face** conveys emotional context, grammatical structure, and questions
- For example, a question in ISL is marked by **raised eyebrows + head tilt**, not word order

### Why Grammar-Aware?

ISL follows **Subject-Object-Verb (SOV)** word order, unlike English's SVO:
- ISL Sequence: "I water drink"
- English Translation: "I drink water"

The system includes grammar rules to map ISL gesture sequences to proper English structure.

---

## ✨ Features

### Current Implementation (Prototype)
- ✅ Real-time webcam capture (WebRTC)
- ✅ Live landmark extraction (MediaPipe Hands + Face Mesh)
- ✅ Multi-modal feature visualization on canvas overlay
- ✅ Rule-based dummy classification (gesture, sentiment, sentence type)
- ✅ Grammar-aware text generation
- ✅ WebSocket-based real-time backend communication
- ✅ Responsive web UI with live statistics
- ✅ Synthetic dataset generation (1000 samples, 10 gestures)

### Future Enhancements
- 🔮 LSTM-based temporal modeling
- 🔮 Transformer architecture for better accuracy
- 🔮 Real training dataset (50,000+ samples)
- 🔮 Sequence-to-Sequence grammar reconstruction
- 🔮 Multi-task learning optimization
- 🔮 Text-to-speech accessibility feature
- 🔮 Mobile deployment (React Native)

---

## 🏗️ System Architecture

### Data Flow
```
Frontend (Browser)
  ├─ Webcam Capture (WebRTC)
  ├─ MediaPipe Extraction (Hands + Face)
  ├─ Landmark Normalization
  └─ WebSocket Send → Backend
       │
       ↓
Backend (FastAPI)
  ├─ Multi-Modal Feature Extraction
  ├─ Dummy Model Inference
  ├─ Grammar Rule Application
  └─ WebSocket Send ← Frontend
       │
       ↓
Frontend (Browser)
  ├─ Display Translation
  ├─ Show Gesture/Sentiment/Type
  └─ Update Real-Time Stats
```

### Multi-Modal Feature Vector

```
Hand Landmarks (63 dims)  +  Face Landmarks (60 dims)  =  123-dim Feature Vector
       ↓                              ↓
   21 joints × 3 (x,y,z)        20 regions × 3 (x,y,z)
   (normalized 0-1)              (normalized 0-1)
```

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.8+** (Backend)
- **Node.js** (optional, for development server)
- **Modern web browser** with webcam support (Chrome, Firefox, Edge)
- **2GB RAM, 1GB disk space** (minimum)

### Installation

#### 1. Clone or Extract Project
```bash
cd isl-multimodal-translator
```

#### 2. Setup Backend

```bash
# Navigate to backend directory
cd backend

# Create Python virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Generate dummy dataset
python generate_dataset.py

# Start FastAPI server
python main.py
```

**Expected Output**:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

#### 3. Setup Frontend

The frontend is static HTML/JS and doesn't require installation.

**Option A: Simple HTTP Server (Recommended for Testing)**
```bash
# Navigate to frontend directory
cd frontend

# Python 3
python -m http.server 8080

# OR Python 2
python -m SimpleHTTPServer 8080
```

**Option B: Using Node.js**
```bash
# Install live-server globally (one-time)
npm install -g live-server

# Run from frontend directory
live-server
```

#### 4. Access Application

1. **Open Browser**: `http://localhost:8080`
   - If using live-server, it should auto-open
   
2. **Check Backend**: `http://localhost:8000/docs`
   - FastAPI automatic documentation
   
3. **Allow Webcam**: Browser will request camera permission

### First Run

1. Page loads → "Loading MediaPipe models..." (takes ~3-5 seconds)
2. Status changes to "Ready - Click Start Translation"
3. Click **"Start Translation"** button
4. Allow camera access when prompted
5. You should see:
   - Live video in top-left with skeleton overlay
   - Real-time predictions on the right (Gesture, Sentiment, Sentence Type)
   - Translation text in large font

---

## 📁 Project Structure

```
isl-multimodal-translator/
│
├── frontend/
│   ├── index.html          # Main web interface
│   ├── styles.css          # Responsive UI styling
│   ├── app.js              # Main application logic
│   └── README.md           # Frontend documentation
│
├── backend/
│   ├── main.py             # FastAPI server with WebSocket
│   ├── dummy_model.py      # Multi-modal classification logic
│   ├── grammar_rules.py    # ISL → English grammar mapping
│   ├── dataset_generator.py # Synthetic data generation
│   ├── generate_dataset.py # Standalone dataset script
│   ├── requirements.txt    # Python dependencies
│   └── README.md           # Backend documentation
│
├── dataset/
│   └── dummy_isl_dataset.csv # Generated synthetic dataset (1000 samples)
│
├── models/
│   ├── README.md           # Future ML models placeholder
│   └── lstm_model.h5       # (Future) LSTM checkpoint
│
├── docs/
│   ├── architecture.md     # System design & technical details
│   └── API.md              # (Optional) API reference
│
├── README.md               # This file
└── .gitignore              # Git ignore rules
```

---

## 🛠️ Technical Stack

### Frontend
| Component | Technology | Purpose |
|-----------|-----------|---------|
| Capture | WebRTC (getUserMedia) | Live webcam feed |
| CV | MediaPipe JS | Hand & Face landmark detection |
| Visualization | HTML5 Canvas | Skeleton overlay |
| Communication | WebSocket | Real-time data streaming |
| Styling | CSS3 | Responsive UI design |

### Backend
| Component | Technology | Purpose |
|-----------|-----------|---------|
| Framework | FastAPI | High-performance async API |
| Server | Uvicorn | ASGI application server |
| Language | Python 3.8+ | ML/data processing |
| Data | NumPy, Pandas | Numerical operations |
| ML | Dummy (future: TensorFlow/PyTorch) | Model inference |

### Key Libraries

**Frontend**:
- MediaPipe Hands v0.10.9 (36 KB gzipped)
- MediaPipe Face Mesh v0.10.9 (22 KB gzipped)

**Backend**:
- fastapi==0.104.1
- uvicorn==0.24.0
- numpy==1.24.3
- pandas==2.0.3

---

## 📖 Usage Guide

### Starting the System

**Terminal 1 (Backend)**:
```bash
cd backend
python main.py
```

**Terminal 2 (Frontend)**:
```bash
cd frontend
python -m http.server 8080
```

**Browser**: Navigate to `http://localhost:8080`

### Using the Web Interface

1. **Start Translation**: Click "Start Translation" button
2. **Perform ISL Gestures**: Move hands in front of webcam
3. **Observe Output**:
   - Skeleton visualization (live)
   - Gesture recognition (top-right)
   - Sentiment detection (top-right)
   - Translated text (large font, middle-right)
   - Confidence score and metrics
4. **Stop Translation**: Click "Stop Translation" button
5. **Reset**: Click "Reset" to clear output

### Gesture Examples

The system recognizes these 10 gestures (expand as needed):
```
1. HELLO         6. BAD
2. THANK_YOU     7. WATER
3. YES           8. FOOD
4. NO            9. HAPPY
5. GOOD          10. SAD
```

### Command Line (Advanced)

**Generate new dataset**:
```bash
cd backend
python generate_dataset.py
```

**API Testing with curl**:
```bash
# Single prediction
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "hand_landmarks": [0.5, 0.4, 0.6, ...],
    "face_landmarks": [0.3, 0.5, 0.2, ...]
  }'

# Model info
curl http://localhost:8000/model_info

# API documentation
# Open browser: http://localhost:8000/docs
```

---

## 📡 API Documentation

### REST Endpoints

#### 1. `GET /` - Health Check
Returns API status and available endpoints.

**Response**:
```json
{
  "status": "running",
  "api": "ISL Translator",
  "version": "0.1.0",
  "endpoints": [...]
}
```

#### 2. `GET /model_info` - Model Information
Returns details about current model architecture and capabilities.

**Response**:
```json
{
  "model_type": "Rule-Based Classifier (Prototype)",
  "architecture": "Multi-modal fusion with gesture/sentiment/sentence classification",
  "input_dimensions": {
    "hand_landmarks": 63,
    "face_landmarks": 60,
    "total": 123
  },
  "output_classes": {
    "gestures": ["HELLO", "THANK_YOU", ...],
    "sentiments": ["neutral", "happy", "angry", "questioning"],
    "sentence_types": ["statement", "question", "emphasis"]
  }
}
```

#### 3. `POST /predict` - Single Frame Prediction
Predict gesture, sentiment, and sentence type for a single frame.

**Request**:
```json
{
  "hand_landmarks": [0.5, 0.4, 0.6, ...],  // 63 floats (21 joints × 3)
  "face_landmarks": [0.3, 0.5, 0.2, ...],  // 60 floats (20 regions × 3)
  "frame_id": 123  // Optional
}
```

**Response**:
```json
{
  "gesture": "HELLO",
  "sentiment": "happy",
  "sentence_type": "statement",
  "translation": "Hello.",
  "confidence": 0.85,
  "confidence_label": "Confident",
  "timestamp": "2026-02-01T10:30:45.123456"
}
```

#### 4. `POST /batch_predict` - Batch Prediction
Process multiple frames efficiently.

**Request**:
```json
[
  {"hand_landmarks": [...], "face_landmarks": [...], "frame_id": 1},
  {"hand_landmarks": [...], "face_landmarks": [...], "frame_id": 2}
]
```

**Response**:
```json
{
  "batch_size": 2,
  "predictions": [
    {"frame_id": 1, "gesture": "HELLO", ...},
    {"frame_id": 2, "gesture": "THANK_YOU", ...}
  ],
  "timestamp": "2026-02-01T10:30:45.123456"
}
```

#### 5. `WS /ws` - WebSocket Streaming
Real-time prediction streaming (used by frontend).

**Protocol**:
- Frontend → Backend: JSON with landmarks
- Backend → Frontend: JSON with predictions
- Latency: ~30-50ms per frame (at 30 FPS)

**Example Flow**:
```javascript
// Frontend sends
{
  "hand_landmarks": [0.5, 0.4, ...],
  "face_landmarks": [0.3, 0.5, ...],
  "frame_id": 100
}

// Backend responds
{
  "frame_id": 100,
  "gesture": "HELLO",
  "sentiment": "happy",
  "translation": "Hello.",
  "confidence": 0.85,
  "confidence_label": "Confident",
  "timestamp": "2026-02-01T10:30:45.123456"
}
```

### Error Handling

**Invalid Landmarks**:
```json
{
  "error": "Missing landmarks",
  "frame_id": 50
}
```

**Connection Issues**:
- WebSocket auto-reconnects after 3 seconds
- Check browser console for detailed errors

---

## 📊 Dataset

### Dummy Dataset (Current)

**Location**: `dataset/dummy_isl_dataset.csv`

**Schema**:
```csv
gesture_label,sentiment,sentence_type,hand_landmarks,face_landmarks,sequence_id
HELLO,neutral,statement,"[0.5, 0.4, ...]","[0.3, 0.5, ...]",HELLO_0
THANK_YOU,happy,question,"[0.6, 0.3, ...]","[0.4, 0.6, ...]",THANK_YOU_1
...
```

**Statistics**:
- Total Samples: 1,000
- Gestures: 10 unique
- Sentiments: 4 unique (neutral, happy, angry, questioning)
- Sentence Types: 3 unique (statement, question, emphasis)
- Samples per Gesture: 100
- Dimensions: 63 (hand) + 60 (face) = 123

### Generating New Dataset

```bash
cd backend
python generate_dataset.py
```

**Output**:
```
ISL Translator - Dummy Dataset Generator
============================================================

Generating synthetic ISL landmark dataset...
This data mimics real MediaPipe output for testing.

  Generating 100 samples for gesture: HELLO
  Generating 100 samples for gesture: THANK_YOU
  ...

✓ Dataset generation successful!

Dataset Statistics:
  Total samples: 1000
  Gestures: ['BAD', 'FOOD', 'GOOD', 'HAPPY', 'HELLO', 'NO', 'SAD', 'THANK_YOU', 'WATER', 'YES']
  Sentiments: ['angry', 'happy', 'neutral', 'questioning']
  Sentence types: ['emphasis', 'question', 'statement']
```

### Future: Real Dataset

To train the system with real data:

1. **Collect Video**: ISL speakers performing gestures
2. **Extract Landmarks**: Use MediaPipe to extract hand + face landmarks
3. **Annotate**: Label gesture, sentiment, sentence type
4. **Format**: Convert to CSV/JSON
5. **Train**: Use ML pipeline to train LSTM/Transformer
6. **Evaluate**: Validate on held-out test set

**Estimated Requirements**:
- 50+ unique gestures
- 5-10 different signers
- 100-500 samples per gesture per signer
- **Total**: 50,000-250,000 samples

---

## 🔮 Future Enhancements

### Short Term (1-2 months)
- [ ] Add LSTM model for temporal sequences
- [ ] Expand gesture vocabulary to 25+ gestures
- [ ] Collect real data from 5 signers
- [ ] Improve grammar rules with linguistic experts

### Medium Term (3-6 months)
- [ ] Implement Transformer architecture
- [ ] Multi-task learning optimization
- [ ] Add text-to-speech (accessibility)
- [ ] Mobile web app (Progressive Web App)

### Long Term (6-12 months)
- [ ] Production dataset (1000+ gestures, 50+ signers)
- [ ] Continuous gesture recognition
- [ ] Smart glasses/AR integration
- [ ] Open-source release & community contributions

### ML Roadmap

**Current**: Rule-based dummy classification

**Phase 1**: LSTM Baseline
```python
Input (123) → LSTM(128) → Dense(64) → Output (17)
Expected accuracy: 80-85%
Latency: 15-20ms
```

**Phase 2**: Transformer Multi-Task
```python
Input (123) → Transformer → [Gesture | Sentiment | Type]
Expected accuracy: 90-95%
Latency: 25-30ms
```

**Phase 3**: Seq2Seq Grammar
```python
Gestures → Encoder → Decoder → English Sentence
Handles grammar reconstruction automatically
```

---

## 🐛 Troubleshooting

### Issue: "Cannot access webcam"
**Solution**:
1. Check browser permissions (Settings → Privacy)
2. Allow camera access for localhost
3. Try different browser (Chrome is most tested)
4. Ensure no other app is using camera

### Issue: "Loading MediaPipe models..." stuck
**Solution**:
1. Check internet connection (models download ~60 MB)
2. Clear browser cache (Ctrl+Shift+Delete)
3. Try incognito/private window
4. Check browser console (F12) for errors

### Issue: Backend connection failed
**Solution**:
1. Verify FastAPI running: `http://localhost:8000/docs`
2. Check backend logs for errors
3. Ensure ports 8000 and 8080 are not in use
4. On Windows: Try disabling firewall temporarily

### Issue: No landmarks detected
**Solution**:
1. Ensure good lighting
2. Position hands/face clearly in frame
3. Move closer to camera
4. Check canvas overlay shows you in the frame

### Issue: Slow inference (>100ms per frame)
**Solution**:
1. Close other browser tabs
2. Reduce video resolution (settings in getUserMedia)
3. Check CPU usage (Task Manager)
4. Update GPU drivers (if using GPU acceleration)

### Debug Mode

**Frontend**: Open browser console (F12)
```javascript
// Check WebSocket connection
console.log(state.ws);

// Check MediaPipe models
console.log(state.handDetector, state.faceDetector);

// Check last prediction
console.log(state.lastPrediction);
```

**Backend**: Enable debug logging
```python
# In main.py
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## 📚 References

### Documentation
- [ISL Architecture Doc](docs/architecture.md) - Detailed system design
- [MediaPipe Official](https://mediapipe.dev/) - Computer vision library
- [FastAPI Docs](https://fastapi.tiangolo.com/) - Backend framework

### Related Papers
- "Deep Learning Approaches for Indian Sign Language Recognition" - IEEE 2023
- "Multi-Modal Fusion for Sign Language Recognition" - ACM 2022
- "Attention Is All You Need" (Transformer) - Vaswani et al., 2017

### ISL Resources
- Indian Sign Language Dictionary (Ministry of Social Justice)
- IESL (Indian English Sign Language) Standards
- ISL Research at universities across India

### ML Frameworks
- [TensorFlow](https://www.tensorflow.org/) - Google's ML framework
- [PyTorch](https://pytorch.org/) - Facebook's ML framework
- [Keras](https://keras.io/) - High-level API

---

## 📝 Notes for Viva

### Key Points to Explain

1. **Why Multi-Modal?**
   - ISL is inherently multi-modal
   - Hands carry primary meaning
   - Face carries emotional context and grammar

2. **Real-Time Processing**
   - WebRTC captures video
   - MediaPipe extracts landmarks (~20ms)
   - WebSocket sends to backend
   - Backend inference + response (~30ms total)

3. **Grammar Awareness**
   - ISL follows SOV word order
   - Non-manual markers (facial expressions)
   - Rule-based mapping to English

4. **Modular Architecture**
   - Easy to swap dummy model for real LSTM/Transformer
   - Separate concerns (frontend/backend)
   - Extensible gesture vocabulary

5. **Dataset & Training**
   - Currently using synthetic data
   - Future: Real dataset with 50+ signers
   - LSTM or Transformer architecture for production

---

## 📄 License

This project is released under the **MIT License** for academic and research purposes.

```
Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software...
```

---

## 👥 Contributors

**Current**: Solo prototype development  
**Future**: Open for contributions

### How to Contribute
1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📞 Support & Contact

For issues, questions, or suggestions:

1. **Check Troubleshooting** section above
2. **Check Browser Console** (F12) for errors
3. **Check Backend Logs** for server-side issues
4. **Create Issue** on project repository

---

## 🎓 Academic Use

This project is suitable for:
- ✅ MCA/M.Tech Final Project
- ✅ Research & Development
- ✅ Proof-of-Concept Demo
- ✅ Educational Purpose

**Citation** (if used in research):
```bibtex
@software{isl_translator_2026,
  title={Multi-Modal ISL Translator with Sentiment and Grammar Awareness},
  author={Research Team},
  year={2026},
  url={https://github.com/your-repo/isl-translator}
}
```

---

**Last Updated**: February 1, 2026  
**Version**: 0.1.0  
**Status**: Active Development
