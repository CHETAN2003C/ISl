"""
ISL Translator Backend - FastAPI Server

Multi-Modal ISL Translation API with real-time WebSocket support.

Architecture:
- Receives: Live MediaPipe landmarks (hand + face) from frontend
- Processes: Multi-modal feature extraction and classification
- Returns: Gesture, sentiment, sentence type, and translated text

Modules:
- dummy_model: Multi-modal gesture/sentiment/sentence classification
- grammar_rules: Grammar-aware text generation
- dataset_generator: Synthetic training data (for reference)
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import json
from datetime import datetime

from dummy_model import predict
from grammar_rules import apply_isl_grammar, format_output


# ============================================================================
# LIFESPAN (replaces deprecated @app.on_event)
# ============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup and shutdown events."""
    print("=" * 60)
    print("ISL Translator Backend Started")
    print("=" * 60)
    print("Endpoints:")
    print("  - REST API: http://localhost:8000")
    print("  - WebSocket: ws://localhost:8000/ws")
    print("  - API Docs: http://localhost:8000/docs")
    print("=" * 60)
    yield
    print("ISL Translator Backend Shutdown")


# Initialize FastAPI app
app = FastAPI(
    title="ISL Translator API",
    description="Multi-Modal Indian Sign Language Translation with Sentiment & Grammar Awareness",
    version="0.1.0",
    lifespan=lifespan
)

# Enable CORS for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production: specify exact origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ============================================================================
# REQUEST/RESPONSE MODELS
# ============================================================================

class LandmarkInput(BaseModel):
    """
    Multi-modal input from frontend.
    
    hand_landmarks: 21 joints × 3 (x, y, z) = 63 dimensions
    face_landmarks: ~20 regions × 3 (x, y, z) = 60 dimensions
    """
    hand_landmarks: List[float]
    face_landmarks: List[float]
    face_expression: Optional[dict] = None
    frame_id: Optional[int] = None


class PredictionOutput(BaseModel):
    """
    Prediction output with gesture, sentiment, sentence type, and translation.
    """
    gesture: str
    sentiment: str
    sentence_type: str
    translation: str
    confidence: float
    confidence_label: str
    timestamp: str


# ============================================================================
# REST ENDPOINTS
# ============================================================================

@app.get("/")
async def root():
    """Health check and API info."""
    return {
        "status": "running",
        "api": "ISL Translator",
        "version": "0.1.0",
        "endpoints": [
            "POST /predict - Single frame prediction",
            "POST /batch_predict - Batch prediction",
            "WS /ws - WebSocket for real-time streaming",
            "GET /model_info - Model information"
        ]
    }


@app.get("/model_info")
async def model_info():
    """Get information about the current model."""
    return {
        "model_type": "Temporal Gesture Model with Rule-Based Sentiment/Grammar",
        "architecture": "Multi-modal fusion with short-window temporal gesture classification and stability smoothing",
        "input_dimensions": {
            "hand_landmarks": 63,
            "face_landmarks": 60,
            "gesture_feature_vector": 381,
            "temporal_window": 5,
            "total": 123
        },
        "output_classes": {
            "gestures": [
                "HELLO", "YES", "NO", "BYE", "GOOD", "BAD"
            ],
            "sentiments": ["neutral", "happy", "angry", "questioning"],
            "sentence_types": ["statement", "question", "emphasis"]
        },
        "features": [
            "Landmark normalization and motion feature extraction",
            "Temporal gesture classification over a 5-frame window",
            "Prediction smoothing for stable output",
            "Grammar-aware text generation",
            "Real-time inference",
            "WebSocket streaming support"
        ],
        "detects": {
            "gesture": "hand movement and shape over a short temporal window",
            "sentiment": "face-landmark expression statistics",
            "sentence_type": "combined hand + face stability and expression cues"
        },
        "future_models": [
            "LSTM-based temporal modeling",
            "Transformer architecture",
            "Multi-task learning",
            "Sequence-to-sequence grammar reconstruction"
        ]
    }


@app.post("/predict", response_model=PredictionOutput)
async def predict_gesture(data: LandmarkInput):
    """
    Single frame prediction endpoint.
    
    Takes hand + face landmarks and returns:
    - Gesture classification
    - Sentiment detection
    - Sentence type
    - Grammar-aware translation
    
    Args:
        data: Landmark input with hand and face coordinates
    
    Returns:
        PredictionOutput: Prediction result with translation
    """
    
    # Call dummy model for inference
    result = predict(data.hand_landmarks, data.face_landmarks, data.face_expression)
    
    # Apply grammar rules for text generation
    translation = apply_isl_grammar(
        gesture=result["gesture"],
        sentence_type=result["sentence_type"],
        sentiment=result["sentiment"]
    )
    
    # Format output for frontend
    output = {
        "gesture": result["gesture"],
        "sentiment": result["sentiment"],
        "sentence_type": result["sentence_type"],
        "translation": translation,
        "confidence": result["confidence"],
        "confidence_label": get_confidence_label(result["confidence"]),
        "timestamp": datetime.now().isoformat()
    }
    
    return output


