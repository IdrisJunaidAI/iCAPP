"""Application planning assistance. No application submission or stored student profile."""
from datetime import date, timedelta
from typing import Literal
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict

REVIEWED="2026-12-10"
WARNING=("Planning targets are suggestions calculated from your entered dates, not official deadlines. "
         "Confirm requirements, time zone, aid and scholarship deadlines separately. "
         "Completion is self-reported; the institution decides admission. No application is submitted.")
ROUTES = {
 "first_year": ("First-year applicant", ("review","transcripts","materials","aid","final_review","submit","receipt")),
 "transfer": ("Transfer applicant", ("review","transcripts","transfer","materials","aid","final_review","submit","receipt")),
 "health_sciences": ("Selective health sciences applicant", ("review","transcripts","selective","materials","aid","final_review","submit","receipt")),
 "returning": ("Returning applicant", ("review","transcripts","returning","aid","final_review","submit","receipt")),
}
TASKS = {
 "review": ("Verify current program, application type and official deadline", 30),
 "transcripts": ("Request required official transcripts and verify delivery instructions", 21),
 "transfer": ("Request official transfer credit and degree applicability review", 21),
 "selective": ("Verify separate program application, prerequisites and any required assessments", 28),
 "materials": ("Prepare any required statements, recommendations and other documents", 14),
 "returning": ("Confirm readmission, holds and updated program requirements", 21),
 "aid": ("Check separate school, state, federal and scholarship deadlines", None),
 "final_review": ("Review application and required materials with advisor", 7),
 "submit": ("Submit personally through the official portal and check payment if required", 2),
 "receipt": ("Confirm receipt and outstanding requirements in official portal", None),
}
RESOURCES = (
 ("HCC application types","https://www.hccs.edu/admissions/apply--enroll/","Choose the application that fits your situation."),
 ("HCC new student application","https://www.hccs.edu/admissions/apply--enroll/new-student-application/","Review first-time student steps."),
 ("HCC health sciences application","https://www.hccs.edu/admissions/apply--enroll/apply-to-a-health-sciences-program/","Verify selective program application separately."),
 ("HCC returning student application","https://www.hccs.edu/admissions/apply--enroll/returning-student-application/","Review readmission steps."),
 ("Common App guides","https://www.commonapp.org/apply/student-guides-and-resources/","Review first-year and transfer guidance for participating institutions."),
 ("Federal Student Aid deadlines","https://studentaid.gov/articles/3-fafsa-deadlines/","School, state and federal aid deadlines can differ."),
)
class PlanRequest(BaseModel):
    model_config=ConfigDict(extra="forbid")
    route: Literal["first_year","transfer","health_sciences","returning"]
    as_of: date
    application_deadline: date | None = None
    aid_deadline: date | None = None

def build_plan(p: PlanRequest):
    for value in (p.as_of,p.application_deadline,p.aid_deadline):
        if value is not None and not 2000 <= value.year <= 2100:
            raise HTTPException(422,"Dates must be between 2000 and 2100.")
    rows=[]
    for id in ROUTES[p.route][1]:
        title,offset=TASKS[id]
        target=(p.aid_deadline if id=="aid" else p.application_deadline-timedelta(days=offset)
                if p.application_deadline is not None and offset is not None else None)
        status="unverified_date" if target is None else "past_target" if target<p.as_of else "due_today" if target==p.as_of else "upcoming"
        rows.append(dict(id=id,title=title,target_date=target.isoformat() if target else None,
                         status=status,date_basis="student_entered_aid_deadline" if id=="aid" and target else
                         "suggested_application_offset" if target else "no_date",completed=False))
    deadline_status="unverified_date" if not p.application_deadline else "past_deadline" if p.application_deadline<p.as_of else "due_today" if p.application_deadline==p.as_of else "upcoming"
    return dict(route=p.route,route_label=ROUTES[p.route][0],as_of=p.as_of.isoformat(),
                application_deadline=p.application_deadline.isoformat() if p.application_deadline else None,
                aid_deadline=p.aid_deadline.isoformat() if p.aid_deadline else None,
                deadline_status=deadline_status,tasks=rows,warning=WARNING)

router=APIRouter(prefix="/api/companion",tags=["Application Companion"])
@router.get("/status")
def status():
    return dict(ready=True,routes=[dict(id=k,label=v[0]) for k,v in ROUTES.items()],reviewed=REVIEWED,warning=WARNING)

@router.get("/resources")
def resources():
    return dict(results=[dict(name=n,source=u,action=a,reviewed=REVIEWED) for n,u,a in RESOURCES],warning=WARNING)

@router.post("/plan")
def plan(p: PlanRequest):
    return build_plan(p)
