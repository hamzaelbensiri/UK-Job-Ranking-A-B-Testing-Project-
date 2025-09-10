# AB Test Report — UK Job Ranking (UK context)

## 1) Executive summary
- **Data**: 32,977 postings, **8 regions**; salary missing **0.5%**; **lat/lon coverage 72.9%**.
- **Key EDA decisions**:  
  • **Salary normalisation** by region (median/IQR)  
  • **Recency decay** half-life **21 days**  
  • **Text features**: TF-IDF (1–2-grams, English stopwords)  
  • **Location**: use **Haversine** when lat/lon available (else region match bonus)
- **Offline evaluation**: Hybrid B outperforms Baseline A on **NDCG@10** for all personas; mixed at **NDCG@5** (B wins for Analyst & DS, slightly below for SWE).
- **Simulator (CTR on top-10)**:  
  **A** = 6.77% vs **B** = 7.75% → **+0.984 pp** absolute (**+14.54%** relative), 95% CI **[+0.823, +1.145] pp**; **p < 1e-30**.
- **Sample size** for **MDE 5%** relative lift (α=0.05, power=0.80): **≈ 87k impressions per arm** (≈ **8.7k sessions/arm** with top-10 exposures).
- **Go-forward**: Ship B with guardrails; consider minor weight tuning (↑recency or region bonus for SWE-Manchester).

---

## 2) Data & processing
- Source: **Adzuna UK Jobs API** (free tier).  
- Ingestion via CLI (`scripts/download_jobs.py`), stored as JSONL → **Notebook 01** cleans → `data/processed/jobs_for_abtest.parquet`.
- **Notebook 02**: EDA and decision logging → `configs/feature_config.yaml`.

**Coverage & missingness**  
- [Coverage summary CSV](reports/tables/20250909-174618_coverage_summary.csv)  
- [Top missingness CSV](reports/tables/20250909-174618_na_percent_top30.csv)

---

## 3) Exploratory findings (evidence)

### Salary by region (median + IQR)
![Median salary by region with IQR](reports/figures/salary_median_iqr_top_regions.png)

> **Insight**: London has the highest median; several regions cluster around £47–50k. Wide IQRs → raw salaries not comparable across locations → **normalise by region (median/IQR)**.

**Salary parameters (by region)**  
- [Params CSV](reports/tables/20250909-174618_salary_norm_params_by_region.csv)

### Posting age distribution
![Posting age distribution with median & half-life](reports/figures/posting_age_kde_annotated.png)

> **Insight**: Right-skewed ages; most ads < 30d. Choose **exponential decay** with **half-life = 21d**.

### Salary by category (violins)
![Salary distributions by top categories](reports/figures/salary_violin_by_top_categories.png)

> **Insight**: Pay varies by role; supports role-aware interpretation and potential clipping of outliers after normalisation.

### Employer concentration (HHI)
![Top employers with HHI](reports/figures/top_employers_hhi_seaborn.png)

> **Insight**: HHI ≈ **0.004** → fragmented market; a strict diversity cap is unnecessary globally (keep soft cap to avoid duplicates).

### Title language (n-grams)
![Top unigrams in titles](reports/figures/top_unigrams_titles_seaborn.png)  
![Top bigrams in titles](reports/figures/top_bigrams_titles_seaborn.png)

> **Insight**: Clear role phrases (e.g., *project manager*, *software engineer*, *business analyst*) justify TF-IDF with **unigrams+bigrams**.

---

## 4) Feature engineering (config-driven)
- **Salary**: `salary_norm = (salary_mid − region_median) / region_IQR` (fallback to global IQR). Flag: `salary_has_value`.
- **Recency**: `recency_score = 0.5^(age_days / 21)`.
- **Text**: `title_clean`, `title_len`, TF-IDF vectoriser (1–2-grams, English stopwords).  
**Artifacts**:  
- `data/processed/features.parquet`  
- `models/vectorizers/tfidf_title.pkl`

---

## 5) Offline recommenders (A vs B)
- **A (Baseline)**: recency → salary_mid (desc).  
- **B (Hybrid)**: `0.60·text_sim + 0.25·salary_norm + 0.15·recency (+ region bonus 0.05)`.

![Offline NDCG by persona and variant](reports/figures/offline_ndcg_by_variant.png)

> **Result**: **B > A** at **NDCG@10** across personas; at **NDCG@5**, B wins for Analyst & DS, slightly trails for SWE.

**Weight sweep (diagnostic)**  
![Weight sweep — NDCG@10 bars](reports/figures/weight_sweep_ndcg10_bars.png)

> **Note**: NDCG is fairly flat across tried (α,β,γ); global weights are reasonable.

---

## 6) Simulator & sizing (top-10 CTR)

**Summary (persona: Grad Data Analyst — London)**  
- [CTR summary CSV](reports/tables/20250909-203535_sim_ctr_summary.csv)

- CTR_A = **6.7675%**, CTR_B = **7.7515%**  
- **Absolute diff** = **+0.984 pp**; **Relative lift** = **+14.54%**  
- **95% CI** = **[+0.823, +1.145] pp**; p-value < 1e-30

**Power curve (MDE 5%)**  
![Power vs impressions per arm](reports/figures/power_curve_impressions_per_arm.png)

- **Impressions/arm @80% power**: ~**85–90k** (≈ 8.5–9k sessions if 10 results/session)

---

## 7) A/B test plan (summary)
- **Traffic**: 50/50; user-level randomisation; stickiness via hash on user/anon ID.  
- **Primary KPI**: CTR@10 (two-proportion z-test, 95% CI).  
- **Guardrails**: p95 latency, zero-result rate, HTTP 5xx; no regression vs A.  
- **Duration**: until **≥ 87k valid impressions/arm** and **≥ 7 days**.  
- **Segments (read-only)**: `area_1` regions; persona buckets.  
- **Decision**: ship B if lift ≥ 5% and guardrails pass; otherwise iterate (↑recency or region bonus for SWE-Manchester).

Detailed spec in `reports/ab_test_spec.md` (this document summarises the key points).

---

## 8) Reproducibility
1. `pip install -r requirements.txt`  
2. Run notebooks in order: **01 → 02 → 03 → 04 → 05**.  
3. Figures/tables appear under `reports/`; config under `configs/feature_config.yaml`.

---

## 9) Limitations & next steps
- **Offline proxy** ≠ true user utility; simulator uses assumed position bias.  
- Not yet deployed; no real-traffic logging.  
**Next**: add small API + logging, run A/A, then A/B with guardrails; extend features with **distance score** and **persona-specific weights**.

---


