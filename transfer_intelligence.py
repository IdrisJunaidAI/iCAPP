"""Transfer evidence discovery, not a credit evaluation or admission decision."""
from fastapi import APIRouter, Query

REVIEWED = "2026-12-10"
SOURCE = "https://www.hccs.edu/programs--courses/university-transfer--degree/partner-university--transfer-agreements/articulation-agreements/"
WARNING = ("Selected published HCC pathway listings, not a comprehensive transfer catalog or signed agreement verification. "
           "Confirm current agreement, cohort, degree plan, grades, prerequisites and course applicability with both institutions. "
           "No credit or admission guarantee.")
# Exact program scope from the sending institution's published table; not course equivalencies.
ROWS = (
    ("uh-nursing","University of Houston","TX","AAS","Nursing","Gessner College of Nursing BS pathway","nursing"),
    ("uh-engineering","University of Houston","TX","AS","Engineering Science","Engineering Academy","engineering"),
    ("uh-business","University of Houston","TX","AA","Business","Bauer College of Business BBA pathway","business"),
    ("uhd-cs","University of Houston Downtown","TX","AS","Computer Science","BS in Computer Science","computing"),
    ("uhd-business","University of Houston Downtown","TX","AA","Business","Bachelor of Business Administration","business"),
    ("uhd-applied","University of Houston Downtown","TX","AAS","Various AAS plans","BAAS in Applied Administration","applied"),
    ("lamar-nursing","Lamar University","TX","AAS","Nursing","BS in Nursing","nursing"),
    ("lamar-cs","Lamar University","TX","AS","Computer Science","BS in Computer Science","computing"),
    ("hcu-nursing","Houston Christian University","TX","AAS","Nursing","BS in Nursing","nursing"),
    ("hcu-cs","Houston Christian University","TX","AS","Computer Science","BS in Computer Science","computing"),
    ("pv-education","Prairie View A&M University","TX","AA","Teaching","BA in Teacher Education","education"),
    ("tamu-engineering","Texas A&M University College Station","TX","AS","Engineering Science","Engineering Academy","engineering"),
    ("shsu-applied","Sam Houston State University","TX","AAS","Various AAS plans","Bachelor of Applied Arts and Sciences","applied"),
    ("ls-cyber","Lone Star College","TX","AAS","Computer Networking / Cyber Security","BAT in Cyber Security","computing"),
    ("loyola-biology","Loyola University New Orleans","LA","AS","Biology Majors","BS in Biology","science"),
    ("loyola-business","Loyola University New Orleans","LA","AA","Business","Bachelor of Business Administration","business"),
)
RESOURCES = (
    ("Texas Direct","https://www.highered.texas.gov/texas-direct/","Texas public institution core and approved field of study transfer framework. Verify applicable curriculum and major."),
    ("Texas Core Curriculum","https://www.highered.texas.gov/new-program-development/texas-core-curriculum/","Verify approved core curriculum courses; do not assume elective credit satisfies a major."),
    ("Transfer dispute","https://www.highered.texas.gov/transfer-dispute/","State process for disputed core or field of study credit; confirm scope and contact the institutions."),
    ("HCC transfer planning","https://www.hccs.edu/programs--courses/university-transfer--degree/transfer-planning--advising/","Meet a transfer advisor and verify the current degree plan."),
    ("UH equivalency guides","https://www.uh.edu/undergraduate-admissions/apply/transfer/transfer-equivalency-guides/index","Major-specific guides are credit references, not admission criteria."),
    ("UH transfer credit","https://www.uh.edu/undergraduate-admissions/apply/transfer/transferring-credit/index.php","Review receiving institution rules and request an official evaluation."),
    ("UHS Transfer Gateway","https://www.uh.edu/undergraduate-admissions/apply/transfer/uhs-transfer-gateway/index.php","Compare possible credits using the receiving system's official tools."),
)
CHECKS = [
    "Confirm the exact sending degree and receiving major with an advisor.",
    "Obtain the current signed agreement or official transfer plan and confirm the catalog year.",
    "Request an official transcript evaluation; distinguish accepted credit from degree-applicable credit.",
    "Verify minimum grades, prerequisites, residency requirements and any program-specific admission.",
    "For nursing, verify licensure, accreditation and any RN progression requirements separately.",
    "Review financial aid and scholarship deadlines before enrollment."
]
def discover(q="", state="", credential="", pathway=""):
    terms = q.casefold().split()
    results = []
    for id, target, st, cred, major, degree, category in ROWS:
        if state and state != st or credential and credential != cred or pathway and pathway != category:
            continue
        if not all(t in ("Houston City College "+target+" "+major+" "+degree+" "+category).casefold() for t in terms):
            continue
        results.append(dict(id=id, sending="Houston City College", receiving=target, state=st, credential=cred,
                            sending_major=major, receiving_program=degree, pathway=category,
                            evidence_status="published_listing", agreement_current=None,
                            credits_accepted=None, credits_applicable=None, source=SOURCE, reviewed=REVIEWED))
    return sorted(results, key=lambda r: (r["receiving"], r["sending_major"], r["id"]))

router = APIRouter(prefix="/api/transfer", tags=["Transfer Intelligence"])
@router.get("/status")
def status():
    return dict(ready=True, count=len(ROWS), sending_institutions=1,
                receiving_institutions=len({r[1] for r in ROWS}), reviewed=REVIEWED, warning=WARNING)

@router.get("/search")
def search(q: str = Query("", max_length=120), state: str = Query("", pattern=r"^(|TX|LA)$"),
           credential: str = Query("", pattern=r"^(|AA|AS|AAS)$"),
           pathway: str = Query("", pattern=r"^(|nursing|engineering|business|computing|applied|education|science)$")):
    results=discover(q,state,credential,pathway)
    return dict(total=len(results), results=results, warning=WARNING)

@router.get("/resources")
def resources():
    return dict(results=[dict(name=n,source=u,action=a,reviewed=REVIEWED) for n,u,a in RESOURCES],
                checks=CHECKS, warning=WARNING)

@router.get("/credit-review")
def credit_review(completed: int = Query(...,ge=0,le=300),
                  accepted: int | None = Query(None,ge=0,le=300),
                  applicable: int | None = Query(None,ge=0,le=300)):
    from fastapi import HTTPException
    if (accepted is not None and accepted>completed) or (applicable is not None and (accepted is None or applicable>accepted)):
        raise HTTPException(422,"Applicable credits require an accepted-credit value and cannot exceed it or completed credits.")
    return dict(completed=completed, accepted=accepted, applicable=applicable,
                not_accepted=completed-accepted if accepted is not None else None,
                accepted_not_applicable=accepted-applicable if applicable is not None else None,
                not_applied=completed-applicable if applicable is not None else None,
                warning="Arithmetic on user-entered figures from an official evaluation only; not a transfer estimate or credit decision.")
