# ollama_client.py
import ollama
import streamlit as st
import numpy as np
from typing import List, Dict
import json
import re
import os

# ==============================
# MODEL CONFIGURATION
# ==============================
EMBEDDING_MODEL = "nomic-embed-text"
CHAT_MODEL = "deepseek-v3.1:671b-cloud"

# ==============================
# CHECK OLLAMA CONNECTION (SILENT)
# ==============================
@st.cache_resource
def check_ollama_connection():
    """Verify Ollama is running - NO UI MESSAGES."""
    try:
        response = ollama.list()
        
        if hasattr(response, 'models'):
            models = response.models
        elif isinstance(response, dict) and 'models' in response:
            models = response['models']
        else:
            models = response
        
        model_names = []
        for m in models:
            if isinstance(m, dict):
                model_names.append(m.get('name', ''))
            elif hasattr(m, 'name'):
                model_names.append(m.name)
        
        if EMBEDDING_MODEL not in model_names:
            try:
                ollama.pull(EMBEDDING_MODEL)
            except:
                pass
        
        return True
        
    except Exception as e:
        st.error(f"❌ Ollama connection failed. Ensure Ollama is running.")
        return False

# ==============================
# EMBEDDINGS
# ==============================
@st.cache_data
def get_embedding(text: str) -> np.ndarray:
    try:
        response = ollama.embeddings(model=EMBEDDING_MODEL, prompt=text)
        if isinstance(response, dict):
            return np.array(response.get('embedding', [0]*768))
        else:
            return np.array(response.embedding)
    except Exception as e:
        return np.zeros(768)

def get_embeddings_batch(texts: List[str]) -> np.ndarray:
    embeddings = []
    for text in texts:
        emb = get_embedding(text)
        embeddings.append(emb)
    return np.array(embeddings)

# ==============================
# AI DETECTION
# ==============================
@st.cache_data
def detect_ai_content(text: str) -> Dict:
    prompt = f"""
    You are an expert AI content detector. Analyze the following text.
    
    IMPORTANT: Human writing often has typos, grammar errors, informal language, and personal anecdotes.
    AI writing is typically polished, uniform, and error-free.
    
    Text: "{text[:1500]}"
    
    Respond ONLY with JSON:
    {{
        "ai_probability": 0-100,
        "verdict": "Likely AI" or "Likely Human",
        "reasoning": "brief explanation"
    }}
    
    Key indicators of HUMAN writing:
    - Spelling mistakes, Grammar errors, Informal phrases, Personal anecdotes
    
    Key indicators of AI writing:
    - Perfect grammar and spelling, Uniform sentence structure, Formal tone, No personal voice
    """
    
    try:
        response = ollama.chat(model=CHAT_MODEL, messages=[
            {"role": "system", "content": "You are an AI detector. Human errors = NOT AI. Respond only with JSON."},
            {"role": "user", "content": prompt}
        ])
        
        content = response['message']['content']
        content = re.sub(r'```json\s*|\s*```', '', content).strip()
        
        try:
            result = json.loads(content)
            ai_prob = result.get('ai_probability', 50)
        except:
            match = re.search(r'"ai_probability":\s*(\d+)', content)
            ai_prob = int(match.group(1)) if match else 50
            result = {}
        
        return {
            "ai_probability": int(ai_prob),
            "verdict": "Likely AI" if ai_prob > 60 else "Likely Human",
            "reasoning": result.get('reasoning', content[:200]) if 'result' in dir() else content[:200],
            "is_likely_ai": ai_prob > 60
        }
    except Exception as e:
        return {
            "ai_probability": 50,
            "verdict": "Uncertain",
            "reasoning": f"Error: {str(e)}",
            "is_likely_ai": False
        }

# ==============================
# FACT VERIFICATION
# ==============================
def verify_claim_with_llm(claim: str, knowledge_base: List[str]) -> Dict:
    kb_context = "\n".join([f"- {fact}" for fact in knowledge_base[:10]])
    
    prompt = f"""
    Verify if the following claim is factually correct based on cybersecurity knowledge.
    
    Known Facts:
    {kb_context}
    
    Claim to Verify: "{claim}"
    
    Respond ONLY with a JSON object:
    {{
        "status": "✅ Factually Aligned" OR "⚠️ Potential Misconception" OR "❓ Unverified",
        "confidence": 0-100,
        "explanation": "brief explanation"
    }}
    """
    
    try:
        response = ollama.chat(model=CHAT_MODEL, messages=[
            {"role": "user", "content": prompt}
        ])
        
        content = response['message']['content']
        
        if "Misconception" in content:
            status = "⚠️ Potential Misconception"
        elif "Aligned" in content:
            status = "✅ Factually Aligned"
        else:
            status = "❓ Unverified"
        
        return {
            "status": status,
            "explanation": content[:200]
        }
    except Exception as e:
        return {
            "status": "❓ Unverified",
            "explanation": f"Verification failed: {str(e)}"
        }

# ==============================
# CYBER RELEVANCE
# ==============================
@st.cache_data
def classify_cyber_relevance(text: str) -> Dict:
    prompt = f"""
    Classify if the following text is related to cybersecurity.
    Consider keywords like: malware, phishing, encryption, firewall, authentication, hack, breach, vulnerability.
    
    Text: "{text[:500]}"
    
    Respond ONLY with a JSON object:
    {{
        "is_cyber_related": true/false,
        "cyber_score": 0-100,
        "detected_topics": ["list", "of", "topics"],
        "primary_category": "Threats" OR "Defense" OR "Identity" OR "Infrastructure" OR "General"
    }}
    """
    
    try:
        response = ollama.chat(model=CHAT_MODEL, messages=[
            {"role": "user", "content": prompt}
        ])
        
        content = response['message']['content']
        
        is_cyber = "true" in content.lower()
        score_match = re.search(r'"cyber_score":\s*(\d+)', content)
        cyber_score = int(score_match.group(1)) / 100 if score_match else 0.5
        
        return {
            "is_cyber_related": is_cyber,
            "cyber_score": round(cyber_score, 3),
            "classification_details": content[:300]
        }
    except Exception as e:
        return {
            "is_cyber_related": False,
            "cyber_score": 0.0,
            "classification_details": f"Classification failed: {str(e)}"
        }