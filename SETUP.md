# ISL Translator - Complete Setup Guide

## 🎯 Quick Summary

This guide walks you through setting up and running the ISL Translator prototype from scratch.

**Total Time**: ~15-20 minutes  
**Difficulty**: Beginner-Friendly

---

## ✅ Prerequisites Checklist

Before starting, ensure you have:

- [ ] **Python 3.8+** installed
  - Check: `python --version` in terminal
  - Download: https://www.python.org/downloads/
  
- [ ] **Modern Web Browser** (Chrome/Firefox/Edge)
  - With webcam support
  - JavaScript enabled
  
- [ ] **Webcam** connected and working
  - Test in any video app
  
- [ ] **Text Editor or IDE**
  - VS Code (recommended), Sublime, PyCharm, etc.
  
- [ ] **Internet Connection**
  - For downloading MediaPipe models (~60 MB)

---

## 📦 Step 1: Prepare Backend Environment

### 1.1 Open Terminal/Command Prompt

**Windows**:
- Press `Win + R`, type `cmd`, press Enter

**macOS/Linux**:
- Open Terminal app

### 1.2 Navigate to Backend Directory

```bash
cd "path/to/isl-multimodal-translator/backend"
```

**Example**:
```bash
# Windows
cd C:\Users\YourName\Documents\isl-multimodal-translator\backend

# macOS/Linux
cd ~/Documents/isl-multimodal-translator/backend
```

### 1.3 Create Virtual Environment (Recommended)

A virtual environment isolates project dependencies.

```bash
# Create virtual environment named 'venv'
python -m venv venv

# Activate it
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

**You should see** `(venv)` at the start of your terminal line.

### 1.4 Install Dependencies

```bash
pip install -r requirements.txt
```

**Expected output**:
```
Successfully installed fastapi-0.104.1 uvicorn-0.24.0 numpy-1.24.3 pandas-2.0.3 ...
```

### 1.5 Generate Dummy Dataset

```bash
python generate_dataset.py
```

**Expected output**:
```
ISL Translator - Dummy Dataset Generator
============================================================

Generating synthetic ISL landmark dataset...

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

✅ **Backend is now ready!**

---

## 🌐 Step 2: Start Backend Server

Still in the backend directory with venv activated:

```bash
python main.py
```

**Expected output**:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

**Important**:
- ✅ Keep this terminal window open and running
- ✅ Do NOT close it while using the app
- ✅ The backend is now listening on port 8000

### Verify Backend is Running

Open browser and visit: `http://localhost:8000/docs`

You should see interactive API documentation.

---

## 🌐 Step 3: Start Frontend Server

### 3.1 Open a NEW Terminal Window

**Do NOT close the backend terminal!**

### 3.2 Navigate to Frontend Directory

```bash
cd "path/to/isl-multimodal-translator/frontend"
```

### 3.3 Start HTTP Server

**Option A: Python 3 (Recommended)**
```bash
python -m http.server 8080
```

**Option B: Python 2**
```bash
python -m SimpleHTTPServer 8080
```

**Option C: Node.js (if you have it)**
```bash
# Install once (if needed)
npm install -g live-server

# Then run
live-server --port=8080
```

**Expected output**:
```
Serving HTTP on 0.0.0.0 port 8080 ...
```

**Important**:
- ✅ Keep this terminal window open
- ✅ The frontend is now on port 8080

---

## 🎮 Step 4: Launch Web Application

### 4.1 Open Web Browser

Navigate to: **`http://localhost:8080`**

### 4.2 Wait for Models to Load

You should see:
- ISL Translator header
- "Loading MediaPipe models..." message
- After 3-5 seconds: "Ready - Click Start Translation"

⏳ **This is normal - MediaPipe is downloading models from CDN**

### 4.3 Allow Camera Access

Browser will ask: "localhost wants to access your camera"
- Click **"Allow"** or **"Allow Always"**

If you don't see this:
1. Check browser settings (Settings → Privacy → Camera)
2. Ensure camera is not blocked
3. Try a different browser

---

## ▶️ Step 5: Start Real-Time Translation

