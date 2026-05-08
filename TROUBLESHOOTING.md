# ISL Translator - Troubleshooting Guide

## Camera Initialization Error: "unable to start camera"

### Problem
The application shows "Initialization Failed: Camera Error" when trying to start translation.

### Root Causes & Solutions

#### 1. **MediaPipe Library Not Loading**
**Symptoms:**
- Console shows `window.HandLandmarker is undefined`
- Status shows "MediaPipe Error: Failed to load MediaPipe models"

**Fixes:**
1. Clear browser cache: `Ctrl+Shift+Delete`
2. Refresh page: `Ctrl+F5` (hard refresh)
3. Check internet connection (CDN needs to download ~50MB)
4. Wait 5-10 seconds after page load for models to download
5. Open browser console (`F12 → Console`) and look for:
   - `✓ MediaPipe loaded successfully` (good)
   - Network errors for `*.wasm` files (bad - CDN issue)

#### 2. **Camera Permission Denied**
**Symptoms:**
- Browser permission popup appears, user clicks "Block"
- Status shows "Camera permission denied"

**Fixes:**
1. Click the lock icon next to address bar
2. Find "Camera" setting
3. Change to "Allow"
4. Refresh page and try again

#### 3. **No Camera Detected**
**Symptoms:**
- Status shows "No camera found"
- No camera connected or disabled

**Fixes:**
1. Check device has webcam
2. Run Windows diagnostic:
   - Settings → Privacy → Camera → Check devices
3. Try different browser (Firefox, Edge, etc.)
4. Restart computer

#### 4. **Backend Connection Failed**
**Symptoms:**
- Status shows "Backend connection lost"
- No predictions appear after clicking "Start Translation"

**Fixes:**
1. Check backend is running:
   - Open terminal in backend folder
   - Run: `python -m uvicorn main:app --host 127.0.0.1 --port 8001 --reload`
   - Look for: `Application startup complete`
2. Verify port 8001 is open:
   - Run: `netstat -ano | findstr :8001`
3. Check frontend config matches backend port:
   - In `frontend/app.js`, verify:
   ```javascript
   WS_URL: 'ws://localhost:8001/ws'
   ```

### Step-by-Step Debugging

**Step 1: Open Browser Console**
```
Press F12 → Click "Console" tab
```
Look for messages like:
- `✓ MediaPipe loaded successfully` (good)
- `❌ Initialization failed` (bad - read error message)
- `Status: [ready] Ready - Click "Start Translation"` (good)

**Step 2: Check Each Component**

Check 1: MediaPipe Loading
```javascript
// In console, run:
console.log(window.HandLandmarker ? '✓ Loaded' : '✗ Not loaded');
console.log(window.FaceLandmarker ? '✓ Loaded' : '✗ Not loaded');
```

Check 2: Video Element
```javascript
// In console, run:
const video = document.getElementById('video');
console.log(video ? '✓ Found' : '✗ Not found');
console.log(video?.srcObject ? '✓ Stream' : '✗ No stream');
```

Check 3: WebSocket Connection
```javascript
// In console, run:
console.log(state.ws?.readyState); // 0=connecting, 1=open, 2=closing, 3=closed
```

**Step 3: Test Backend Directly**

Open terminal and test:
```bash
# Test REST endpoint
curl http://localhost:8001/docs

# Should open API documentation page
```

### Common Scenarios

| Scenario | Symptoms | Fix |
|----------|----------|-----|
| First page load | Takes 10+ seconds | Normal - waiting for CDN models (~50MB) |
| Camera permission popup gone | Can't grant permission | Check browser settings or try different browser |
| Video plays but no predictions | Framerate OK but backend not responding | Check backend is on port 8001 |
| Real-time lag/slow predictions | High "Inference Time" (>500ms) | Normal for dummy classifier, will improve with real ML model |

### Verification Checklist

- [ ] Browser console shows "✓ MediaPipe loaded successfully"
- [ ] Status badge shows green "Ready - Click 'Start Translation'"
- [ ] Camera permission granted (no popup)
- [ ] "Start Translation" button is clickable
- [ ] Video canvas shows your face (moving rectangle)
- [ ] Backend console shows:
  ```
  Waiting for application startup.
  ============================================================
  ISL Translator Backend Started
  Application startup complete.
  ```
- [ ] WebSocket connection shows `ReadyState: 1` (open) in console

### Still Not Working?

1. **Collect Diagnostics**
   - Take screenshot of browser console
   - Take screenshot of backend terminal
   - Note exact error message

2. **Reset Everything**
   ```bash
   # Kill background servers
   taskkill /F /IM python.exe
   
   # Kill browser and clear cache
   # Then restart everything
   ```

3. **Check Ports**
   ```bash
   # Backend should be on 8001
   netstat -ano | findstr :8001
   
   # Frontend should be on 8080
   netstat -ano | findstr :8080
   ```

4. **Re-download Dependencies**
   ```bash
   cd backend
   pip install --upgrade -r requirements.txt
   ```

### Advanced Debug Mode

Add this to browser console to enable verbose logging:

```javascript
// Enable detailed console logging
state.DEBUG = true;

// Re-run initialization
location.reload();
```

### Contact Information

If issue persists:
1. Check the architecture docs: `docs/architecture.md`
2. Review frontend code: `frontend/app.js` (look for console.log statements)
3. Review backend logs: Terminal where you ran uvicorn
4. Check network tab in browser DevTools (F12 → Network)

---

**Last Updated:** Latest Session  
**Working Ports:** Backend: 8001 | Frontend: 8080
