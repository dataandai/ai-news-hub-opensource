import json
import os
from urllib.parse import urlparse, urlunparse

REGISTRY_FILE = "reference_registry.json"
MAX_REFERENCES = 20
# Priority: lower number = higher priority
PRIORITY = {
    "arxiv": 1,
    "pubmed": 1,
    "medrxiv": 1,
    "science": 2,
    "business": 2,
    "coding": 2,
    "china_ai": 2,
    "medical_ai": 2,
    "search": 3,
}

ALLOWED_DOMAINS = os.getenv(
    "ALLOWED_WEB_DOMAINS",
    "nvidia.com,bloomberg.com,techcrunch.com,wsj.com,reuters.com"
).split(",")

def _load() -> dict:
    if not os.path.exists(REGISTRY_FILE):
        return {"references": []}
    try:
        with open(REGISTRY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"⚠️ Error loading reference registry: {e}")
        return {"references": []}

def _save(data: dict) -> None:
    try:
        with open(REGISTRY_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        print(f"❌ Error saving reference registry: {e}")

def _canonical_url(url: str) -> str:
    parsed = urlparse(url)
    clean = parsed._replace(query="", fragment="")
    return urlunparse(clean)

def log_reference(source: str, url: str, title: str = "", extra: dict | None = None) -> None:
    data = _load()
    url = _canonical_url(url)
    # Domain whitelist for generic web search
    if source == "search":
        domain = urlparse(url).netloc.lower()
        if not any(domain.endswith(d) for d in ALLOWED_DOMAINS):
            return
    # Avoid duplicates
    if any(r["url"] == url for r in data["references"]):
        return
    entry = {
        "source": source,
        "url": url,
        "title": title,
        "priority": PRIORITY.get(source, 99),
        "extra": extra or {},
    }
    data["references"].append(entry)
    # Sort by priority then insertion order
    data["references"].sort(key=lambda r: (r["priority"], data["references"].index(r)))
    # Enforce max limit
    if len(data["references"]) > MAX_REFERENCES:
        data["references"] = data["references"][:MAX_REFERENCES]
    _save(data)

def get_ordered_references() -> list[dict]:
    data = _load()
    return data["references"]
