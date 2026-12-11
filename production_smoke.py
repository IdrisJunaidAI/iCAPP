"""Read-only public production qualification. No account credentials or student records."""
import json
import os
import time
from datetime import date
from urllib.request import urlopen, Request

BASE = "https://icapp-uucb.onrender.com"
EXPECTED = os.environ.get("ICAPP_EXPECTED_VERSION", "3.0.0")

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
    if EXPECTED in ("2.7.0", "2.8.0", "2.9.0", "3.0.0"):
        d = get("/api/scholarships/search")
        assert d["total"] == 6
        rows = {r["id"]: r for r in d["results"]}
        assert rows["cooke-transfer"]["status"] == "closed"
        assert rows["hcc-foundation"]["closes"] == "2026-12-15"
        assert rows["hcc-foundation"]["status"] == ("closed" if date.today() > date(2026,12,15) else "published_window")
        assert rows["ptk-transfer"]["status"] == "unverified"
    if EXPECTED in ("2.8.0", "2.9.0", "3.0.0"):
        assert get("/api/transfer/status")["count"] == 16
        rows = get("/api/transfer/search?state=TX&credential=AAS&pathway=nursing")
        assert rows["total"] == 3
        assert all(r["credits_applicable"] is None and r["agreement_current"] is None for r in rows["results"])
        d = get("/api/transfer/credit-review?completed=60&accepted=54&applicable=45")
        assert d["not_applied"] == 15 and d["accepted_not_applicable"] == 9
    if EXPECTED in ("2.9.0", "3.0.0"):
        assert len(get("/api/companion/status")["routes"]) == 4
        body = json.dumps({"route":"transfer","as_of":"2027-01-10","application_deadline":"2027-02-10"}).encode()
        req = Request(BASE + "/api/companion/plan", data=body, headers={"Content-Type":"application/json"}, method="POST")
        with urlopen(req, timeout=30) as response:
            assert response.status == 200
            d=json.load(response)
        assert d["deadline_status"] == "upcoming" and len(d["tasks"]) == 8
        assert next(t for t in d["tasks"] if t["id"]=="aid")["target_date"] is None
        assert next(t for t in d["tasks"] if t["id"]=="submit")["target_date"] == "2027-02-08"
    if EXPECTED == "3.0.0":
        d=get("/api/integrated/status")
        assert d["version"] == EXPECTED and d["ready"] and d["ready_count"] == d["total"] == 9
        rows={m["id"]:m for m in d["modules"]}
        assert rows["scholarships"]["count"] == 6 and rows["transfer"]["count"] == 16
        assert rows["companion"]["count"] == 4 and rows["nursing"]["count"] == 6
        plan=get("/api/integrated/journey?route=transfer")
        ids=[s["id"] for s in plan["steps"]]
        assert ids[:2] == ["programs","colleges"] and "transfer" in ids and ids[-2:] == ["workspace","companion"]
        with urlopen(BASE + "/", timeout=30) as response:
            html=response.read().decode("utf-8")
            assert response.status == 200 and 'id="Integrated Journey"' in html
            assert 'id="siteFooter"' in html and 'All rights reserved.' in html
            assert 'mailto:W218521261@student.hccs.edu' in html
            assert 'https://www.linkedin.com/in/idris-junaid-045b1b1bb/' in html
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
