# grading.py
import re

# ==============================
# UTILITY
# ==============================
def clamp(x, low=0.0, high=1.0):
    return max(low, min(high, x))

# ==============================
# COHERENCE NORMALIZATION (STRICTER)
# ==============================
def normalize_coherence(coherence):
    """TF-IDF coherence; stricter normalization"""
    return clamp(coherence / 0.06)

# ==============================
# LANGUAGE SCORING (STRICTER)
# ==============================
def compute_language_score(total_errors):
    if total_errors == 0:
        return 1.0
    elif total_errors <= 3:
        return 0.85
    elif total_errors <= 7:
        return 0.70
    elif total_errors <= 12:
        return 0.55
    else:
        return 0.40

# ==============================
# VOCABULARY RICHNESS (STRICTER)
# ==============================
def compute_vocab_score(text):
    words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
    if len(words) == 0:
        return 0.0
    unique_words = len(set(words))
    richness_ratio = unique_words / len(words)
    if richness_ratio >= 0.55:
        return 1.0
    elif richness_ratio >= 0.45:
        return 0.80
    elif richness_ratio >= 0.35:
        return 0.65
    else:
        return 0.50

# ==============================
# LENGTH SCORE (STRICTER)
# ==============================
def compute_length_score(word_count):
    if word_count < 60:
        return 0.5
    elif word_count < 120:
        return 0.7
    elif word_count < 180:
        return 0.85
    else:
        return 1.0

# ==============================
# SENTENCE COMPLEXITY (STRICTER)
# ==============================
def compute_sentence_score(text):
    sentences = re.split(r'[.!?]+', text)
    sentences = [s for s in sentences if s.strip()]
    if not sentences:
        return 0.50
    word_count = len(text.split())
    avg_length = word_count / len(sentences)
    if avg_length >= 16:
        return 1.0
    elif avg_length >= 13:
        return 0.80
    elif avg_length >= 10:
        return 0.65
    else:
        return 0.50

# ==============================
# CONNECTOR SCORE (STRICTER)
# ==============================
def compute_connector_score(text):
    connectors = [
        "however", "therefore", "for example",
        "because", "although", "moreover",
        "in addition", "on the other hand",
        "furthermore", "as a result", "thus",
        "consequently", "meanwhile", "instead",
        "first", "second", "finally", "also"
    ]
    text_lower = text.lower()
    count = sum(1 for word in connectors if word in text_lower)
    if count >= 5:
        return 1.0
    elif count >= 3:
        return 0.80
    elif count >= 2:
        return 0.65
    else:
        return 0.50

# ==============================
# LEXICAL SOPHISTICATION (STRICTER)
# ==============================
def compute_lexical_score(text):
    advanced_words = [
        "significant","impact","communication","technology",
        "global","development","security","analysis",
        "environment","education","innovation","challenge",
        "opportunity","strategy","perspective","approach",
        "important","benefit","factor","process","system",
        "research","knowledge","understanding","improve"
    ]
    words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
    if not words:
        return 0.50
    advanced_count = sum(1 for w in words if w in advanced_words)
    ratio = advanced_count / len(words)
    if ratio >= 0.08:
        return 1.0
    elif ratio >= 0.05:
        return 0.80
    elif ratio >= 0.03:
        return 0.65
    else:
        return 0.50

# ==============================
# PARAGRAPH STRUCTURE (STRICTER)
# ==============================
def compute_paragraph_score(text):
    paragraphs = [p for p in text.split("\n") if p.strip()]
    count = len(paragraphs)
    if count >= 3:
        return 1.0
    elif count == 2:
        return 0.75
    else:
        return 0.50

# ==============================
# GRADE ASSIGNMENT (STRICTER)
# ==============================
def assign_grade(final_score):
    if final_score >= 0.75:
        return "A"
    elif final_score >= 0.65:
        return "B"
    elif final_score >= 0.55:
        return "C"
    elif final_score >= 0.45:
        return "D"
    else:
        return "F"

