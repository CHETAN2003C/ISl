"""
ISL Grammar and Sentence Structure Rules

This module implements grammar-aware text generation from classified gestures.

ISL Grammar Characteristics:
1. Subject-Object-Verb (SOV) order (unlike English SVO)
2. Non-manual markers (facial expressions, head position) convey grammatical meaning
3. Question formation: eyebrow raise + head tilt + raised hand position
4. Emphasis: repeated/sustained hand movement

This is rule-based (prototype). Future: Sequence-to-Sequence grammar model.
"""


# ISL Gesture to English Translation Dictionary
GESTURE_VOCABULARY = {
    "HELLO": "Hello",
    "YES": "Yes",
    "NO": "No",
    "BYE": "Goodbye",
    "GOOD": "Good",
    "BAD": "Bad",
}


# Sentiment enhancement (adds emotional context to translation)
SENTIMENT_MODIFIERS = {
    "neutral": "",
    "happy": " (with joy)",
    "angry": " (angrily)",
    "questioning": " (asking)"
}


def apply_isl_grammar(gesture, sentence_type, sentiment="neutral"):
    """
    Apply ISL grammar rules to translate gesture to English.
    
    Handles:
    - Question formation (adds question mark)
    - Emphasis through repetition
    - Sentiment-aware phrasing
    
    Args:
        gesture (str): Classified gesture (e.g., "HELLO", "YES")
        sentence_type (str): Type of sentence (statement, question, emphasis)
        sentiment (str): Detected sentiment (neutral, happy, angry, questioning)
    
    Returns:
        str: Grammatically correct English translation
    """
    
    # Get base translation
    translation = GESTURE_VOCABULARY.get(gesture, gesture)
    
    # Apply sentence type rules
    if sentence_type == "question":
        translation = f"Is this {translation.lower()}?"
    elif sentence_type == "emphasis":
        # Repeat for emphasis (common in ISL)
        translation = f"{translation}... {translation}!"
    else:  # statement
        translation = translation + "."
    
    # Add sentiment modifier (informational, not changing core meaning)
    if sentiment != "neutral":
        modifier = SENTIMENT_MODIFIERS.get(sentiment, "")
        if modifier:
            # Insert modifier before punctuation
            translation = translation.replace(".", modifier + ".").replace("?", modifier + "?").replace("!", modifier + "!")
    
    return translation


def generate_full_sentence(gestures_sequence, sentence_type="statement", sentiment="neutral"):
    """
    Generate complete sentence from sequence of gestures.
    
    This mimics ISL-to-English translation for gesture sequences.
    In real implementation: Use Seq2Seq model for grammar reconstruction.
    
    Args:
        gestures_sequence (list): List of classified gestures
        sentence_type (str): Overall sentence type
        sentiment (str): Overall sentiment
    
    Returns:
        str: Complete English translation with proper grammar
    """
    
    if not gestures_sequence:
        return "No gesture recognized."
    
    # For single gesture, apply grammar rules
    if len(gestures_sequence) == 1:
        return apply_isl_grammar(gestures_sequence[0], sentence_type, sentiment)
    
    # For multiple gestures: Combine with ISL word order
    # ISL follows Subject-Object-Verb pattern
    translations = [GESTURE_VOCABULARY.get(g, g) for g in gestures_sequence]
    sentence = " ".join(translations)
    
    # Apply punctuation based on sentence type
    if sentence_type == "question":
        sentence = sentence + "?"
    elif sentence_type == "emphasis":
        sentence = sentence + "!"
    else:
        sentence = sentence + "."
    
    return sentence


def get_confidence_explanation(confidence):
    """
    Convert confidence score to human-readable explanation.
    
    Args:
        confidence (float): Confidence score (0-1)
    
    Returns:
        str: Explanation of confidence level
    """
    if confidence >= 0.9:
        return "Very confident"
    elif confidence >= 0.7:
        return "Confident"
    elif confidence >= 0.5:
        return "Moderate confidence"
    else:
        return "Low confidence"


def format_output(gesture, sentiment, sentence_type, confidence):
    """
    Format model output into user-friendly text.
    
    Args:
        gesture (str): Classified gesture
        sentiment (str): Detected sentiment
        sentence_type (str): Sentence type
        confidence (float): Confidence score
    
    Returns:
        dict: Formatted output for frontend display
    """
    
    translation = apply_isl_grammar(gesture, sentence_type, sentiment)
    
    return {
        "translation": translation,
        "gesture": gesture,
        "sentiment": sentiment,
        "sentence_type": sentence_type,
        "confidence": confidence,
        "confidence_label": get_confidence_explanation(confidence)
    }
