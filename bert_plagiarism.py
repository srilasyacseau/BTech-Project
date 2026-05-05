# bert_plagiarism.py
from sentence_transformers import SentenceTransformer, util
import numpy as np
import streamlit as st
import nltk
import hashlib
import difflib

nltk.download('punkt', quiet=True)

# ==============================
# LOAD MODEL
# ==============================
@st.cache_resource
def load_model():
    return SentenceTransformer('all-MiniLM-L6-v2')

model = load_model()

# ==============================
# HELPER: TEXT CLEANING
# ==============================
def clean_text(text):
    if not text:
        return ""
    text = text.lower().strip()
    text = " ".join(text.split())
    return text

# ==============================
# PRECOMPUTE DATASET SENTENCES
# ==============================
@st.cache_data
def prepare_dataset(dataset_essays):
    content_hash = hashlib.md5("".join(dataset_essays).encode('utf-8')).hexdigest()
    
    sentences = []
    for essay in dataset_essays:
        clean_essay = clean_text(essay)
        sentences.extend(nltk.sent_tokenize(clean_essay))
    
    if not sentences:
        return sentences, np.array([]), content_hash
    
    embeddings = model.encode(
        sentences,
        convert_to_tensor=True,
        show_progress_bar=True
    )
    return sentences, embeddings, content_hash

# ==============================
# PLAGIARISM FUNCTION (RESTORED)
# ==============================
def bert_plagiarism_score(essay_text, dataset_essays, threshold=0.60, min_words=5):
    """
    Computes plagiarism percentage - RESTORED TO WORKING VERSION.
    """
    if not dataset_essays:
        return 0.0

    dataset_sentences, dataset_embeddings, _ = prepare_dataset(dataset_essays)

    clean_essay = clean_text(essay_text)
    essay_sentences = nltk.sent_tokenize(clean_essay)
    
    if not essay_sentences:
        return 0.0

    essay_sentences = [s for s in essay_sentences if len(s.split()) >= min_words]
    if not essay_sentences:
        return 0.0

    essay_embeddings = model.encode(
        essay_sentences,
        convert_to_tensor=True
    )

    similarities = util.cos_sim(essay_embeddings, dataset_embeddings)

    plagiarized_count = 0

    for i in range(len(essay_sentences)):
        sim_scores = similarities[i]
        max_sim_score = sim_scores.max().item()
        max_sim_idx = sim_scores.argmax().item()
        
        matched_dataset_sent = dataset_sentences[max_sim_idx]
        input_sent = essay_sentences[i]
        
        # 1. Semantic Check (BERT)
        is_semantic_plag = max_sim_score >= threshold
        
        # 2. Lexical Check (Difflib)
        lexical_ratio = difflib.SequenceMatcher(None, input_sent, matched_dataset_sent).ratio()
        is_lexical_plag = lexical_ratio >= 0.85
        
        if is_semantic_plag or is_lexical_plag:
            plagiarized_count += 1

    plagiarism_percent = (plagiarized_count / len(essay_sentences)) * 100

    return round(plagiarism_percent, 2)