# ==============================
# FEEDBACK GENERATION (CONSTRUCTIVE)
# ==============================
def generate_feedback(coherence_score, language_errors, vocab_score, length_score, sentence_score, connector_score):
    feedback_parts = []
    
    if coherence_score >= 0.70:
        feedback_parts.append("Good organization of ideas.")
    elif coherence_score >= 0.50:
        feedback_parts.append("Ideas are somewhat clear, but transitions need improvement.")
    else:
        feedback_parts.append("Work on linking your sentences more logically.")
    
    if language_errors == 0:
        feedback_parts.append("Excellent grammar and spelling.")
    elif language_errors <= 3:
        feedback_parts.append("Very few language errors present—proofread carefully.")
    elif language_errors <= 7:
        feedback_parts.append("Very few language errors detected. Review grammar rules.")
    else:
        feedback_parts.append("Frequent language errors. Significant revision needed.")
    
    if vocab_score >= 0.80:
        feedback_parts.append("Strong vocabulary usage.")
    elif vocab_score >= 0.65:
        feedback_parts.append("Adequate vocabulary, but could be more diverse.")
    else:
        feedback_parts.append("Vocabulary is limited. Incorporate more varied word choices.")
    
    if length_score >= 0.85:
        feedback_parts.append("Essay length is appropriate.")
    elif length_score >= 0.70:
        feedback_parts.append("Essay is slightly short. Expand on your arguments.")
    else:
        feedback_parts.append("Essay is too short. Develop your points more thoroughly.")
    
    if sentence_score >= 0.80:
        feedback_parts.append("Good sentence variety and complexity.")
    elif sentence_score >= 0.65:
        feedback_parts.append("Sentence structure is acceptable but could be more varied.")
    else:
        feedback_parts.append("Sentences are too simple or inconsistent. Vary your structure.")
    
    if connector_score >= 0.80:
        feedback_parts.append("Effective use of transition words.")
    elif connector_score >= 0.65:
        feedback_parts.append("Some transitions used, but more would improve flow.")
    else:
        feedback_parts.append("Insufficient use of transition words. Add connectors like 'however,' 'therefore,' etc.")
    
    feedback_parts.append("Review the feedback above and revise accordingly.")
    
    return " ".join(feedback_parts)

# ==============================
# MAIN PIPELINE
# ==============================
def grading_pipeline(discourse_result, language_result, essay_text):
    raw_coherence = discourse_result.get('coherence', 0.0)
    total_errors = language_result.get('total_errors', 0)
    word_count = len(essay_text.split())
    
    coherence_score = normalize_coherence(raw_coherence)
    language_score = compute_language_score(total_errors)
    vocab_score = compute_vocab_score(essay_text)
    length_score = compute_length_score(word_count)
    sentence_score = compute_sentence_score(essay_text)
    connector_score = compute_connector_score(essay_text)
    paragraph_score = compute_paragraph_score(essay_text)
    
    # === ADJUSTED WEIGHTS (Language matters more) ===
    final_score = (
        0.15 * coherence_score +
        0.30 * language_score +
        0.18 * vocab_score +
        0.07 * length_score +
        0.15 * sentence_score +
        0.15 * connector_score
    )
    
    # === ERROR PENALTY ===
    if total_errors >= 10:
        final_score -= 0.10
    elif total_errors >= 7:
        final_score -= 0.05
    elif total_errors >= 5:
        final_score -= 0.03
    
    final_score = clamp(final_score)
    grade = assign_grade(final_score)
    
    feedback = generate_feedback(
        coherence_score, 
        total_errors, 
        vocab_score, 
        length_score, 
        sentence_score, 
        connector_score
    )
    
    return {
        "grade": grade,
        "coherence_score": round(coherence_score, 3),
        "language_score": round(language_score, 3),
        "vocab_score": round(vocab_score, 3),
        "length_score": round(length_score, 3),
        "sentence_score": round(sentence_score, 3),
        "connector_score": round(connector_score, 3),
        "paragraph_score": round(paragraph_score, 3),
        "final_score": round(final_score, 3),
        "language_errors": language_result,
        "feedback": feedback
    }