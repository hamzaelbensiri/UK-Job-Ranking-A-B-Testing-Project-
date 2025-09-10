import argparse, datetime
from src.data.adzuna_client import fetch_jobs, dump_jsonl

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--query", default="data scientist")
    ap.add_argument("--where", default="london")
    ap.add_argument("--category", default=None)  # e.g., "it-jobs"
    ap.add_argument("--max_pages", type=int, default=20)
    ap.add_argument("--results_per_page", type=int, default=50)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    ts = datetime.datetime.utcnow().strftime("%Y%m%d")
    out = args.out or f"data/raw/adzuna_{args.query.replace(' ','_')}_{args.where}_{ts}.jsonl"

    recs = fetch_jobs(query=args.query, where=args.where, category=args.category,
                      max_pages=args.max_pages, results_per_page=args.results_per_page)
    dump_jsonl(recs, out)
    print(f"Wrote {len(recs)} records to {out}")

if __name__ == "__main__":
    main()
