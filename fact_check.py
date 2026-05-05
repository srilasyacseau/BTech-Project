# fact_check.py
import re
import streamlit as st
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from ollama_client import get_embeddings_batch, verify_claim_with_llm

# ==============================
# ✅ CHAOSDB & CYBER KNOWLEDGE BASE
# ==============================
CYBER_KNOWLEDGE_BASE = [
    # ChaosDB Specific Facts
    "ChaosDB is a vulnerability in Azure Cosmos DB disclosed by Wiz in 2021.",
    "ChaosDB allowed unauthorized cross-account database access via Jupyter notebooks.",
    "Azure Cosmos DB is a NoSQL database service provided by Microsoft Azure.",
    "ChaosDB granted read, write, and delete privileges to unauthorized users.",
    "Wiz is a cloud infrastructure security company that discovers vulnerabilities.",
    "Azure Cosmos DB vulnerabilities can affect multiple customers simultaneously.",
    "Jupyter notebook features in cloud databases can be exploited for privilege escalation.",
    "Microsoft patches Azure vulnerabilities after responsible disclosure by researchers.",
    "Database vulnerabilities can grant admin access without authorization.",
    "Cloud database security requires proper access controls and monitoring.",
    "NoSQL databases like Cosmos DB store data in flexible schemas.",
    "Jupyter notebooks are interactive computing environments used in cloud services.",
    
    # General Cybersecurity
    "Encryption protects data confidentiality by converting plaintext to ciphertext.",
    "Multi-factor authentication requires two or more verification methods.",
    "Firewalls monitor and control incoming and outgoing network traffic.",
    "Phishing attacks trick users into revealing sensitive information via email.",
    "Ransomware encrypts victim files and demands payment for decryption.",
    "SQL injection exploits vulnerabilities in database query interfaces.",
    "Zero-day vulnerabilities are unknown to vendors and have no patch.",
    "HTTPS uses SSL/TLS to secure communication over networks.",
    "Authentication verifies identity; authorization determines access permissions.",
    "Malware includes viruses, worms, trojans, and spyware.",
]

# ==============================
# MISCONCEPTIONS
# ==============================
CYBER_MISCONCEPTIONS = [
    "Firewalls prevent all viruses and malware.",
    "Encryption makes data completely unhackable.",
    "Passwords with special characters are always secure.",
    "Cloud providers are responsible for all security.",
    "Antivirus software is enough for complete protection.",
    "HTTPS means the website is trustworthy.",
    "Incognito mode makes you anonymous online.",
    "Mac and Linux computers cannot get viruses.",
]

# ==============================
# EXTRACT CLAIMS
# ==============================
def extract_claims(text):
    sentences = re.split(r'[.!?]+', text)
    claims = []
    
    cyber_indicators = [
        "cyber", "security", "encryption", "authentication", "firewall",
        "malware", "attack", "threat", "vulnerability", "data", "network",
        "password", "cloud", "hack", "breach", "virus", "phishing",
        "azure", "cosmos", "database", "wiz", "chaosdb", "jupyter",
        "admin", "access", "privilege", "unauthorized", "exploit",
        "patch", "disclosure", "researcher", "microsoft", "nosql",
        "read", "write", "delete", "privileges", "customers", "instances"
    ]
    
    for sent in sentences:
        sent = sent.strip()
        if len(sent.split()) >= 3:
            if any(kw in sent.lower() for kw in cyber_indicators):
                claims.append(sent)
    
    # If no claims but text has cyber keywords, use whole text
    if not claims and any(kw in text.lower() for kw in cyber_indicators):
        claims.append(text[:500])
    
    return claims

# ==============================
# CHECK FACTS (LOWERED THRESHOLDS)
# ==============================
def check_facts(claims, knowledge_base, misconceptions, use_llm=True):
    fact_results = []
    
    if not claims:
        return fact_results

    try:
        claim_embeddings = get_embeddings_batch(claims)
        kb_embeddings = get_embeddings_batch(knowledge_base)
        mis_embeddings = get_embeddings_batch(misconceptions)
    except Exception as e:
        return [{
            "claim": claim,
            "status": "❓ Unverified Claim",
            "feedback": f"Embedding error: {str(e)}",
            "kb_similarity": 0.0,
            "misconception_similarity": 0.0
        } for claim in claims]
    
    for i, claim in enumerate(claims):
        claim_emb = claim_embeddings[i].reshape(1, -1)
        
        kb_sims = cosine_similarity(claim_emb, kb_embeddings)[0]
        max_kb_sim = kb_sims.max()
        best_kb_match = knowledge_base[kb_sims.argmax()]
        
        mis_sims = cosine_similarity(claim_emb, mis_embeddings)[0]
        max_mis_sim = mis_sims.max()
        
        # ✅ LOWERED THRESHOLDS
        if max_mis_sim >= 0.70:
            status = "⚠️ Potential Misconception"
            feedback = "Resembles known myth"
        elif max_kb_sim >= 0.55:
            status = "✅ Factually Aligned"
            feedback = f"Aligns with: '{best_kb_match[:80]}...'"
        elif max_kb_sim >= 0.40:
            status = "⚠️ Needs Clarification"
            feedback = f"Partially matches: '{best_kb_match[:80]}...'"
        else:
            status = "❓ Unverified Claim"
            feedback = "No strong match in knowledge base"
        
        # LLM fallback
        if use_llm and 0.40 <= max_kb_sim < 0.70:
            try:
                llm_result = verify_claim_with_llm(claim, knowledge_base)
                if "Aligned" in llm_result.get('status', ''):
                    status = "✅ Factually Aligned"
                    feedback = llm_result.get('explanation', feedback)[:100]
            except:
                pass
        
        fact_results.append({
            "claim": claim,
            "status": status,
            "feedback": feedback,
            "kb_similarity": round(float(max_kb_sim), 3),
            "misconception_similarity": round(float(max_mis_sim), 3)
        })
    
    return fact_results

# ==============================
# MAIN FUNCTION
# ==============================
def cyber_fact_check(text: str, use_llm=True):
    claims = extract_claims(text)
    results = check_facts(claims, CYBER_KNOWLEDGE_BASE, CYBER_MISCONCEPTIONS, use_llm=use_llm)
    
    total = len(results)
    verified = sum(1 for r in results if r['status'] == "✅ Factually Aligned")
    misconceptions = sum(1 for r in results if "Misconception" in r['status'])
    
    if total == 0:
        return {
            "total_claims": 0,
            "verified_claims": 0,
            "misconception_claims": 0,
            "fact_accuracy_score": 1.0,
            "detailed_results": []
        }
    
    return {
        "total_claims": total,
        "verified_claims": verified,
        "misconception_claims": misconceptions,
        "fact_accuracy_score": round(verified / total, 3),
        "detailed_results": results
    }