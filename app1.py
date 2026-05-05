# app1.py - FINAL CORRECTED VERSION
import streamlit as st
import nltk
import pandas as pd
import os
import re

from bert_plagiarism import bert_plagiarism_score
from ollama_client import detect_ai_content, check_ollama_connection
from fact_check import cyber_fact_check
from cyber_relevance import cyber_relevance_analysis
from preprocessing import preprocess_dataset, dataset_statistics
from Da import discourse_analysis
from grading import grading_pipeline
from quality_check import language_quality_analysis
from sklearn.feature_extraction.text import TfidfVectorizer


# ================= PAGE CONFIG =================
st.set_page_config(
    page_title="Automated Essay Grading",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

nltk.download('punkt', quiet=True)

# ================= CHECK OLLAMA CONNECTION (SILENT) =================
check_ollama_connection()

# ================= 🎨 STYLING =================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700;800&display=swap');

.stApp {
    background: linear-gradient(135deg, #f0f9ff 0%, #faf5ff 30%, #fff1f2 60%, #fff7ed 100%);
    font-family: 'Poppins', sans-serif;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
    border-right: 2px solid #e0e7ff;
}

.main .block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

.main-title {
    text-align: center;
    background: linear-gradient(135deg, #6366f1 0%, #a855f7 50%, #ec4899 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    font-size: 3rem;
    font-weight: 800;
    margin-bottom: 0.5rem;
    text-shadow: 0 2px 8px rgba(0,0,0,0.08);
    animation: fadeInDown 0.8s ease-out;
}

.subtitle {
    text-align: center;
    color: #64748b;
    font-size: 1.15rem;
    font-weight: 500;
    margin-bottom: 2rem;
    animation: fadeInUp 0.8s ease-out;
}

.result-card {
    background: rgba(255, 255, 255, 0.95);
    padding: 2.5rem;
    border-radius: 24px;
    border: 2px solid #f1f5f9;
    box-shadow: 0 10px 40px rgba(0,0,0,0.08);
    margin: 1.5rem 0;
    animation: slideIn 0.6s ease-out;
}

.metric-card {
    background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
    padding: 1.5rem;
    border-radius: 16px;
    border: 2px solid #e0e7ff;
    text-align: center;
    box-shadow: 0 4px 15px rgba(0,0,0,0.06);
    transition: all 0.3s ease;
}

.metric-card:hover {
    transform: translateY(-6px) scale(1.02);
    box-shadow: 0 8px 25px rgba(99, 102, 241, 0.15);
    border-color: #a855f7;
}

.metric-label {
    font-size: 0.85rem;
    color: #64748b;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    margin-bottom: 0.5rem;
}

.metric-value {
    font-size: 2rem;
    font-weight: 800;
    background: linear-gradient(135deg, #6366f1 0%, #a855f7 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.stButton>button {
    background: linear-gradient(135deg, #a78bfa 0%, #f9a8d4 100%);
    color: white;
    border: none;
    padding: 0.85rem 2.5rem;
    font-size: 1.05rem;
    font-weight: 700;
    border-radius: 16px;
    cursor: pointer;
    transition: all 0.3s ease;
    box-shadow: 0 4px 15px rgba(167, 139, 250, 0.3);
}

.stButton>button:hover {
    transform: translateY(-3px);
    box-shadow: 0 8px 25px rgba(167, 139, 250, 0.45);
    background: linear-gradient(135deg, #f9a8d4 0%, #a78bfa 100%);
}

.stTextArea textarea {
    border: 2px solid #e0e7ff;
    border-radius: 16px;
    padding: 1.2rem;
    font-size: 1rem;
    transition: all 0.3s ease;
    background: #ffffff;
}

.stTextArea textarea:focus {
    border-color: #a78bfa;
    box-shadow: 0 0 0 4px rgba(167, 139, 250, 0.15);
    outline: none;
}

.sidebar-header {
    color: #1e293b;
    font-size: 1.4rem;
    font-weight: 700;
    margin-bottom: 1.5rem;
    padding-bottom: 1rem;
    border-bottom: 2px solid #e0e7ff;
}

.streamlit-expanderHeader {
    background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
    border-radius: 12px;
    padding: 1rem;
    font-weight: 600;
    border: 2px solid #e0e7ff;
    transition: all 0.3s ease;
}

.streamlit-expanderHeader:hover {
    background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
    border-color: #a78bfa;
}

.stAlert {
    border-radius: 16px;
    padding: 1.2rem;
    border: none;
    box-shadow: 0 4px 15px rgba(0,0,0,0.06);
}

.info-box {
    background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%);
    border-left: 4px solid #60a5fa;
    padding: 1.2rem;
    border-radius: 12px;
    margin: 1rem 0;
    box-shadow: 0 4px 12px rgba(96, 165, 250, 0.15);
}

.warning-box {
    background: linear-gradient(135deg, #fffbeb 0%, #fef3c7 100%);
    border-left: 4px solid #fbbf24;
    padding: 1.2rem;
    border-radius: 12px;
    margin: 1rem 0;
    box-shadow: 0 4px 12px rgba(251, 191, 36, 0.15);
}

.success-box {
    background: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%);
    border-left: 4px solid #34d399;
    padding: 1.2rem;
    border-radius: 12px;
    margin: 1rem 0;
    box-shadow: 0 4px 12px rgba(52, 211, 153, 0.15);
}

.error-box {
    background: linear-gradient(135deg, #fff1f2 0%, #ffe4e6 100%);
    border-left: 4px solid #ef4444;
    padding: 1.2rem;
    border-radius: 12px;
    margin: 1rem 0;
    box-shadow: 0 4px 12px rgba(239, 68, 68, 0.15);
}

@keyframes fadeInDown {
    from { opacity: 0; transform: translateY(-30px); }
    to { opacity: 1; transform: translateY(0); }
}
@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(30px); }
    to { opacity: 1; transform: translateY(0); }
}
@keyframes slideIn {
    from { opacity: 0; transform: translateX(-30px); }
    to { opacity: 1; transform: translateX(0); }
}

::-webkit-scrollbar { width: 12px; }
::-webkit-scrollbar-track { background: #f1f5f9; border-radius: 10px; }
::-webkit-scrollbar-thumb {
    background: linear-gradient(135deg, #a78bfa 0%, #f9a8d4 100%);
    border-radius: 10px;
}

h1, h2, h3, h4, h5, h6 {
    color: #1e293b;
    font-weight: 700;
}

.full-essay-box {
    background: #f8fafc;
    padding: 1.5rem;
    border-radius: 12px;
    border-left: 4px solid #a78bfa;
    font-size: 0.95rem;
    line-height: 1.6;
    white-space: pre-wrap;
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    max-height: 400px;
    overflow-y: auto;
}

.misconception-card {
    background: linear-gradient(135deg, #fff1f2 0%, #ffe4e6 100%);
    border: 2px solid #fda4af;
    border-radius: 16px;
    padding: 1.2rem;
    margin: 0.8rem 0;
}

.correction-card {
    background: #dcfce7;
    padding: 1rem;
    border-radius: 10px;
    border-left: 4px solid #22c55e;
    margin-top: 0.8rem;
}
</style>
""", unsafe_allow_html=True)

# ================= 🎓 HEADER =================
st.markdown("""
<div class="main-title">🎓 Automated Essay Grading System</div>
<div class="subtitle">✨ AI-Powered Analysis • 🛡️ Cybersecurity Focus • ⚡ Real-Time Feedback</div>
""", unsafe_allow_html=True)

st.divider()

# ================= SIDEBAR =================
with st.sidebar:
    st.markdown('<div class="sidebar-header">⚙️ Configuration</div>', unsafe_allow_html=True)
    
    mode = st.radio(
        "📂 Analysis Mode",
        [
            "📚 ASAP Dataset Analysis",
            "🛡️ Cyber Security Dataset",
            "✍️ Dynamic Essay Input",
            "📁 Upload Essay File"
        ],
        label_visibility="collapsed"
    )
    
    st.divider()
    
    enable_language = st.checkbox("✅ Grammar & Spell Check", value=True)
    use_llm_fact_check = st.checkbox("🤖 DeepSeek Fact-Checking", value=True)
    
    st.divider()
    
    st.markdown("""
    <div class="info-box">
        <strong>💡 Tip:</strong> Essays should be at least 150 words for comprehensive analysis.
    </div>
    """, unsafe_allow_html=True)

# ================= DATASET PATHS =================
DATASET_PATH = r"C:\Users\srila\OneDrive\Desktop\BTech\training_set_rel3.tsv.zip"
CYBER_DATASET_PATH = r"C:\Users\srila\OneDrive\Desktop\BTech\TheHackerNews_Dataset.csv"

# =========================================================
# BUILD COMBINED CORPUS
# =========================================================
@st.cache_data
def get_full_corpus():
    asap_df = preprocess_dataset(DATASET_PATH)
    try:
        cyber_df = pd.read_csv(CYBER_DATASET_PATH, encoding="utf-8")
    except UnicodeDecodeError:
        cyber_df = pd.read_csv(CYBER_DATASET_PATH, encoding="latin-1")

    possible_cols = ["text", "content", "article", "Article", "essay", "body"]
    text_col = next((c for c in possible_cols if c in cyber_df.columns), None)
    cyber_df["essay"] = cyber_df[text_col].astype(str) if text_col else ""

    corpus = asap_df["essay"].tolist() + cyber_df["essay"].tolist()
    return corpus

# =========================================================
# GLOBAL VECTORIZER
# =========================================================
@st.cache_resource
def build_global_vectorizer():
    df_local = preprocess_dataset(DATASET_PATH)
    all_sentences = []
    for essay in df_local['essay']:
        all_sentences.extend(nltk.tokenize.sent_tokenize(str(essay)))
    return TfidfVectorizer().fit(all_sentences)

global_vectorizer = build_global_vectorizer()

# =========================================================
# FORMAT LANGUAGE MISTAKES (TRUE POSITIVES ONLY)
# =========================================================
def format_mistakes(language):
    html = ""
    
    # Spelling errors
    if language.get('spelling_errors', 0) > 0 and language.get('misspelled_words'):
        words = [w for w in language['misspelled_words'] if w and len(w.strip()) > 0]
        if words:
            html += f"""
            <div class="error-box">
                <strong>✏️ Spelling mistakes:</strong> {', '.join(words[:10])}
            </div>
            """
    
    # Grammar issues
    if language.get('grammar_errors', 0) > 0 and language.get('grammar_issues'):
        issues = [i for i in language['grammar_issues'] if i and len(str(i).strip()) > 0]
        if issues:
            html += '<div class="warning-box"><strong>📝 Grammar issues:</strong><ul style="margin: 0.5rem 0; padding-left: 1.5rem;">'
            for issue in issues[:5]:
                html += f"<li>{issue}</li>"
            html += "</ul></div>"
    
    # Punctuation errors
    if language.get('punctuation_errors', 0) > 0:
        html += f"""
        <div class="warning-box">
            <strong>⚠️ Punctuation issues:</strong> {language['punctuation_errors']}
        </div>
        """
    
    # No errors
    if not html:
        html = """
        <div class="success-box">
            <strong>✅ Excellent!</strong> No major language issues detected.
        </div>
        """
    return html

# =========================================================
# DISPLAY MISCONCEPTIONS WITH CORRECTIONS (FIXED)
# =========================================================
def display_misconceptions(fact_result):
    """Display misconceptions using Streamlit native components - NO HTML"""
    if not fact_result.get('detailed_results'):
        return
    
    misconceptions = [r for r in fact_result['detailed_results'] if "Misconception" in r.get('status', '')]
    if not misconceptions:
        return
    
    st.error(f"**❌ Found {len(misconceptions)} misconception(s):**")
    
    for i, res in enumerate(misconceptions, 1):
        claim = res.get('claim', 'N/A')
        # ✅ CRITICAL: Get correct_fact from result
        correct = res.get('correct_fact', 'No correction available.')
        source = res.get('source', 'Knowledge Base')
        
        st.markdown(f"**Misconception #{i}:**")
        
        # Essay said (in warning box)
        st.warning(f"**📝 Essay said:**\n\n\"{claim}\"")
        
        st.divider()
# =========================================================
# ✅ ANALYSIS FUNCTION
# =========================================================
def run_analysis(essay_text):
    with st.spinner("🔍 Analyzing essay..."):
        dataset_essays = get_full_corpus()
        plagiarism_percent = bert_plagiarism_score(essay_text, dataset_essays)
        
        ai_result = detect_ai_content(essay_text)
        ai_percent = ai_result['ai_probability']

        cyber_result = cyber_relevance_analysis(essay_text)
        fact_result = cyber_fact_check(essay_text, use_llm=use_llm_fact_check)
        
        discourse = discourse_analysis(essay_text, global_vectorizer)
        
        # Language analysis with error detection
        if enable_language:
            language = language_quality_analysis(essay_text)
        else:
            language = {
                "grammar_errors": 0,
                "spelling_errors": 0,
                "punctuation_errors": 0,
                "total_errors": 0,
                "misspelled_words": [],
                "grammar_issues": []
            }
        
        grading = grading_pipeline(discourse, language, essay_text)

    # 📊 RESULTS DISPLAY
    st.markdown('<div class="result-card">', unsafe_allow_html=True)
    st.markdown("### 📊 Analysis Results", unsafe_allow_html=True)
    st.divider()
    
    c1, c2, c3, c4, c5, c6, c7, c8 = st.columns(8)
    
    cyber_label = "YES" if cyber_result.get("is_cyber_related", False) else "NO"
    cyber_color = "🛡️ YES" if cyber_result.get("is_cyber_related", False) else "❌ NO"
    
    c1.metric("Cyber", cyber_color)
    c2.metric("Plagiarism", f"{round(plagiarism_percent, 2)}%")
    c3.metric("AI Content", f"{round(ai_percent, 2)}%")
    c4.metric("Spelling", language.get("spelling_errors", 0))
    c5.metric("Grammar", language.get("grammar_errors", 0))
    c6.metric("Punctuation", language.get("punctuation_errors", 0))
    
    if cyber_result.get("is_cyber_related", False):
        c7.metric("Fact Accuracy", f"{fact_result.get('fact_accuracy_score', 0):.1%}")
    else:
        c7.metric("Fact Accuracy", "N/A")
    
    grade_emoji = {"A": "🏆", "B": "🌟", "C": "📚", "D": "⚠️", "F": "❌"}.get(grading.get("grade", "C"), "📊")
    c8.metric("Grade", f"{grade_emoji} {grading.get('grade', 'C')}")
    
    st.divider()
    
    # Detailed Metrics
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Cyber Score</div>
            <div class="metric-value">{cyber_result.get('cyber_score', 0):.3f}</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Coherence</div>
            <div class="metric-value">{grading.get('coherence_score', 0):.3f}</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        ai_status = "🤖 AI" if ai_percent > 40 else "✍️ Human"
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">Detection</div>
            <div class="metric-value">{ai_status}</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Plagiarism Risk
    risk_level = "🔴 High" if plagiarism_percent > 50 else "🟡 Medium" if plagiarism_percent > 40 else "🟢 Low"
    st.markdown(f"""
    <div style="margin: 1rem 0; text-align: center; font-size: 1.1rem;">
        <strong>Plagiarism Risk:</strong> {risk_level}
    </div>
    """, unsafe_allow_html=True)

    # ✅ CYBER FACT-CHECKING SUMMARY
    st.divider()
    if cyber_result.get("is_cyber_related", False):
        st.markdown("### 🔍 Cyber Fact-Checking Summary", unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📊 Claims Detected", fact_result.get('total_claims', 0))
        with col2:
            st.success(f"✅ Verified: {fact_result.get('verified_claims', 0)}")
        with col3:
            if fact_result.get('misconception_claims', 0) > 0:
                st.warning(f"⚠️ Misconceptions: {fact_result['misconception_claims']}")
            else:
                st.success("✅ No Misconceptions")
        
        # Fact Accuracy Progress Bar
        accuracy = fact_result.get('fact_accuracy_score', 0)
        st.markdown(f"""
        <div style="margin: 1rem 0;">
            <strong>📈 Fact Accuracy:</strong> {accuracy:.1%}
            <div style="background: #e0e7ff; border-radius: 10px; height: 12px; margin: 0.5rem 0;">
                <div style="background: linear-gradient(90deg, #10b981 0%, #34d399 100%); 
                           border-radius: 10px; height: 100%; 
                           width: {accuracy*100}%;
                           transition: width 0.5s ease;"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # === DISPLAY MISCONCEPTIONS WITH CORRECTIONS (FIXED) ===
        misconception_html = display_misconceptions(fact_result)
        
        # Detailed Results (Collapsible)
        if fact_result.get('detailed_results'):
            with st.expander("🔎 View All Claim Analysis", expanded=False):
                for res in fact_result['detailed_results']:
                    icon = "✅" if "Aligned" in res.get('status', '') else "⚠️" if "Misconception" in res.get('status', '') else "❓"
                    
                    with st.container():
                        st.markdown(f"**{icon} {res.get('status', 'Unknown')}**")
                        st.caption(f"Claim: {res.get('claim', '')[:150]}...")
                        st.caption(f"Feedback: {res.get('feedback', '')}")
                        st.divider()
    else:
        st.markdown("""
        <div class="info-box">
            <strong>💡 Information:</strong> Fact checking is only available for cybersecurity-related essays.
        </div>
        """, unsafe_allow_html=True)

    # Language Feedback - TRUE POSITIVE ERRORS ONLY
    if enable_language:
        st.divider()
        st.markdown("### ✍️ Language Quality", unsafe_allow_html=True)
        st.markdown(format_mistakes(language), unsafe_allow_html=True)

    # Overall Feedback
    st.divider()
    st.markdown("### 💬 Overall Feedback", unsafe_allow_html=True)
    st.info(f"📝 {grading.get('feedback', 'Analysis complete.')}")
    
    st.markdown('</div>', unsafe_allow_html=True)

# =========================================================
# MODE HANDLING
# =========================================================
if mode == "📚 ASAP Dataset Analysis":
    st.markdown("### 📚 ASAP Dataset Evaluation", unsafe_allow_html=True)
    st.markdown("Analyzing essays from the Automated Student Assessment Prize dataset...")

    @st.cache_data
    def load_data():
        df_local = preprocess_dataset(DATASET_PATH)
        stats_local = dataset_statistics(df_local)
        return df_local, stats_local

    df, stats = load_data()
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📄 Total Essays", f"{stats['total_essays']:,}")
    with col2:
        st.metric("📏 Avg Length", f"{stats['average_length']} chars")
    with col3:
        st.metric("📈 Max Length", f"{stats['max_length']} chars")
    with col4:
        st.metric("📉 Min Length", f"{stats['min_length']} chars")

elif mode == "🛡️ Cyber Security Dataset":
    st.markdown("### 🛡️ Cyber Security Dataset Evaluation", unsafe_allow_html=True)
    st.markdown("Analyzing cybersecurity articles from The Hacker News...")

    @st.cache_data
    def load_cyber_dataset(path):
        if not os.path.exists(path):
            st.error("❌ Cyber dataset file not found.")
            st.stop()
        try:
            df_local = pd.read_csv(path, encoding="utf-8")
        except UnicodeDecodeError:
            df_local = pd.read_csv(path, encoding="latin-1")

        possible_cols = ["text", "content", "article", "Article", "essay", "body"]
        text_col = next((c for c in possible_cols if c in df_local.columns), None)
        if text_col is None:
            st.error("❌ Could not find text column.")
            st.stop()
        df_local["essay"] = df_local[text_col].astype(str)
        df_local["clean_essay"] = df_local["essay"]

        stats_local = {
            "total_essays": len(df_local),
            "average_length": int(df_local["essay"].str.len().mean()),
            "max_length": int(df_local["essay"].str.len().max()),
            "min_length": int(df_local["essay"].str.len().min())
        }
        return df_local, stats_local

    df, stats = load_cyber_dataset(CYBER_DATASET_PATH)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📄 Total Articles", f"{stats['total_essays']:,}")
    with col2:
        st.metric("📏 Avg Length", f"{stats['average_length']} chars")
    with col3:
        st.metric("📈 Max Length", f"{stats['max_length']} chars")
    with col4:
        st.metric("📉 Min Length", f"{stats['min_length']} chars")

else:
    if mode == "✍️ Dynamic Essay Input":
        st.markdown("### ✍️ Dynamic Essay Analysis", unsafe_allow_html=True)
        st.markdown("Type or paste your essay below for instant analysis...")
        
        with st.form("dynamic_essay_form", clear_on_submit=False):
            essay_text = st.text_area(
                "📝 Your Essay",
                height=300,
                placeholder="Start typing your essay here... (minimum 150 words)",
                help="Enter your essay text. The system will analyze it for grammar, plagiarism, AI content, and more."
            )
            
            if essay_text:
                word_count = len(essay_text.split())
                char_count = len(essay_text)
                col1, col2, col3 = st.columns(3)
                col1.metric("📊 Words", word_count)
                col2.metric("🔤 Characters", char_count)
                col3.metric("⏱️ Est. Reading Time", f"{max(1, word_count//200)} min")
            
            st.divider()
            submitted = st.form_submit_button("🚀 Analyze Essay", use_container_width=True)
        
        if submitted:
            if not essay_text or len(essay_text.split()) < 150:
                st.warning("⚠️ Please enter an essay with at least 150 words.")
            else:
                run_analysis(essay_text)
                
    else:
        st.markdown("### 📁 Upload Essay File", unsafe_allow_html=True)
        st.markdown("Upload a PDF or TXT file for analysis...")
        
        uploaded_file = st.file_uploader(
            "Choose a file",
            type=["pdf", "txt"],
            help="Supported formats: PDF, TXT"
        )
        
        essay_text = ""
        if uploaded_file:
            file_type = uploaded_file.name.split('.')[-1].lower()
            st.success(f"✅ Uploaded: {uploaded_file.name}")
            
            if file_type == "pdf":
                try:
                    from PyPDF2 import PdfReader
                except ModuleNotFoundError:
                    st.error("❌ PyPDF2 not installed. Run: pip install PyPDF2")
                    st.stop()
                reader = PdfReader(uploaded_file)
                essay_text = "\n".join([p.extract_text() for p in reader.pages if p.extract_text()])
            elif file_type == "txt":
                essay_text = uploaded_file.read().decode("utf-8", errors='ignore')

        if essay_text:
            word_count = len(essay_text.split())
            char_count = len(essay_text)
            col1, col2, col3 = st.columns(3)
            col1.metric("📊 Words", word_count)
            col2.metric("🔤 Characters", char_count)
            col3.metric("⏱️ Est. Reading Time", f"{max(1, word_count//200)} min")
            
            st.divider()
            
            if st.button("🚀 Analyze Essay", use_container_width=True):
                if len(essay_text.split()) < 150:
                    st.warning("⚠️ Essay must have at least 150 words.")
                else:
                    run_analysis(essay_text)

# =========================================================
# DATASET DISPLAY - FULL ESSAYS + MISCONCEPTIONS + ERRORS
# =========================================================
if 'stats' in locals() and 'df' in locals():
    st.divider()
    st.markdown("### 📋 Sample Essays", unsafe_allow_html=True)
    
    display_count = st.slider("Number of essays to display", 5, min(50, len(df)), 10, 5)

    for i in range(min(display_count, len(df))):
        essay = df.iloc[i]['essay']
        cleaned = df.iloc[i]['clean_essay']

        cyber_result = cyber_relevance_analysis(essay)
        fact_result = cyber_fact_check(essay, use_llm=use_llm_fact_check)
        dataset_essays = df['essay'].sample(min(300, len(df))).tolist()

        plagiarism_percent = bert_plagiarism_score(essay, dataset_essays)
        ai_result = detect_ai_content(essay)
        ai_percent = ai_result['ai_probability']

        discourse = discourse_analysis(essay, global_vectorizer)
        
        if enable_language:
            language = language_quality_analysis(essay)
        else:
            language = {
                "grammar_errors": 0, "spelling_errors": 0, "punctuation_errors": 0,
                "total_errors": 0, "misspelled_words": [], "grammar_issues": []
            }

        grading = grading_pipeline(discourse, language, essay)
        cyber_label = "YES" if cyber_result.get("is_cyber_related", False) else "NO"
        grade_emoji = {"A": "🏆", "B": "🌟", "C": "📚", "D": "⚠️", "F": "❌"}.get(grading.get("grade", "C"), "📊")

        with st.expander(f"📄 Essay {i+1} | {grade_emoji} Grade: {grading.get('grade', 'C')} | Cyber: {cyber_label} | AI: {ai_percent:.0f}% | Plag: {plagiarism_percent:.1f}%", expanded=False):
            
            # === FULL ESSAY DISPLAY ===
            st.markdown("### 📝 Full Essay", unsafe_allow_html=True)
            st.markdown(f"""
            <div class="full-essay-box">{essay}</div>
            """, unsafe_allow_html=True)
            
            # Essay stats
            col1, col2 = st.columns(2)
            with col1:
                st.caption(f"📊 Length: {len(essay)} characters | {len(essay.split())} words")
            with col2:
                st.caption(f"📄 Sentences: {len(nltk.tokenize.sent_tokenize(essay))}")
            
            st.divider()
            
            # Quick metrics
            col1, col2, col3 = st.columns(3)
            with col1:
                if cyber_result.get("is_cyber_related", False):
                    st.success(f"✅ Fact Accuracy: {fact_result.get('fact_accuracy_score', 0):.1%}")
                else:
                    st.info("ℹ️ Fact Accuracy: N/A")
            with col2:
                if fact_result.get('misconception_claims', 0) > 0:
                    st.warning(f"⚠️ Misconceptions: {fact_result['misconception_claims']}")
                else:
                    st.success("✅ No Misconceptions")
            with col3:
                st.info(f"🤖 AI Detection: {'Likely AI' if ai_percent > 60 else 'Likely Human'}")
            
            # === DISPLAY MISCONCEPTIONS WITH CORRECTIONS (FIXED) ===
            if cyber_result.get("is_cyber_related", False) and fact_result.get('detailed_results'):
                display_misconceptions(fact_result)
            
            # === LANGUAGE ERRORS - TRUE POSITIVES ===
            if enable_language and (language.get('spelling_errors', 0) > 0 or language.get('grammar_errors', 0) > 0 or language.get('punctuation_errors', 0) > 0):
                st.divider()
                st.markdown("### ✍️ Language Feedback", unsafe_allow_html=True)
                st.markdown(format_mistakes(language), unsafe_allow_html=True)
            
            st.divider()
            st.info(f"💬 Feedback: {grading.get('feedback', 'Analysis complete.')}")

# ================= FOOTER =================
st.divider()
st.markdown("""
<div style="text-align: center; color: #64748b; padding: 2rem; font-size: 0.9rem;">
    <strong>🎓 Automated Essay Grading System</strong><br>
    Powered by DeepSeek V3 • BERT • Advanced NLP<br>
    Built for Academic Excellence
</div>
""", unsafe_allow_html=True)