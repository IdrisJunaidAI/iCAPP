"""Curated scholarship discovery. Published facts are not award or eligibility predictions."""
from datetime import date
from fastapi import APIRouter, Query

REVIEWED = "2026-12-10"
WARNING = ("Curated source snapshot, not live availability or a complete funding directory. "
           "Confirm current dates, all requirements and award terms with the sponsor. "
           "No eligibility decision, funding guarantee or automatic application.")
RECORDS = (
    dict(id="hcc-foundation", name="HCC Foundation Scholarships", sponsor="Houston City College Foundation",
         kind="scholarship_directory", scope="TX", pathway="community_college", cycle="2026-2027",
         source="https://site.hccsfoundation.org/scholarship-application/", application="https://hccsfoundation.academicworks.com/",
         opens="2026-06-15", closes="2026-12-15", status="published_window", maximum=None, min_gpa=2.0,
         terms="Application directory for HCC students; individual awards have different requirements. Published application cycle covers Fall 2026, Spring 2027 and Summer 2027. General criteria include an active HCC student account, cumulative GPA of at least 2.0 and, for awards with minimum hours, at least six credits; individual awards vary."),
    dict(id="cooke-transfer", name="Cooke Undergraduate Transfer Scholarship", sponsor="Jack Kent Cooke Foundation",
         kind="scholarship", scope="US", pathway="transfer", cycle="Fall 2027",
         source="https://www.jkcf.org/our-scholarships/undergraduate-transfer-scholarship/how-to-apply/",
         application="https://www.jkcf.org/our-scholarships/undergraduate-transfer-scholarship/how-to-apply/",
         opens="2026-08-19", closes="2026-12-09", status="closed", maximum=55000, min_gpa=3.5,
         terms="Maximum annual last-dollar award, not guaranteed. Community college sophomore or qualifying recent graduate; full-time bachelor enrollment in fall 2027; unmet need and prior four-year enrollment rules apply."),
    dict(id="nurse-corps", name="Nurse Corps Scholarship Program", sponsor="HRSA",
         kind="service_scholarship", scope="US", pathway="nursing", cycle="2026",
         source="https://bhw.hrsa.gov/programs/nurse-corps/scholarship/apply",
         application="https://bhw.hrsa.gov/programs/nurse-corps/scholarship/apply",
         opens=None, closes=None, status="closed", maximum=None, min_gpa=None,
         terms="Competitive nursing funding with a service obligation; review the official guidance and exact eligibility. The 2026 cycle is closed; a future cycle is not verified."),
    dict(id="ptk-transfer", name="Phi Theta Kappa Transfer Scholarship Resources", sponsor="Phi Theta Kappa",
         kind="scholarship_directory", scope="US", pathway="transfer", cycle=None,
         source="https://www.ptk.org/scholarships/how-our-scholarships-work/university-partner-scholarships/",
         application="https://www.ptk.org/benefits/ptk-connect/",
         opens=None, closes=None, status="unverified", maximum=None, min_gpa=None,
         terms="University partner opportunities have individual requirements and deadlines. Contact the awarding institution; some opportunities require membership."),
    dict(id="teog", name="Texas Educational Opportunity Grant", sponsor="Texas Higher Education Coordinating Board",
         kind="grant", scope="TX", pathway="community_college", cycle=None,
         source="https://www.highered.texas.gov/state-financial-aid/grant-loan-programs/",
         application="https://www.hccs.edu/paying-for-college/financial-aid--scholarships/grants/texas-educational-opportunity-grant-teog/",
         opens=None, closes=None, status="unverified", maximum=None, min_gpa=None,
         terms="State grant for qualifying students at eligible public two-year institutions. School financial aid offices determine eligibility; availability and award amounts vary."),
    dict(id="fsa-guide", name="Federal Student Aid Scholarship Guidance", sponsor="US Department of Education",
         kind="resource", scope="US", pathway="all", cycle=None,
         source="https://studentaid.gov/articles/scholarship-tips/", application="https://studentaid.gov/articles/scholarship-tips/",
         opens=None, closes=None, status="unverified", maximum=None, min_gpa=None,
         terms="Free scholarship research guidance and links to search resources; not an individual scholarship."),
)

def deadline_status(record, today):
    # A published window is not live availability; unknown dates cannot imply an open window.
    if record["status"] == "closed":
        return "closed"
    if record["closes"] and date.fromisoformat(record["closes"]) < today:
        return "closed"
    if record["status"] == "published_window" and record["opens"] and record["closes"] and date.fromisoformat(record["opens"]) <= today <= date.fromisoformat(record["closes"]):
        return "published_window"
    return "unverified"

def discover(q="", scope="", pathway="", kind="", status="", today=None):
    today = today or date.today()
    words = q.casefold().split()
    matches = []
    for r in RECORDS:
        current = deadline_status(r, today)
        if scope and r["scope"] not in (scope, "US"):
            continue
        if pathway and r["pathway"] not in (pathway, "all"):
            continue
        if kind and r["kind"] != kind:
            continue
        if status and current != status:
            continue
        hay = " ".join((r["name"], r["sponsor"], r["terms"], r["pathway"])).casefold()
        if not all(word in hay for word in words):
            continue
        matches.append(dict(r, status=current, reviewed=REVIEWED))
    return sorted(matches, key=lambda r: (r["status"] == "closed", r["name"]))

router = APIRouter(prefix="/api/scholarships", tags=["Scholarship Intelligence"])

@router.get("/status")
def scholarship_status():
    return {"ready": True, "count": len(RECORDS), "reviewed": REVIEWED, "warning": WARNING}

@router.get("/search")
def scholarship_search(q: str = Query("", max_length=120),
                       scope: str = Query("", pattern=r"^(|TX|US)$"),
                       pathway: str = Query("", pattern=r"^(|community_college|transfer|nursing)$"),
                       kind: str = Query("", pattern=r"^(|scholarship|scholarship_directory|service_scholarship|grant|resource)$"),
                       status: str = Query("", pattern=r"^(|closed|unverified|published_window)$")):
    matches = discover(q, scope, pathway, kind, status)
    return {"total": len(matches), "results": matches, "reviewed": REVIEWED, "warning": WARNING}
