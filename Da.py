import numpy as np
import nltk
from sklearn.metrics.pairwise import cosine_similarity

nltk.download('punkt', quiet=True)


def discourse_analysis(text, vectorizer):
    sentences = nltk.tokenize.sent_tokenize(text)

    if len(sentences) < 2:
        return {
            "coherence": 0.0,
            "coherence_penalty": 2
        }

    vectors = vectorizer.transform(sentences)

    similarities = []
    for i in range(len(sentences) - 1):
        sim = cosine_similarity(vectors[i], vectors[i + 1])[0][0]
        similarities.append(sim)

    coherence = round(float(np.mean(similarities)), 3)

    # 🔥 calibrated coherence penalty
    if coherence < 0.15:
        coherence_penalty = 2
    elif coherence < 0.25:
        coherence_penalty = 1
    else:
        coherence_penalty = 0

    return {
        "coherence": coherence,
        "coherence_penalty": coherence_penalty
    }