### 5.1 Click "Start Translation" Button

The application should now:
- ✅ Show live webcam feed
- ✅ Display skeleton overlay (hand + face landmarks)
- ✅ Extract and send landmarks to backend
- ✅ Display predictions in real-time

### 5.2 Perform ISL Gestures

Try these hand movements:
- **Wave** (should detect as HELLO)
- **Thumbs up** (should detect as GOOD)
- **Thumbs down** (should detect as BAD)
- **Nod** (should affect sentiment/sentence type)

### 5.3 Observe Output

Right side of screen shows:
- **Translation**: Large text of the predicted text
- **Gesture**: Recognized hand movement (HELLO, GOOD, etc.)
- **Sentiment**: Emotional context (happy, neutral, etc.)
- **Sentence Type**: Grammar type (statement, question, emphasis)
- **Confidence**: How sure the system is (0-100%)
- **Real-Time Stats**: Frames processed, inference time, landmarks detected

---

## 🛑 Step 6: Stop & Clean Up

### 6.1 Stop Translation (in browser)

Click **"Stop Translation"** button in web app.

### 6.2 Stop Servers (in terminals)

**Frontend terminal**:
```bash
# Press Ctrl + C
```

**Backend terminal**:
```bash
# Press Ctrl + C
```

Both should show:
```
KeyboardInterrupt
^C
```

### 6.3 Deactivate Virtual Environment (Optional)

```bash
deactivate
```

✅ **You're done!**

---

## 🔄 Running Again Later

Next time you want to run the app:

### Terminal 1 (Backend):
```bash
cd backend
source venv/bin/activate  # macOS/Linux
# or
venv\Scripts\activate     # Windows
python main.py
```

### Terminal 2 (Frontend):
```bash
cd frontend
python -m http.server 8080
```

### Browser:
```
http://localhost:8080
```

---

## 🐛 Common Issues & Solutions

### Issue 1: "Cannot find Python"
**Solution**:
```bash
# Check if Python is installed
python --version

# If not, download from https://www.python.org/
# Make sure to check "Add Python to PATH" during install
```

### Issue 2: "ModuleNotFoundError: No module named 'fastapi'"
**Solution**:
```bash
# Ensure venv is activated and requirements installed
pip install -r requirements.txt
```

### Issue 3: "Cannot access camera"
**Solution**:
1. Allow camera in browser settings
2. Check if another app is using camera
3. Restart browser
4. Try different browser

### Issue 4: "Backend connection lost"
**Solution**:
1. Verify backend terminal shows "Uvicorn running..."
2. Check http://localhost:8000/docs in browser
3. Restart both backend and frontend
4. Check firewall settings

### Issue 5: "MediaPipe models loading stuck"
**Solution**:
1. Check internet connection (models are ~60 MB)
2. Clear browser cache (Ctrl+Shift+Delete)
3. Try incognito window
4. Wait up to 10 seconds

### Issue 6: Predictions seem random
**This is expected** - It's a dummy prototype!
- The rule-based classifier randomly assigns predictions
- Real LSTM/Transformer model will improve accuracy
- System is for architectural demonstration, not production

---

## 📊 What's Happening Behind the Scenes

### 1. Frontend (Browser)
```
Webcam → MediaPipe Extract Landmarks → Normalize to [0,1]
                ↓
        Send via WebSocket to Backend
```

### 2. Backend (FastAPI)
```
Receive Landmarks → Extract Statistics
                ↓
        Apply Rule-Based Classifier
                ↓
        Apply Grammar Rules
                ↓
        Send JSON Response
```

### 3. Frontend (Display)
```
Receive JSON → Update UI
            ↓
        Display Translation & Confidence
            ↓
        Draw Landmarks on Canvas
```

---

## 📝 Project Files Explained

### Frontend Files
- **index.html**: Main web page structure
- **styles.css**: UI styling (colors, layout, animations)
- **app.js**: JavaScript application logic (landmark extraction, WebSocket, UI updates)

