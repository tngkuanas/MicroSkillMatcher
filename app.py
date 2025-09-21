# app.py
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
from typing import Optional, List, Dict
import os
from datasets import load_dataset


# optional heavy ML imports
try:
    from sentence_transformers import SentenceTransformer, util
    HF_EMBEDDING_AVAILABLE = True
except Exception:
    HF_EMBEDDING_AVAILABLE = False

try:
    from transformers import pipeline
    HF_NER_AVAILABLE = True
except Exception:
    HF_NER_AVAILABLE = False

app = FastAPI(title="Job Recommender API")

# Allow all origins for development. In production, lock this down.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_PATH = "jobstreet_all_job_dataset.csv"

# if file not found, download from HuggingFace once and save
if not os.path.exists(DATA_PATH):
    print("Downloading dataset from HuggingFace...")
    ds = load_dataset("azrai99/job-dataset", split="train")
    df = ds.to_pandas()
    df.to_csv(DATA_PATH, index=False)
else:
    df = pd.read_csv(DATA_PATH)


# --- minimal location parsing (your file may already have these columns) ---
if "state" not in df.columns or "district" not in df.columns:
    if "location" in df.columns:
        locs = df["location"].fillna("").astype(str).str.split(",")
        df["state"] = locs.apply(lambda x: x[-1].strip() if len(x) >= 1 else None)
        df["district"] = locs.apply(lambda x: x[0].strip() if len(x) >= 2 else None)
    else:
        df["state"] = None
        df["district"] = None

# optional: small sample mapping (replace with your full mapping if you have it)
district_to_state = {
    "Batu Pahat": "Johor", "Johor Bahru": "Johor", "Kluang": "Johor", "Kulai": "Johor",
    "Mersing": "Johor", "Muar": "Johor", "Pontian": "Johor", "Segamat": "Johor", "Tangkak": "Johor",
    "Baling": "Kedah", "Bandar Baharu": "Kedah", "Kota Setar": "Kedah", "Kubang Pasu": "Kedah",
    "Kulim": "Kedah", "Langkawi": "Kedah", "Padang Terap": "Kedah", "Pendang": "Kedah",
    "Pokok Sena": "Kedah", "Sik": "Kedah", "Yan": "Kedah",
    "Bachok": "Kelantan", "Gua Musang": "Kelantan", "Jeli": "Kelantan", "Kota Bharu": "Kelantan",
    "Machang": "Kelantan", "Pasir Mas": "Kelantan", "Pasir Puteh": "Kelantan", "Tanah Merah": "Kelantan",
    "Tumpat": "Kelantan", "Kuala Krai": "Kelantan",
    "Alor Gajah": "Melaka", "Central Melaka": "Melaka", "Jasin": "Melaka",
    "Jelebu": "Negeri Sembilan", "Jempol": "Negeri Sembilan", "Kuala Pilah": "Negeri Sembilan",
    "Port Dickson": "Negeri Sembilan", "Rembau": "Negeri Sembilan", "Seremban": "Negeri Sembilan",
    "Tampin": "Negeri Sembilan",
    "Bentong": "Pahang", "Bera": "Pahang", "Cameron Highlands": "Pahang", "Jerantut": "Pahang",
    "Kuantan": "Pahang", "Lipis": "Pahang", "Maran": "Pahang", "Pekan": "Pahang",
    "Raub": "Pahang", "Rompin": "Pahang", "Temerloh": "Pahang",
    "Barat Daya": "Penang", "Seberang Perai Selatan": "Penang", "Seberang Perai Tengah": "Penang",
    "Seberang Perai Utara": "Penang", "Timur Laut": "Penang",
    "Bagan Datuk": "Perak", "Batang Padang": "Perak", "Hilir Perak": "Perak", "Hulu Perak": "Perak",
    "Kampar": "Perak", "Kerian": "Perak", "Kinta": "Perak", "Kuala Kangsar": "Perak",
    "Larut, Matang dan Selama": "Perak", "Manjung": "Perak", "Muallim": "Perak",
    "Perak Tengah": "Perak", "Kuala Kangsar": "Perak",
    "Kangar": "Perlis", "Arau": "Perlis", "Padang Besar": "Perlis",
    "Beaufort": "Sabah", "Beluran": "Sabah", "Keningau": "Sabah", "Kota Belud": "Sabah",
    "Kota Kinabalu": "Sabah", "Kota Marudu": "Sabah", "Kuala Penyu": "Sabah",
    "Kudat": "Sabah", "Kunak": "Sabah", "Lahad Datu": "Sabah", "Nabawan": "Sabah",
    "Papar": "Sabah", "Penampang": "Sabah", "Pitas": "Sabah", "Ranau": "Sabah",
    "Sandakan": "Sabah", "Semporna": "Sabah", "Sipitang": "Sabah", "Tambunan": "Sabah",
    "Tawau": "Sabah", "Tenom": "Sabah", "Tongod": "Sabah", "Tuaran": "Sabah",
    "Betong": "Sarawak", "Bintulu": "Sarawak", "Kapit": "Sarawak", "Kuching": "Sarawak",
    "Limbang": "Sarawak", "Miri": "Sarawak", "Mukah": "Sarawak", "Samarahan": "Sarawak",
    "Sarikei": "Sarawak", "Serian": "Sarawak", "Sibu": "Sarawak", "Sri Aman": "Sarawak",
    "Gombak": "Selangor", "Hulu Langat": "Selangor", "Hulu Selangor": "Selangor",
    "Klang": "Selangor", "Klang District": "Selangor", "Kuala Langat": "Selangor",
    "Kuala Selangor": "Selangor", "Petaling": "Selangor", "Sabak Bernam": "Selangor",
    "Sepang": "Selangor",
    "Besut": "Terengganu", "Dungun": "Terengganu", "Hulu Terengganu": "Terengganu",
    "Kemaman": "Terengganu", "Kuala Nerus": "Terengganu", "Kuala Terengganu": "Terengganu",
    "Marang": "Terengganu", "Setiu": "Terengganu",
    "Kuala Lumpur": "Kuala Lumpur", "Labuan": "Labuan", "Putrajaya": "Putrajaya"
}

