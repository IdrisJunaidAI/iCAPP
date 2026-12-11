"""Curated program-specific exit exam evidence. No inferred negative claims."""
REVIEWED='2026-12-10'
LABELS={
 'pass_required':'Passing exit exam required for graduation',
 'required_threshold_unknown':'Exit exam required; passing threshold not verified',
 'course_graded':'Exit exam contributes to course grade; independent graduation gate not verified',
 'no_pass_gate':'Exit exam administered; separate passing score not required for completion',
 'no_exam':'No separate exit exam explicitly confirmed',
 'unverified':'Exit exam policy unverified'}
# Scope: an institution/credential match identifies a relevant published policy, not every campus or track.
POLICIES={
 ('222992','513801','3'):{'status':'required_threshold_unknown','exam':'ATI Comprehensive Exit Exam','scope':'Professional Nursing ADN, Level 4; traditional and mobility student resources','benchmark':None,'attempts':None,'consequence':'Required readiness assessment; independent passing requirement not established by this page.','source':'https://sites.austincc.edu/health/rnsg/student-resources/?lcp_page0=3','period':'Student resources include Spring 2027 instructions'},
 ('228608','513901','2'):{'status':'course_graded','exam':'Exit exam (vendor not identified in cited section)','scope':'Vocational Nursing Level 2 certificate','benchmark':None,'attempts':None,'consequence':'Final semester score contributes to VNSG 2510; weighting follows course outline. Separate passing requirement not stated.','source':'https://www.templecollege.edu/_docs/programs-docs/health-professions-docs/nursing-docs/vn-handbook.html','period':'Online VN student handbook; confirm applicable cohort'},
 ('134079','513801','5'):{'status':'pass_required','exam':'Final exit examination','scope':'Florida Southern College direct-entry BSN','benchmark':None,'attempts':None,'consequence':'Passing required for BSN graduation; numerical minimum and retake rules not specified on cited page.','source':'https://www.flsouthern.edu/academics/academic-programs/rug/nursing.html','period':'Current program page; confirm catalog year'},
 ('483814','513801','3'):{'status':'no_pass_gate','exam':'Standardized comprehensive exit exam (ATI/HESI resources)','scope':'Standard College LPN-to-RN transition only; not a statement about other ADN tracks','benchmark':'79.50% overall Integrated Nursing Concepts course grade, not an exit-exam score','attempts':None,'consequence':'Exam contributes to course grade; separate exam pass is not required for program completion.','source':'https://www.standardcollege.edu/academics/academic-resources/test-taking/','period':'Online testing policy; confirm cohort'},
 ('146348','513801','3'):{'status':'course_graded','exam':'HESI Exit Exam','scope':'Fall 2026 RNUR 2228 syllabus and included nursing testing policy','benchmark':'850 benchmark, not a required passing score for final course competencies','attempts':'Two final-semester exams; second required below 850','consequence':'First attempt counts toward course grade; syllabus does not establish absence of any separate graduation gate.','source':'https://syllabi.kcc.edu/node/1892','period':'Fall 2026 syllabus'},
 ('225423','513801','3'):{'status':'unverified','exam':None,'scope':'Houston Community College (Houston City College), Coleman ADN','benchmark':None,'attempts':None,'consequence':'Official nursing page identifies HESI-A2 as an admissions exam; exit exam policy not established.','source':'https://www.hccs.edu/programs--courses/explore-all-programs/nursing/','period':'Admissions page; not an exit exam handbook'},
 ('225423','513901','2'):{'status':'unverified','exam':None,'scope':'Houston Community College (Houston City College), Coleman vocational nursing','benchmark':None,'attempts':None,'consequence':'HESI-A2 is an entrance exam; no exit exam conclusion follows.','source':'https://www.hccs.edu/programs--courses/explore-all-programs/nursing/','period':'Admissions page; not an exit exam handbook'}
}
def exam_policy(uid,cip,credential):
    v=POLICIES.get((uid,cip,credential))
    if not v:
        v={'status':'unverified','exam':None,'scope':'No program-specific policy reviewed','benchmark':None,'attempts':None,'consequence':'Ask the program for its current handbook, required scores, retakes, remediation and graduation or NCLEX clearance consequences.','source':None,'period':None}
    return {**v,'label':LABELS[v['status']],'reviewed':REVIEWED if v['source'] else None,'note':'Published policy is scoped to the stated program/track and may change. Confirm campus and admission cohort. NCLEX is a separate licensure examination.'}