@app.post("/batch_predict")
async def batch_predict(batch_data: List[LandmarkInput]):
    """
    Batch prediction endpoint for processing multiple frames.
    
    Useful for processing video clips or sequences.
    
    Args:
        batch_data: List of landmark inputs (max 100 frames)
    
    Returns:
        dict: Batch results with predictions for each frame
    """
    
    # Limit batch size to prevent memory exhaustion
    if len(batch_data) > 100:
        batch_data = batch_data[:100]
    
    results = []
    
    for data in batch_data:
        result = predict(data.hand_landmarks, data.face_landmarks, data.face_expression)
        
        translation = apply_isl_grammar(
            gesture=result["gesture"],
            sentence_type=result["sentence_type"],
            sentiment=result["sentiment"]
        )
        
        results.append({
            "frame_id": data.frame_id,
            "gesture": result["gesture"],
            "sentiment": result["sentiment"],
            "sentence_type": result["sentence_type"],
            "translation": translation,
            "confidence": result["confidence"]
        })
    
    return {
        "batch_size": len(batch_data),
        "predictions": results,
        "timestamp": datetime.now().isoformat()
    }


# ============================================================================
# WEBSOCKET ENDPOINT (Real-Time Streaming)
# ============================================================================

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """
    WebSocket endpoint for real-time streaming prediction.
    
    Maintains persistent connection with frontend.
    Receives landmarks at high frequency (e.g., 30 FPS)
    Sends predictions in real-time.
    
    Protocol:
    - Frontend → Backend: JSON with hand_landmarks, face_landmarks
    - Backend → Frontend: JSON with gesture, sentiment, translation
    """
    
    await websocket.accept()
    frame_counter = 0
    
    try:
        while True:
            # Receive landmark data from frontend
            data = await websocket.receive_text()
            frame_counter += 1
            
            # Parse JSON safely — malformed data should not crash the loop
            try:
                landmark_data = json.loads(data)
            except json.JSONDecodeError:
                await websocket.send_json({
                    "error": "Invalid JSON",
                    "frame_id": frame_counter
                })
                continue
            
            try:
                # Extract landmarks
                hand_landmarks = landmark_data.get("hand_landmarks", [])
                face_landmarks = landmark_data.get("face_landmarks", [])
                face_expression = landmark_data.get("face_expression", None)
                hand_detected = bool(landmark_data.get("hand_detected", False))
                face_detected = bool(landmark_data.get("face_detected", False))

                if not isinstance(hand_landmarks, list) or not isinstance(face_landmarks, list):
                    await websocket.send_json({
                        "error": "Invalid landmark format",
                        "frame_id": frame_counter
                    })
                    continue

                if len(hand_landmarks) == 0 or not hand_detected:
                    await websocket.send_json({
                        "error": "No hand sign detected",
                        "frame_id": frame_counter
                    })
                    continue

                # Convert values safely to float to avoid runtime crashes
                try:
                    hand_landmarks = [float(value) for value in hand_landmarks]
                    face_landmarks = [float(value) for value in face_landmarks]
                except (TypeError, ValueError):
                    await websocket.send_json({
                        "error": "Non-numeric landmark values",
                        "frame_id": frame_counter
                    })
                    continue

                # Run inference
                result = predict(hand_landmarks, face_landmarks, face_expression)

                # Generate translation
                translation = apply_isl_grammar(
                    gesture=result["gesture"],
                    sentence_type=result["sentence_type"],
                    sentiment=result["sentiment"]
                )

                # Send prediction back to frontend
                response = {
                    "frame_id": frame_counter,
                    "gesture": result["gesture"],
                    "sentiment": result["sentiment"],
                    "sentence_type": result["sentence_type"],
                    "translation": translation,
                    "confidence": result["confidence"],
                    "confidence_label": get_confidence_label(result["confidence"]),
                    "timestamp": datetime.now().isoformat()
                }

                await websocket.send_json(response)
            except Exception as frame_error:
                await websocket.send_json({
                    "error": f"Frame processing failed: {str(frame_error)}",
                    "frame_id": frame_counter
                })
                continue

    except WebSocketDisconnect:
        # Normal client disconnect — no error, no attempt to re-close
        print(f"Client disconnected after {frame_counter} frames")
    except Exception as e:
        print(f"WebSocket error: {e}")
        try:
            await websocket.close(code=1011)
        except Exception:
            pass  # Socket may already be closed


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_confidence_label(confidence: float) -> str:
    """Convert confidence score to human-readable label."""
    if confidence >= 0.9:
        return "Very confident"
    elif confidence >= 0.7:
        return "Confident"
    elif confidence >= 0.5:
        return "Moderate confidence"
    else:
        return "Low confidence"


# ============================================================================
# STARTUP/SHUTDOWN EVENTS
# ============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