# Example skill->cert mapping (customize)
skill_to_certs = {
    "python": ["Python Developer Certificate", "Applied Data Science with Python (Coursera)"],
    "sql": ["Microsoft SQL Certification", "SQL for Data Science (Coursera)"],
    "communication": ["Effective Business Communication (Coursera)"],
    "excel": ["Microsoft Excel Specialist"],
    "security": ["CompTIA Security+"],
    "software": ["Microsoft Certified: Azure Fundamentals", "AWS Cloud Practitioner"],
    "manufacturing": ["Lean Six Sigma Green Belt", "Certified Manufacturing Engineer (CMfgE)"],
    "c": ["C Programming For Beginners (Udemy)", "Advanced C Programming (Coursera)"],
    "security": ["CompTIA Security+", "Certified Ethical Hacker (CEH)"],
    "communication": ["Effective Business Communication (Coursera)", "Public Speaking Mastery"],
    "computer science": ["CS50x: Introduction to Computer Science (Harvard edX)"],
    "erp": ["SAP Certified Application Associate", "Oracle NetSuite ERP Consultant"],
    "programming": ["Python Developer Certificate", "Java Programming Masterclass"],
    "testing": ["ISTQB Certified Tester", "Automation Testing with Selenium"],
    "hardware": ["CompTIA A+", "Cisco CCNA"],
}

# load models once
_embedding_model = None
_ner_pipe = None

if HF_EMBEDDING_AVAILABLE:
    try:
        _embedding_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    except Exception:
        _embedding_model = None

if HF_NER_AVAILABLE:
    try:
        _ner_pipe = pipeline("token-classification",
                             model="algiraldohe/lm-ner-linkedin-skills-recognition",
                             aggregation_strategy="simple")
    except Exception:
        _ner_pipe = None

