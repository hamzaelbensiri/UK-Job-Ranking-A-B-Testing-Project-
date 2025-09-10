# UK Job Ranking — A/B Testing Project 

> End-to-end data science project for the UK context: data ingestion, EDA, feature engineering, offline recommenders, and **A/B test design** — using open **Adzuna** job data.

---

## 📌 Highlights
- **Real UK data** (Adzuna API): ~33k postings, 8 regions, 72.9% lat/lon coverage.
- **EDA → decisions**: region-normalised salary (median/IQR), exponential recency decay (half-life = 21d), TF-IDF titles (1–2-grams).
- **Ranking variants**: Baseline A (recency→salary) vs Hybrid B (text + salary_norm + recency + region bonus).
- **Offline evaluation**: Hybrid B wins on **NDCG@10**; mixed on NDCG@5.
- **Simulator & power**: +14.54% CTR lift (top-10), **~87k impressions/arm** for a 5% MDE.
- **A/B spec** included: traffic split, guardrails, logging schema, and stop rules.

---

## 🗂️ Repository structure

```
.
├── configs/
│   └── feature_config.yaml
├── data/
│   ├── raw/          # JSONL from Adzuna
│   ├── interim/      # cleaned/intermediate
│   └── processed/    # parquet features, TF-IDF matrix
├── models/
│   └── vectorizers/  # tfidf_title.pkl
├── notebooks/
│   ├── 01_ingest_and_sanity.ipynb
│   ├── 02_eda_and_decisions.ipynb
│   ├── 03_feature_engineering.ipynb
│   ├── 04_offline_recommenders.ipynb
│   └── 05_simulator_and_test_design.ipynb
├── reports/
│   ├── figures/      # saved plots
│   ├── tables/       # saved csv summaries
│   └── ab_test_spec.md  # A/B plan (summary below)
├── scripts/
│   └── download_jobs.py
├── src/
│   └── data/
│       └── adzuna_client.py
├── .env.example
├── Report.md
└── README.md
```

> Tip: Notebook outputs are time-stamped with `RUN_ID` (e.g., `20250909-125447_*`). Your filenames may differ on each run.

---

## 🔐 Setup — API keys (`.env`)

Create a `.env` file at the repo root :

```ini
ADZUNA_APP_ID=your_app_id_here
ADZUNA_APP_KEY=your_app_key_here
ADZUNA_COUNTRY=gb
```

Get credentials from Adzuna (free tier available).

---

## ⚙️ Install

```bash
pip install -r requirements.txt
```

---

## ⬇️ Fetch data (CLI)

From the repo root:
```bash
# Default pull (query='data scientist', where='london', max_pages=20, rpp=50)
python scripts/download_jobs.py

# Custom examples
python scripts/download_jobs.py --query "data engineer" --where "manchester"
python scripts/download_jobs.py --query "software engineer" --where "london" --category it-jobs --max_pages 30 --results_per_page 100
```

Output example:
```
Wrote 1500 records to data/raw/adzuna_software_engineer_london_YYYYMMDD.jsonl
```

---

## ▶️ Reproduce

1) **Run notebooks in order**: **01 → 02 → 03 → 04 → 05**  
   - each notebook saves figures/tables into `reports/` and intermediates into `data/`  
2) **Key outputs**  
   - Figures/tables: `reports/figures/`, `reports/tables/`  
   - Config: `configs/feature_config.yaml`  
   - Features: `data/processed/features.parquet`  
   - Vectoriser: `models/vectorizers/tfidf_title.pkl`

---

## 📊 Results (short)

- **Offline ranking (NDCG)**: Hybrid B > Baseline A on **NDCG@10** (all personas). At **NDCG@5**, B wins for Analyst & DS, slightly trails for SWE.
- **Simulator (CTR top-10)**: A = **6.77%**, B = **7.75%** → **+0.984 pp**, **+14.54%** rel. lift.  
  95% CI = **[+0.823, +1.145] pp**; **p < 1e−30**.
- **Power**: For **MDE 5%** at α=0.05, power=0.80 → **~87k impressions/arm** (≈ **8.7k sessions/arm** with 10 results/session).

---

## 🧠 Method notes

- **Salary normalisation**: per-region median/IQR, fallback to global IQR, `salary_has_value` flag preserved.  
- **Recency**: exponential decay with half-life derived from data (21 days).  
- **Text**: TF-IDF titles (1–2-grams, English stopwords); optional token filter to drop numeric/promo tokens.  
- **Distance**: use Haversine if lat/lon coverage ≥ 60% (72.9% in our pull).  
- **Diversity**: market is fragmented (HHI ≈ 0.004); soft cap (≤3 per company in top-10) is optional.

---

## 🧪 A/B Test Spec (summary)

- **Variants**:  
  - **A**: recency → salary_mid (desc)  
  - **B**: `0.60·text_sim + 0.25·salary_norm + 0.15·recency_score + 0.05·region_bonus`
- **Randomisation**: 50/50, user/anon hash; sticky across sessions.  
- **Primary KPI**: CTR@10 (two-proportion z-test; 95% CI).  
- **Guardrails**: p95 latency, zero-result rate, HTTP 5xx — no regression vs A.  
- **Duration**: until **≥ 87k valid impressions/arm** and **≥ 7 days**.  
- **Segments**: region (`area_1`) and persona (read-only; apply FDR if claiming wins).

> Full spec: `reports/ab_test_spec.md`

---

## 🖼️ Key artifacts (examples)

**Figures** (your RUN_IDs may differ):
### Salary median iqr top regions
- ![salary median iqr top regions](reports/figures/salary_median_iqr_top_regions.png)
### Posting age
- ![posting age](reports/figures/posting_age_kde_annotated.png)
### Salary  by top categories
- ![salary violin by top categories](reports/figures/salary_violin_by_top_categories.png)
### Top employers hhi
- ![top employers hhi](reports/figures/top_employers_hhi_seaborn.png)
### ndcg by variant
- ![ndcg by variant](reports/figures/offline_ndcg_by_variant.png)
### Weight sweep ndcg10
- ![weight sweep ndcg10](reports/figures/weight_sweep_ndcg10_bars.png) 
### Power curve impressions per arm
- ![power curve impressions per arm](reports/figures/power_curve_impressions_per_arm.png)

**Tables**:  
- [coverage summary CSV](reports/tables/20250909-174618_coverage_summary.csv)  
- [na percent top30 CSV](reports/tables/20250909-174618_na_percent_top30.csv)
- [salary norm params by region CSV](reports/tables/20250909-174618_salary_norm_params_by_region.csv)
- [offline ndcg CSV](reports/tables/20250909-181117_offline_ndcg.csv)
- [sim ctr summary CSV](reports/tables/20250909-203535_sim_ctr_summary.csv)
---

## 🧩 Next steps (optional)
- Add FastAPI for live ranking + JSONL logging, run A/A then A/B.
- Add distance score & persona-specific weights.
- Schedule data refresh + pipeline script.

---

## ⚖️ License & attribution
- Data: **Adzuna** (for demo/portfolio use).  
- Code: MIT (adjust as you prefer).  
- Please cite the repo and Adzuna if you reuse.

---

## 🙋 Contact
- Author: _Hamza El Bensiri_ — _hamzaelbensiril@example.com_ — LinkedIn:https://www.linkedin.com/in/hamzaelbensiri
