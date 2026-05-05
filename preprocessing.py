import pandas as pd
import re
import nltk
from nltk.corpus import stopwords
from zipfile import ZipFile


nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)
nltk.download('stopwords', quiet=True)

STOP_WORDS = set(stopwords.words('english'))


def to_lowercase(text):
    return text.lower()

def remove_special_characters(text):
    return re.sub(r'[^a-zA-Z\s]', '', text)

def remove_extra_whitespace(text):
    return re.sub(r'\s+', ' ', text).strip()

def remove_stopwords(text):
    tokens = text.split()
    tokens = [w for w in tokens if w not in STOP_WORDS]
    return ' '.join(tokens)

def cleaning_pipeline(text):
    text = to_lowercase(text)
    text = remove_special_characters(text)
    text = remove_stopwords(text)
    text = remove_extra_whitespace(text)
    return text


def load_dataset(zip_path):
    with ZipFile(zip_path, 'r') as zip_ref:
        tsv_files = [f for f in zip_ref.namelist() if f.endswith('.tsv')]
        with zip_ref.open(tsv_files[0]) as file:
            df = pd.read_csv(file, sep='\t', encoding='latin-1')

    df = df[['essay', 'domain1_score']]
    df.dropna(inplace=True)
    return df

def preprocess_dataset(zip_path):
    df = load_dataset(zip_path)
    df.rename(columns={'domain1_score': 'score'}, inplace=True)

    df['clean_essay'] = df['essay'].apply(cleaning_pipeline)
    df['sentence_count'] = df['essay'].apply(
        lambda x: len(nltk.tokenize.sent_tokenize(x))
    )
    df['essay_length'] = df['clean_essay'].apply(lambda x: len(x.split()))
    return df

def dataset_statistics(df):
    return {
        "total_essays": len(df),
        "average_length": int(df['essay_length'].mean()),
        "max_length": df['essay_length'].max(),
        "min_length": df['essay_length'].min()
    }
