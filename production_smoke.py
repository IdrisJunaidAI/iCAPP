"""Read-only public production qualification. No account credentials or student records."""
import json
import os
import time
from datetime import date
from urllib.request import urlopen

BASE = "https://icapp-uucb.onrender.com"
EXPECTED = os.environ.get("ICAPP_EXPECTED_VERSION", "2.7.0")

def get(path):
    with urlopen(BASE + path, timeout=30) as response:
        assert response.status == 200, path
        return json.load(response)

def check():
    assert get("/health")["status"] == "ok"
    assert get("/openapi.json")["info"]["version"] == EXPECTED
    assert get("/api/nursing/routes")["ready"]
    rows = get("/api/nursing/search?route=adn&state=TX")
    assert rows["institution_count"] == 58
    assert get("/api/nursing/search?route=adn&state=TX&exit_status=no_exam")["total"] == 0
    assert get("/api/national/status")["ready"]
    assert get("/api/careers/status")["ready"]
    if EXPECTED == "2.7.0":
        d = get("/api/scholarships/search")
        assert d["total"] == 6
        rows = {r["id"]: r for r in d["results"]}
        assert rows["cooke-transfer"]["status"] == "closed"
        assert rows["hcc-foundation"]["closes"] == "2026-12-15"
        assert rows["hcc-foundation"]["status"] == ("closed" if date.today() > date(2026,12,15) else "published_window")
        assert rows["ptk-transfer"]["status"] == "unverified"
    print(f"Production read-only checks passed for iCAPP {EXPECTED}")

if __name__ == "__main__":
    for attempt in range(12):
        try:
            check()
            break
        except Exception as exc:
            print(f"Attempt {attempt + 1}: {type(exc).__name__}: {exc}", flush=True)
            if attempt == 11:
                raise
            time.sleep(10)
