import re
import httpx
import joblib
from pathlib import Path

BASE_URL = "https://www.loc.gov/collections/chronicling-america/"
CACHE_DIR = Path(__file__).parent.parent / "data" / "processed"
CACHE_DIR.mkdir(parents=True, exist_ok=True)

_mem = joblib.Memory(CACHE_DIR, verbose=0)

# LOC uses full lowercase language names, not ISO codes
LANGUAGES = {
    "German": "german",
    "Czech": "czech",
    "Polish": "polish",
    "Italian": "italian",
    "Swedish": "swedish",
    "Norwegian": "norwegian",
    "Danish": "danish",
    "Hungarian": "hungarian",
    "Yiddish": "yiddish",
    "Spanish": "spanish",
    "French": "french",
}

US_STATES = [
    "Alabama", "Alaska", "Arizona", "Arkansas", "California", "Colorado",
    "Connecticut", "Delaware", "Florida", "Georgia", "Hawaii", "Idaho",
    "Illinois", "Indiana", "Iowa", "Kansas", "Kentucky", "Louisiana",
    "Maine", "Maryland", "Massachusetts", "Michigan", "Minnesota",
    "Mississippi", "Missouri", "Montana", "Nebraska", "Nevada",
    "New Hampshire", "New Jersey", "New Mexico", "New York",
    "North Carolina", "North Dakota", "Ohio", "Oklahoma", "Oregon",
    "Pennsylvania", "Rhode Island", "South Carolina", "South Dakota",
    "Tennessee", "Texas", "Utah", "Vermont", "Virginia", "Washington",
    "West Virginia", "Wisconsin", "Wyoming",
]

_YEAR_RANGE_RE = re.compile(r'(\d{4})[^\d]*(\d{4}|\?\?\?\?)?$')


def _parse_years(partof_title: str) -> tuple[int | None, int | None]:
    m = _YEAR_RANGE_RE.search(partof_title or "")
    if not m:
        return None, None
    start = int(m.group(1))
    end = int(m.group(2)) if m.group(2) and "?" not in m.group(2) else None
    return start, end


@_mem.cache
def fetch_newspapers(language: str = "") -> list[dict]:
    """
    Scan all decades 1770-1963, collect unique LCCNs for this language.
    Parse start/end year from partof_title field.
    Returns list of newspaper title dicts.
    """
    lccn_data: dict[str, dict] = {}
    decades = [(y, y + 10) for y in range(1770, 1964, 10)]

    with httpx.Client(timeout=30, follow_redirects=True) as client:
        for y0, y1 in decades:
            params: dict = {
                "fo": "json",
                "c": 100,
                "at": "results",
                "dates": f"{y0}/{y1}",
            }
            if language:
                params["fa"] = f"language:{language}"

            try:
                r = client.get(BASE_URL, params=params)
                r.raise_for_status()
                results = r.json().get("results", [])
            except Exception:
                continue

            for item in results:
                for lccn in (item.get("number_lccn") or []):
                    if lccn in lccn_data:
                        continue
                    partof = (item.get("partof_title") or [None])[0]
                    start_yr, end_yr = _parse_years(partof or "")
                    lccn_data[lccn] = {
                        "lccn": lccn,
                        "title": partof or item.get("title", "")[:80],
                        "state": (item.get("location_state") or [""])[0],
                        "city": (item.get("location_city") or [""])[0],
                        "start_year": start_yr,
                        "end_year": end_yr,
                        "url": item.get("url", ""),
                    }

    return list(lccn_data.values())


@_mem.cache
def fetch_pages(
    terms: str,
    language: str = "",
    year_start: int = 1770,
    year_end: int = 1963,
    max_pages: int = 5,
) -> list[dict]:
    """Full-text search across digitized newspaper pages."""
    params: dict = {
        "fo": "json",
        "c": 100,
        "at": "results",
        "q": terms,
        "dates": f"{year_start}/{year_end}",
    }
    if language:
        params["fa"] = f"language:{language}"

    results = []
    with httpx.Client(timeout=30, follow_redirects=True) as client:
        for page in range(1, max_pages + 1):
            params["sp"] = page
            try:
                r = client.get(BASE_URL, params=params)
                r.raise_for_status()
                items = r.json().get("results", [])
                results.extend(items)
                if len(items) < 100:
                    break
            except Exception:
                break

    return results
