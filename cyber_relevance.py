# cyber_relevance.py
import re

# ==============================
# WEIGHTED CYBER KEYWORDS
# ==============================
CYBER_KEYWORDS_WEIGHTED = {
    "ransomware": 3.0, "malware": 3.0, "phishing": 3.0, "exploit": 3.0,
    "breach": 3.0, "vulnerability": 2.5, "encryption": 2.5, "firewall": 2.5,
    "cyber": 2.0, "security": 2.0, "authentication": 2.0, "authorization": 2.0,
    "credentials": 2.0, "attack": 2.0, "threat": 2.0, "hacker": 2.0,
    "cloud": 1.0, "azure": 1.0, "database": 1.0, "key": 1.0,
    "jupyter": 1.0, "cosmos": 1.0
}

CYBER_CATEGORIES = {
    "Threats & Attacks": ["malware", "ransomware", "phishing", "exploit", "attack", "threat", "hacker"],
    "Defense & Security": ["security", "firewall", "encryption", "vulnerability", "breach"],
    "Identity & Access": ["authentication", "authorization", "credentials", "key"],
    "Infrastructure": ["cloud", "azure", "database", "cosmos", "jupyter"]
}

SEMANTIC_TRIGGERS = {
    "unauthorized access": "authentication",
    "data leak": "breach",
    "stolen password": "credentials",
    "system compromise": "exploit",
    "malicious software": "malware",
    "network intrusion": "attack",
    "secure connection": "encryption"
}

def cyber_relevance_analysis(text: str, use_semantic=True):
    text_lower = text.lower()
    
    keyword_score = 0.0
    matched_keywords = []
    category_hits = {cat: 0 for cat in CYBER_CATEGORIES}
    
    for keyword, weight in CYBER_KEYWORDS_WEIGHTED.items():
        if keyword in text_lower:
            keyword_score += weight
            matched_keywords.append(keyword)
            for cat, keywords in CYBER_CATEGORIES.items():
                if keyword in keywords:
                    category_hits[cat] += 1

    semantic_boost = 0.0
    semantic_matches = []
    if use_semantic:
        for phrase, concept in SEMANTIC_TRIGGERS.items():
            if phrase in text_lower:
                semantic_boost += 2.0
                semantic_matches.append(f"{phrase} → {concept}")
                matched_keywords.append(f"[semantic] {phrase}")

    negation_patterns = [
        r"not.*\b(cyber|security|attack)\b",
        r"without.*\b(encryption|authentication)\b",
    ]
    negation_penalty = sum(1 for pattern in negation_patterns if re.search(pattern, text_lower))
    
    max_possible_score = sum(CYBER_KEYWORDS_WEIGHTED.values())
    raw_score = (keyword_score + semantic_boost) / max_possible_score
    raw_score = max(0, raw_score - (negation_penalty * 0.1))
    
    primary_category = max(category_hits, key=category_hits.get) if max(category_hits.values()) > 0 else "General"
    threshold = 0.03 if semantic_matches else 0.05
    is_related = raw_score >= threshold or len(semantic_matches) > 0

    return {
        "is_cyber_related": is_related,
        "cyber_score": round(raw_score, 3),
        "keyword_matches": matched_keywords,
        "semantic_matches": semantic_matches,
        "primary_category": primary_category,
        "category_breakdown": category_hits,
        "confidence": "High" if raw_score >= 0.1 else "Medium" if raw_score >= 0.05 else "Low"
    }