def filter_jobs_by_location(ddf: pd.DataFrame, state: Optional[str], district: Optional[str]) -> pd.DataFrame:
    # If state given, filter by state; if district given and matches state mapping, filter more
    out = ddf.copy()
    if state:
        out = out[out["state"].fillna("").str.lower() == state.strip().lower()]
    if district:
        # check mapping
        if district in district_to_state and district_to_state[district] == state:
            out = out[out["district"].fillna("").str.lower() == district.strip().lower()]
    return out

def simple_string_score(query: str, candidates: List[str]) -> List[float]:
    q = (query or "").lower()
    scores = []
    q_tokens = set(q.split())
    for c in candidates:
        c_lower = str(c).lower()
        if q in c_lower and q:
            scores.append(1.0)
            continue
        # token overlap ratio
        c_tokens = set(c_lower.split())
        if len(q_tokens) == 0:
            scores.append(0.0)
        else:
            overlap = len(q_tokens & c_tokens)
            scores.append(overlap / max(1, len(q_tokens)))
    return scores

@app.get("/recommend")
def recommend(
    district: Optional[str] = Query(None),
    state: Optional[str] = Query(None),
    job_title: Optional[str] = Query(None),
    skills: Optional[str] = Query(None),  # comma-separated
    top_n: int = Query(10)
):
    """Return top N recommended jobs and mapped cert suggestions (only for skills with cert mapping)."""
    df_filtered = filter_jobs_by_location(df, state, district)

    # Semantic similarity / fallback scoring
    if job_title and _embedding_model is not None:
        try:
            user_emb = _embedding_model.encode(job_title, convert_to_tensor=True)
            job_titles = df_filtered["job_title"].fillna("").tolist()
            job_embs = _embedding_model.encode(job_titles, convert_to_tensor=True)
            cosine_scores = util.cos_sim(user_emb, job_embs)[0].cpu().numpy()
            df_filtered = df_filtered.copy()
            df_filtered["similarity"] = cosine_scores
        except Exception:
            df_filtered = df_filtered.copy()
            df_filtered["similarity"] = simple_string_score(job_title, df_filtered["job_title"].fillna("").tolist())
    else:
        df_filtered = df_filtered.copy()
        df_filtered["similarity"] = simple_string_score(job_title or "", df_filtered["job_title"].fillna("").tolist())

    df_top = df_filtered.sort_values("similarity", ascending=False).head(top_n)

    # Extract skills from top job descriptions
    extracted_skills = []
    if _ner_pipe is not None:
        for desc in df_top.get("descriptions", pd.Series([""] * len(df_top))).fillna("").tolist():
            try:
                ents = _ner_pipe(desc)
                for e in ents:
                    text = (e.get("word") or "").strip().lower()
                    if text:
                        extracted_skills.append(text)
            except Exception:
                continue

    # fallback: use user-provided skills param
    if not extracted_skills and skills:
        extracted_skills = [s.strip().lower() for s in skills.split(",") if s.strip()]

    # Filter only skills that exist in skill_to_certs
    extracted_skills = [s for s in extracted_skills if s in skill_to_certs]

    # count frequency
    skills_count = pd.Series(extracted_skills).value_counts().reset_index()
    skills_count.columns = ["skill", "frequency"]

    # map to certs
    mapped = []
    for _, row in skills_count.iterrows():
        s = row["skill"]
        certs = skill_to_certs.get(s)
        if certs:  # only include if cert mapping exists
            mapped.append({
                "skill": s,
                "frequency": int(row["frequency"]),
                "cert_suggestions": certs
        })


    return {
        "top_jobs": df_top[["job_title", "company", "similarity", "district", "state", "descriptions"]]
                    .fillna("").to_dict(orient="records"),
        "mapped_df": mapped,
        "meta": {
            "count_jobs_returned": len(df_top),
            "used_embedding_model": bool(_embedding_model),
            "used_ner_pipeline": bool(_ner_pipe)
        }
    }

@app.get("/health")
def health():
    return {"status": "ok", "embedding": bool(_embedding_model), "ner": bool(_ner_pipe)}
