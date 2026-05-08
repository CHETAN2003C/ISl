# ISL Translator - System Setup & Configuration

## Running the System

### Quick Start (3 Steps)

**Terminal 1: Backend Server**
```bash
cd backend
python -m uvicorn main:app --host 127.0.0.1 --port 8001 --reload
```
Expected output:
```
INFO:     Uvicorn running on http://127.0.0.1:8001 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

**Terminal 2: Frontend Server**
```bash
cd frontend
python -m http.server 8080
```
Expected output:
```
Serving HTTP on 0.0.0.0 port 8080 (http://0.0.0.0:8080/) ...
```

**Browser: Open Application**
- Navigate to: `http://localhost:8080`
- Wait 5-10 seconds for MediaPipe models to load
- Status badge will show "Ready - Click 'Start Translation'"

---

## Port Configuration

### Default Ports
- **Backend:** `127.0.0.1:8001` (FastAPI + WebSocket)
- **Frontend:** `0.0.0.0:8080` (HTTP Server)

### Why Port 8001 Instead of 8000?
Port 8000 may have permissions restrictions on some systems. Port 8001 is the alternative and is already configured in the application.

### Changing Ports

If you need to change ports, update both locations:

1. **Backend:** `backend/main.py` line 351 (or run with `--port` flag)
   ```bash
   python -m uvicorn main:app --host 127.0.0.1 --port 8002 --reload
   ```

2. **Frontend:** `frontend/app.js` line ~70
   ```javascript
   const config = {
       BACKEND_URL: 'http://localhost:8002',
       WS_URL: 'ws://localhost:8002/ws',
       ...
   };
   ```

---

## Verification Checklist

- [ ] Python 3.8+ installed: `python --version`
- [ ] Dependencies installed: Check backend started without errors
- [ ] Backend running: Terminal shows "Application startup complete"
- [ ] Frontend running: Terminal shows "Serving HTTP"
- [ ] Browser opens page: `http://localhost:8080` loads
- [ ] Status badge appears: Green "Ready" message
- [ ] Camera permission: Granted (no red X on status)
- [ ] Predictions display: Shows gesture/sentiment/sentence type

---

## Troubleshooting Quick Links

| Issue | Solution |
|-------|----------|
| "MediaPipe Error" | Clear cache (Ctrl+Shift+Del), hard refresh (Ctrl+F5) |
| "Camera permission denied" | Click lock icon in address bar, allow camera |
| "Backend connection lost" | Verify backend running on port 8001 |
| Port 8001 already in use | Use different port, update both backend and frontend |
| Black screen on page load | Wait 10 seconds for MediaPipe (~50MB download) |

See `TROUBLESHOOTING.md` for detailed solutions.

---

## File Structure Reference

```
isl-multimodal-translator/
├── backend/
│   ├── main.py              # FastAPI server
│   ├── dummy_model.py       # Classifier logic
│   ├── grammar_rules.py     # ISL→English mapping
│   └── requirements.txt     # Python dependencies
├── frontend/
│   ├── index.html           # Web interface
│   ├── app.js               # Main application logic
│   ├── styles.css           # Styling
│   └── config.js            # [REMOVED - use app.js config]
├── dataset/
│   └── dummy_isl_dataset.csv # Synthetic training data
└── docs/
    └── architecture.md      # Technical deep-dive
```

---

## System Requirements

- **Python:** 3.8+
- **Browser:** Chrome/Firefox/Edge (WebRTC support)
- **Camera:** Connected webcam or integrated camera
- **Internet:** Required for MediaPipe CDN (~50MB one-time download)
- **Disk:** ~500MB for virtual environment + dependencies
- **RAM:** 4GB+

---

**Configuration Updated:** Latest Session (Port Changed to 8001)
