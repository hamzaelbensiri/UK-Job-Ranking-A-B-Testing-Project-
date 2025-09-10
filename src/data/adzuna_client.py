import os, time, math, pathlib, json, logging
from typing import Dict, Any, List, Optional
import requests
from dotenv import load_dotenv

load_dotenv()
APP_ID  = os.getenv("ADZUNA_APP_ID")
APP_KEY = os.getenv("ADZUNA_APP_KEY")
COUNTRY = os.getenv("ADZUNA_COUNTRY", "gb")

BASE = f"https://api.adzuna.com/v1/api/jobs/{COUNTRY}/search"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

def _params(extra: Dict[str, Any]) -> Dict[str, Any]:
    p = {
        "app_id": APP_ID,
        "app_key": APP_KEY,
        "results_per_page": extra.pop("results_per_page", 50),
        "content-type": "application/json",
    }
    p.update(extra)
    return p

def fetch_jobs(query: str = "", where: str = "", category: Optional[str] = None,
               max_pages: int = 10, sleep_sec: float = 0.7, **kwargs) -> List[Dict[str, Any]]:
    """
    Fetch up to max_pages * results_per_page jobs.
    kwargs are passed as API query params .
    """
    assert APP_ID and APP_KEY, "Missing ADZUNA credentials in .env"
    results: List[Dict[str, Any]] = []
    params = {"what": query, "where": where}
    if category:
        params["category"] = category
    params.update(kwargs)

    for page in range(1, max_pages + 1):
        url = f"{BASE}/{page}"
        r = requests.get(url, params=_params(params), timeout=30)
        r.raise_for_status()
        payload = r.json()
        batch = payload.get("results", [])
        if not batch:
            break
        results.extend(batch)
        time.sleep(sleep_sec)
    return results

def dump_jsonl(records: List[Dict[str, Any]], out_path: str):
    pathlib.Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
