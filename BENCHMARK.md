# iCAPP product benchmark | December 10, 2026

## Purpose
Improve the student experience before preparing academic deliverables. Preserve simple navigation, optional preferences, no account requirement, transparent data and human authority.

## Public feature review (not hands-on competitor usability test)
| Product | Publicly documented capability | Implication for iCAPP |
|---|---|---|
| CollegesRef | Explainable similarity, side-by-side comparisons, net price and outcomes | Compare real schools directly; improve costs/outcomes coverage |
| CollegeLens | Up to four schools, free no-account comparison | Keep compare workflow simple and avoid mandatory sign-in |
| UniScorecard | Federal college/program cost and outcome comparisons | Add source-vintage-aware cost and outcome evidence |
| BigFuture | College and career search, quiz, scholarships and planning | Connect educational pathways with career and funding exploration |
| CollegeVine | Sage AI counseling | Make advice conversational but grounded; live external generation currently disabled |
| Niche | Rankings, reviews, direct admissions and scholarships through partners | Build trust with useful evidence; do not claim partnerships or admission authority |

Sources: https://www.collegesref.com/methodology ; https://www.collegesref.com/compare ; https://collegelens.ai/compare-schools ; https://uniscorecard.com/ ; https://bigfuture.collegeboard.org/about-us ; https://www.collegevine.com/sage ; https://www.niche.com/about/college-search/ . Federal net-price resource: https://collegecost.ed.gov/net-price .

## Implemented response
Version 2.1 adds comparison of up to four real institutions with tuition, ownership, location, institutional level, historical subject/credential award evidence, budget status and official links. No new model was fitted. Cost data remain historical tuition, not total cost or individual net price. Missing and zero values are explicitly handled.

## Product acceptance plan (targets, not measured outcomes)
Use the same tasks across iCAPP and comparable public competitors, with 5–8 representative students including community college, nursing and transfer applicants. Record task completion without assistance, elapsed time, navigation errors, source comprehension and ease rating. Proposed targets: at least 90% successful tasks, compare two institutions in 60 seconds or less, mobile layout without page-wide horizontal overflow, source evidence understood correctly, average ease rating at least 4/5. Small-sample findings are directional, not statistical proof of superiority.
Tasks: find a Texas associate nursing option; compare two schools on historical cost and program evidence; identify official current tuition and approval source; save options and resume after reload; complete one planning task. Record failures and revise. Evaluate desktop and mobile, keyboard navigation, contrast and accessibility with assistive technology. Measure real latency including cold start separately.

## Next gaps
Real net price and aid/outcome fields with comparable definitions, searchable current program approval sources, career pathways, richer school profiles, student-tested search vocabulary, accessible UX validation. Secure cloud sync and paid model generation are optional future investments; not mandatory for the core product. Do not fabricate outcomes or rank schools on missing data.

Academic report, PPTX and demonstration packaging follow product validation.