### Backend Files
- **main.py**: FastAPI server with WebSocket endpoint
- **dummy_model.py**: Rule-based classification logic (gesture, sentiment, sentence type)
- **grammar_rules.py**: ISL → English text generation rules
- **dataset_generator.py**: Creates dummy training dataset
- **requirements.txt**: Python dependencies

### Configuration Files
- **setup_verify.py**: Script to verify installation

---

## 🎓 Understanding the System

### Multi-Modal Feature Extraction

**Hand Landmarks** (21 points):
```
Input: Video frame with hand
Output: 21 joint coordinates (x, y, z)
Example: [0.5, 0.4, 0.6, 0.51, 0.39, 0.61, ...]
```

**Face Landmarks** (selected ~20 regions):
```
Input: Video frame with face
Output: ~20 key facial regions (x, y, z)
Example: [0.3, 0.5, 0.2, 0.31, 0.52, 0.19, ...]
```

**Combined** → 123-dimensional feature vector

### Prediction Output

The system predicts:
1. **Gesture**: Which sign (HELLO, THANK_YOU, etc.)
2. **Sentiment**: Emotion (happy, neutral, angry, questioning)
3. **Sentence Type**: Grammar type (statement, question, emphasis)
4. **Translation**: English text with grammar applied

---

## 📚 Next Steps After Setup

### 1. Explore the Code
- Open `frontend/app.js` to understand landmark extraction
- Open `backend/dummy_model.py` to see classification logic
- Open `backend/grammar_rules.py` to see text generation

### 2. Modify Gestures
- Add new gestures in `backend/dummy_model.py`
- Update vocabulary in `backend/grammar_rules.py`
- Regenerate dataset

### 3. Test API Directly
```bash
curl -X GET http://localhost:8000/model_info
```

### 4. Read Documentation
- See `README.md` for comprehensive guide
- See `docs/architecture.md` for technical details

### 5. Implement Real Model (Future)
- Train LSTM model with real data
- Replace `dummy_model.py` with trained model
- No frontend changes needed!

---

## 🆘 Getting Help

### 1. Check Browser Console
```
Press F12 → Console tab → Look for errors
```

### 2. Check Backend Logs
```
Look at backend terminal for error messages
```

### 3. Verify System Status
```bash
# In project root directory
python setup_verify.py
```

### 4. Read Troubleshooting Section
- See `README.md` for more detailed troubleshooting

---

## ✅ Verification Checklist

Before you start, verify:

- [ ] Python 3.8+ installed
- [ ] Backend dependencies installed (`pip install -r requirements.txt`)
- [ ] Dataset generated (`python generate_dataset.py`)
- [ ] Backend running (`python main.py` on port 8000)
- [ ] Frontend running (`python -m http.server 8080`)
- [ ] Browser accessible at `http://localhost:8080`
- [ ] Camera permission granted
- [ ] MediaPipe models loaded (wait 3-5 seconds)
- [ ] Can see webcam feed
- [ ] Getting predictions on screen

---

## 🎯 Success Criteria

You'll know everything is working when:

1. ✅ Browser shows ISL Translator UI
2. ✅ "Start Translation" button is clickable
3. ✅ Clicking it shows real-time webcam feed
4. ✅ Skeleton overlay appears (green dots and lines)
5. ✅ Right panel shows changing predictions
6. ✅ Translation text updates in real-time
7. ✅ Confidence scores appear (0-100%)
8. ✅ Statistics update (frames, inference time, landmarks)

---

## 📞 Quick Reference

| What | Command | Port |
|------|---------|------|
| Start Backend | `python main.py` | 8000 |
| Start Frontend | `python -m http.server 8080` | 8080 |
| View App | http://localhost:8080 | - |
| View API Docs | http://localhost:8000/docs | - |
| Generate Dataset | `python generate_dataset.py` | - |
| Verify Setup | `python setup_verify.py` | - |

---

## 🚀 You're All Set!

Congratulations! You've successfully set up the ISL Translator prototype.

**Happy Testing!** 🎉

For detailed information about the system, see [README.md](README.md) and [docs/architecture.md](docs/architecture.md).

---

**Last Updated**: February 1, 2026  
**Version**: 0.1.0
