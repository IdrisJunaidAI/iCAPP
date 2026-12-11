"""Integrated journey orchestration: deterministic navigation, never eligibility."""
from typing import Literal
from fastapi import APIRouter

ROUTE = Literal["first_year","transfer","health_sciences","returning"]
WARNING = ("Exploration and review only. Historical evidence is not current program availability, "
           "admission, licensure, funding or transfer eligibility. The student and institution retain decision authority.")
STEPS = {
 "programs": ("Discover academic programs","Academic Program Intelligence","Review historical awards and verify current programs."),
 "colleges": ("Discover colleges","Nationwide Discovery","Explore institutions and published tuition; verify exact charges."),
 "careers": ("Explore career pathways","Career Pathways","Review national occupation evidence and related academic fields."),
 "nursing": ("Verify nursing pathways","Nursing Navigator","If pursuing nursing, verify exact credential, board approval, accreditation and policy; other health sciences programs have separate requirements."),
 "transfer": ("Review transfer pathways","Transfer Intelligence","Request official credit and degree applicability evaluation."),
 "compare": ("Compare reviewed colleges","Compare Colleges","Choose institutions to compare; historical metrics are not personal outcomes."),
 "outcomes": ("Review financial outcomes","Financial Outcomes","Compare reported institutional cohorts and missing measures."),
 "scholarships": ("Explore funding","Scholarship Intelligence","Check separate sponsor requirements and current availability."),
 "workspace": ("Review saved evidence","My Workspace","Review or remove saved colleges, programs and preparation tasks."),
 "companion": ("Build application plan","Application Companion","Enter confirmed dates; review tasks and submit personally."),
}
ROUTES = {
 "first_year": ("programs","colleges","careers","compare","outcomes","scholarships","workspace","companion"),
 "transfer": ("programs","colleges","transfer","careers","compare","outcomes","scholarships","workspace","companion"),
 "health_sciences": ("programs","colleges","nursing","careers","compare","outcomes","scholarships","workspace","companion"),
 "returning": ("programs","colleges","compare","outcomes","scholarships","workspace","companion"),
}

def module_summary(modules):
    """Do not confuse evidence availability with completeness or security."""
    rows = [dict(id=key, label=label, ready=bool(ready), count=count, unit=unit)
            for key,label,ready,count,unit in modules]
    return dict(ready=all(r["ready"] for r in rows), modules=rows,
                ready_count=sum(r["ready"] for r in rows), total=len(rows),
                warning="Readiness indicates local evidence or functionality availability, not live source freshness or independent certification.")

router=APIRouter(prefix="/api/integrated", tags=["Integrated MVP"])

@router.get("/journey")
def journey(route: ROUTE="first_year"):
    return dict(route=route, steps=[dict(id=k,title=STEPS[k][0],page=STEPS[k][1],action=STEPS[k][2]) for k in ROUTES[route]],warning=WARNING)
