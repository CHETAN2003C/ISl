# Models Directory - Future ML Models

This directory is reserved for trained machine learning models.

## Current Status (Prototype)
The system uses **rule-based classification** (see `../backend/dummy_model.py`).

## Future Models to Implement

### 1. LSTM-based Gesture Classifier
**File**: `lstm_model.h5`
```python
# Model Architecture
Input Layer: 123 dimensions (hand + face landmarks)
  ↓
LSTM Layer: 128 units, return_sequences=True
  ↓
LSTM Layer: 64 units
  ↓
Dense Layer: 128 units, ReLU activation
  ↓
Dropout: 0.3
  ↓
Output Layer: 17 units (10 gestures + 4 sentiments + 3 sentence types)
```

### 2. Transformer-based Multi-Task Model
**File**: `transformer_model.h5`
```python
# Multi-Head Attention Architecture
Positional Encoding
  ↓
Multi-Head Attention (8 heads)
  ↓
Feed-Forward Network
  ↓
Layer Normalization
  ↓
[Gesture Head] → 10 units
[Sentiment Head] → 4 units
[Sentence Type Head] → 3 units
```

### 3. Sequence-to-Sequence Grammar Model
**File**: `seq2seq_grammar.h5`
```python
# Encoder-Decoder Architecture
Encoder: LSTM/Transformer processes gesture sequence
Decoder: Generates English sentence with proper grammar
```

## Model Training Pipeline

```bash
# 1. Generate dataset
python ../backend/dataset_generator.py

# 2. Train LSTM model
python train_lstm.py --dataset ../dataset/dummy_isl_dataset.csv

# 3. Evaluate model
python evaluate_model.py --model lstm_model.h5

# 4. Deploy to backend
cp lstm_model.h5 ../backend/models/
```

## Hyperparameters

### LSTM Training
- Optimizer: Adam (lr=0.001)
- Loss: Categorical Crossentropy
- Batch Size: 32
- Epochs: 100
- Validation Split: 0.2

### Transformer Training
- Optimizer: Adam (lr=0.0001)
- Loss: Multi-task loss (weighted sum)
- Batch Size: 16
- Epochs: 50
- Dropout: 0.1

## Performance Benchmarks

| Model | Latency | Accuracy | Size |
|-------|---------|----------|------|
| Rule-Based | <5ms | N/A | N/A |
| LSTM | 15-20ms | 85-90% | 2-3MB |
| Transformer | 25-30ms | 92-95% | 10-15MB |

## Integration Steps

1. **Train model** on real dataset
2. **Save to TensorFlow/PyTorch format**
3. **Load in FastAPI backend**:
   ```python
   import tensorflow as tf
   model = tf.keras.models.load_model('lstm_model.h5')
   
   def predict(hand_landmarks, face_landmarks):
       features = np.concatenate([hand_landmarks, face_landmarks])
       output = model.predict(features)
       return parse_output(output)
   ```
4. **Test with frontend**
5. **Deploy to production**

## Dataset Requirements for Training

- **Minimum**: 1000 samples (100 per gesture)
- **Recommended**: 10,000 samples (1000 per gesture)
- **Production**: 50,000+ samples (5000 per gesture, 5+ signers)

## Resources

- TensorFlow Tutorial: https://www.tensorflow.org/tutorials/sequences/time_series
- PyTorch LSTM Guide: https://pytorch.org/tutorials/beginner/nlp/sequence_models_tutorial.html
- Transformer Architecture: https://arxiv.org/abs/1706.03762

---

**Note**: This is a research prototype. Models added here will be placeholder templates until real training data becomes available.
