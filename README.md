# iCAPP: College Application Intelligence and Student Decision Support System

ITAI 2372 | Artificial Intelligence Applications | Houston Community College | Fall 2026

iCAPP (Intelligent College Application) is an intelligent college application and student decision support platform designed to simplify the process of identifying educational opportunities and preparing college applications. This independent academic release includes nationwide IPEDS discovery, real institutional ML, a synthetic teaching demonstration and a curated Texas affordability directory. It is not a live admissions service.

**Version 3.0.0 | Integrated research MVP | Intelligence for Your Academic Future**

[Launch iCAPP](https://icapp-uucb.onrender.com) · [API documentation](https://icapp-uucb.onrender.com/docs) · [Public module availability](https://icapp-uucb.onrender.com/api/integrated/status)

Production promotion and public functional qualification are tracked in GitHub Actions and Render; version labels alone are not evidence of release approval. Version 3.0 remains an academic MVP and invitation-only account pilot, not a certified admissions or student-records system.

[Code of conduct](CODE_OF_CONDUCT.md) · [Contributing](CONTRIBUTING.md) · [License notice](LICENSE) · [Security](SECURITY.md) · [Quality limitations](LIMITATIONS.md)

[![Qualified release 3.0: 88 tests passed](https://img.shields.io/badge/Qualified%20release%203.0-88%20tests%20passed-brightgreen)](https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48703276609) [![Application and account validation](https://github.com/IdrisJunaidAI/iCAPP/actions/workflows/accounts.yml/badge.svg?branch=main)](https://github.com/IdrisJunaidAI/iCAPP/actions/workflows/accounts.yml)

**Production release 3.0 validation evidence:** 88 Python regression tests, both browser suites, all four production workflows, and nine core modules passed public qualification. [Exact production validation](https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48703276609) · [Qualified release](https://github.com/IdrisJunaidAI/iCAPP/pull/8).

[Student quickstart](docs/student-quickstart.md) · [Architecture](docs/architecture.md) · [Validation guide](docs/validation.md) · [Concise project overview](docs/project-overview.md)

**Production release 2.9 validation evidence:** 81 Python tests, both browser suites, four GitHub workflows and public production qualification passed. [Production validation](https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48702016911).

**Production release 2.8 validation evidence:** 74 Python tests, both browser suites, four GitHub workflows and public production qualification passed. [Production validation](https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48701181269).

**Production release 2.7 validation evidence:** 68 Python tests, both browser suites, four GitHub workflows and public production qualification passed. [Production validation](https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48691531486).

**Previous production release 2.6 validation evidence:** 62 Python tests, JavaScript workspace/account tests, and both browser suites passed, including nursing exit exam evidence filtering and guest/account isolation. [Exact validation run](https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48687905407). Subsequent documentation-only badge update does not alter tested code.

**Previous release 2.5 validation evidence:** 58 Python tests, JavaScript account and workspace tests, and both browser suites passed on the exact application code. [Career release validation](https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48685921864). The subsequent merge reconciles only documentation.

**Previous release 2.4 validation evidence:** 55 Python tests, JavaScript account/workspace tests and both browser suites passed for the final 2.4 staging commit. [Exact validation run](https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48684505789). Private account pilot and cloud save were independently verified in 2.3; public signup remains disabled. Validation does not imply independent security certification or a usability study.


Repository: https://github.com/IdrisJunaidAI/iCAPP

## Business problem and workflow

Students must compare educational opportunities against academic qualifications, cost and personal preferences while managing application tasks. The workflow starts when a student enters a profile and ends when the student reviews a shortlist and action plan. The institution alone decides admission.

```mermaid
flowchart TD
    S([Start]) --> I[1. Inputs: student profile and institution records]
    I --> P[2. Process: validate and prepare features]
    P --> V{Profile valid?}
    V -->|No| I
    V -->|Yes| D[3. Decision: segment institutions and rank compatibility]
    D --> E{Eligible options available?}
    E -->|No| H[Human reviews constraints and evidence]
    H --> I
    E -->|Yes| A[4. Action: display ranked options and checklist]
    A --> R{Student accepts shortlist?}
    R -->|No| H
    R -->|Yes| O[5. Outcome: student reviews application plan]
    O --> T([End: student verifies and applies independently])
```

| Stage | AI / software responsibility | Human responsibility |
|---|---|---|
| Inputs | Ordinary form validation; load fictional institution records | Provide accurate hypothetical preferences; decide what information to share |
| Process | Standardize institution features using fitted scaler; reject invalid input | Check provenance, completeness, representativeness and assumptions |
| Decision | K Means assigns learned segments; deterministic eligibility rules and weighted ranking identify compatible options | Interpret evidence, adjust preferences, verify actual institutional requirements |
| Action | Display score components, exclusions and relative-day checklist; export results | Choose shortlist, verify official deadlines and requirements, mark tasks complete |
| Outcome | Display readiness progress; no automatic submission | Student reviews and applies independently; institution decides admission |

## AI fit and Human in the Loop (HITL)

The central business decision is which institutions deserve further student review. A student or advisor currently compares program availability, affordability and institutional characteristics. Incorrect recommendations can waste application fees or time, or hide viable opportunities. iCAPP provides a transparent shortlist, not a final decision.

| Function | Best fit | Authority and reason |
|---|---|---|
| Discover institution segments | AI: unsupervised K Means | Learns structure from historical feature examples; humans validate segment meaning |
| Assign an institution to a segment | AI inference | Nearest learned centroid in standardized feature space; not a judgment of student merit |
| Rank compatibility | Ordinary weighted recommendation logic | Explicit preferences and weights are inspectable; student can change inputs |
| Check GPA, program, transfer and budget | Ordinary rules | Fictional hard constraints; no model needed for stated thresholds |
| Prioritize application tasks | Ordinary checklist logic | Relative days are examples, not verified deadlines or a learned policy |
| Verify costs, deadlines, transfer credits | HITL | Official institution sources and advisors are authoritative |
| Evaluate essays and personal circumstances | HITL | Nuance, authenticity and accountability require student/advisor judgment |
| Decide where to apply and submit | HITL | Student controls choices; no automatic submission |
| Admission decision | Institution only | No individual admission probability or guarantee |
| Monitor model relevance and change weights | HITL with software evidence | Review errors and changes before approving updates |

AI fit test: if another year of reliable data could change a learned pattern, ML may help. If the answer is already specified by policy or arithmetic, use ordinary software. No supervised admission model is trained because trustworthy individual outcome labels are unavailable. No RL or LLM is implemented in this release.

## Architecture

```mermaid
flowchart TD
    U[Student and advisor] --> UI[Browser workspace]
    UI --> API[FastAPI: input validation and orchestration]
    API --> W[Business workflow: Inputs / Process / Decision / Action / Outcome]
    W --> ML[K Means inference: learned centroids]
    W --> RULE[Eligibility rules and weighted ranking]
    ML --> EX[Evidence and explainable results]
    RULE --> EX
    EX --> HITL{Student review}
    HITL -->|Revise| UI
    HITL -->|Accept| PLAN[Shortlist and readiness checklist]
    PLAN --> U
    DATA[(Synthetic institution dataset)] --> ML
    DATA --> RULE
    TRAIN[Offline training and held out evaluation] --> ML
```

Render serves both the browser and API from one Python service. Student profiles are processed in memory and not stored server side. The browser shortlist and checklist are session state only. This description applies to the original synthetic demonstration only. Later releases include a private account pilot, optional cloud workspace persistence, and separate public institutional snapshots. Avoid entering sensitive student information.

## Data, Model, Metric, Human

| Component | Implementation |
|---|---|
| Data | 60 fictional institutions, tuition, enrollment, graduation rate, program, location, GPA and transfer fields |
| Model | StandardScaler and K Means with 3 clusters; server performs nearest-centroid inference; separate explicit ranking logic |
| Metric | Held out silhouette score 0.701 (15 synthetic records); 45 fit records; constraint and reproducibility checks |
| Human | Student/advisor interprets segments and recommendations; institution retains admissions authority |

### Model lifecycle (Module 2)
1. Data preparation: reproducible seeded fictional dataset, fixed fit and evaluation split.
2. Features: tuition, enrollment size, graduation rate; scaler fitted only on training records.
3. Training: K Means, three clusters, seed 2372, 20 initializations.
4. Validation: silhouette on held out standardized records and prediction reproducibility. Silhouette measures separation, not recommendation accuracy or admission probability.
5. Monitoring: health endpoint and documented model checks. Production drift, alert review and retraining require future real data and human approval; no continuous monitoring is claimed.

## Run locally

```bash
python -m venv .venv
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```

Activate the virtual environment before installing dependencies. Open http://localhost:8000. API docs: http://localhost:8000/docs. Health: /health. Model card data: /api/model. POST /api/recommend accepts validated GPA, budget, major, state, size and transfer preference.

To reproduce model training, install requirements-training.txt and run python build.py. The server uses exported data and learned parameters, so training libraries are not required at runtime. Restart the server after retraining.

## Deploy on Render

Upload the contents of this folder to the root of a dedicated GitHub repository. In Render, create a Web Service from that repository or use the included render.yaml Blueprint. Choose the free instance if available. Build command: `pip install -r requirements.txt`. Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`. Health check: `/health`. Confirm the public URL and test recommendations after deployment. No paid service is required by the code. Hosting plan availability is account dependent.

## Automated tests

Install runtime and test requirements, then run `python -m unittest -v test_app`. The original eight tests covered the homepage, health, model metrics, ranking order, cluster reproducibility, budget constraints, input validation, program and transfer constraints. The qualified 3.0 release has 88 Python regression tests and two browser acceptance suites. See the current validation guide for the complete commands.

## Demonstration and checks

Change GPA, budget and major; verify scores and explanations update through the API. Set budget to zero to observe no eligible options. Submit an invalid GPA to the API and expect HTTP 422. Shortlist an eligible fictional college, complete tasks and export CSV. Show Architecture and Model Evaluation to explain model versus rules and the human boundary.

## Course knowledge and provenance

Prof. Yuexin Mao, ITAI 2372, HCC, Fall 2026. Module 1: How Work Happens and Where AI Fits In (workflow and Data, Model, Metric, Human). Session 2: From Data to Decision (five stages, task versus paradigm). Module 3: Healthcare (prioritization and human authority). Module 4: Finance (thresholds, error costs and explainability). Module 5: Manufacturing (monitoring and anomaly awareness). Module 6: Retail and Supply Chain (recommendation and generation). Module 7: Transportation (optimization and reward learning). Only Modules 1 through 7 were available. Course concepts guide design; course documents are not model training data. No claim is made that every technique is implemented.

Federal institutional sources: https://collegescorecard.ed.gov/ and https://nces.ed.gov/ipeds/; verify current programs, admissions and deadlines with official institutions. IPEDS is integrated in the national catalog; College Scorecard remains an alternative source.

## Release limitations

Academic demonstration with production-style HTTP serving, not a production-validated student advising product. Fictional data deliberately contains clusters; real world generalization is untested. Ranking weights are design assumptions, not learned preferences. No actual admissions, financial aid, transfer credit or scholarship decisions. The original synthetic demonstration had no authentication, durable storage, LLM or external retrieval. See later release sections for the invitation-only account and optional grounded advisor features. Public deployment must be verified separately.

## Version 1.3: Real College Discovery

GET /api/institutions?q=Houston searches a curated directory in institutions.json by name, city or type. Official admissions links and guidance were reviewed on December 10, 2026. The real directory is separate from synthetic model training and ranking. Unknown tuition, GPA, programs and deadlines are stored as null, not invented. Students and advisors verify these with official sources before acting. The existing synthetic model and its metrics are unchanged. The business workflow for real discovery is Inputs (search preferences) → Process (filter sourced records) → Decision (human reviews relevance) → Action (open official admissions source) → Outcome (informed shortlist). Search is conventional software, not ML. No real institution ranking, live Scorecard ingestion or retraining is claimed. Hypothetical profile values are transmitted to the recommendation API and processed in memory; avoid identifying information. 

## Version 1.4: Real affordability intelligence

Official 2026-2027 academic charge estimates are stored in institutions.json, with source, assumptions, residency and review date. POST /api/compare-costs accepts budget and residency (resident, out_of_district, nonresident). It returns published charge ranges and whether the entire range fits, overlaps, or exceeds the budget before aid. Texas resident out-of-district changes HCC only. No institution is excluded; verify actual net price, aid, course fees, residency and program requirements. HCC uses 30 credits in two terms and applies its activity fee cap and recreation fee. UT Austin reports a range. Rice assumes entry in 2024 or later. These are not identical cost definitions or individualized quotes. Business workflow: Input budget/residency → Process retrieve sourced charges → Decision compare range with budget (ordinary arithmetic) → Action present sources and human review checkbox → Outcome student/advisor verifies costs. The checkbox is session UI only, not an audit record. Synthetic K Means remains a separate academic demonstration; five real schools are insufficient to claim a validated real ML model. No individual admissions prediction or scholarship guarantee.


## Nationwide discovery (1.5)
The official College Scorecard institution and field-of-study bulk releases dated November 2 and October 15, 2026 are the intended inputs. Run `python import_scorecard.py` to download and compile a compact snapshot. Alternatively supply the two official ZIPs with `--institution` and `--program`. No API key is needed. The importer joins records by UNITID, limits scope to the 50 states and DC, keeps missing values null, and identifies reported nursing awards using CIP 5138 and 5139. Predominant degree codes 2 and 3 correspond to associate and bachelor awards; these filters do not enumerate every program or institution's legal level. Nursing awards are historical evidence, not verified current ADN, BSN, LPN, LVN or other program availability. Verify exact credential, campus, state board approval, and accreditation separately via ACEN, CCNE and applicable state boards.

The national snapshot is generated and can be committed by the GitHub Actions snapshot workflow. Render loads a validated snapshot at startup when present; otherwise it imports automatically. Version 1.5.1 automatically attempts the public import at application startup on Render without blocking the health endpoint. The existing build command (`pip install -r requirements.txt`) and start command need no changes. A failed import preserves Texas discovery and synthetic ML. Subsequent national requests can retry after a 15-minute cooldown; only one import runs per process. GET /api/national/status reports the import state, actual validated counts, coverage, release dates and archive SHA-256 fingerprints; GET /api/national/search responds 503 until ready. The importer tries the November/October 2026 release pair, June 2026 pair, then the May/April 2025 pair listed on data.gov. If all Scorecard sources fail, the importer uses the independently published NCES IPEDS institutional directory and completions files (2025, then 2024); historical 2023–24 tuition is optional. Actual selected sources and vintages are reported. ZIP responses, CSV schema, 51 jurisdictions, at least 1,000 institutions and at least 100 nursing-related institutions are required before publishing a snapshot. Render free storage is ephemeral, so a restart may require a new import. The manual CLI is optional. Set ICAPP_DISABLE_AUTO_IMPORT=1 for offline tests. Snapshot sources: https://collegescorecard.ed.gov/data/ . Tuition is historical institution-level data, not personal net price or program charges.

Business workflow: Inputs (state, pathway, budget) → Process (validate, join and filter public data) → Decision (deterministic budget comparison; no admission classification) → Action (show sourced options and review checkbox) → Outcome (student/advisor checks current program and chooses next action). Human review is required for nursing board approval, accreditation, transfer credits, financial aid, deadlines and application submission. No automated admission decision. This module is ordinary software; the synthetic K Means model is unchanged. National catalog import and deployment were validated; the separate real model is documented below.

### Official IPEDS fallback and snapshot automation

The College Scorecard server returned HTTP 403 for each of the three attempted release pairs on GitHub Actions. The IPEDS 2025 archive attempt returned HTTP 404; the official 2024 IPEDS directory and completions import succeeded, reporting 5,912 institutions and 2,513 institutions with reported nursing-related awards, covering all 50 states and DC. Source: https://nces.ed.gov/ipeds/datacenter/DataFiles.aspx?gotoReportId=7&year=2024 . The IPEDS institutional level filter uses ICLEVEL (2 = at least two but less than four years, 1 = four years or above); it is not equivalent to Scorecard predominant degree. Nursing-related completions use the first four digits of six-digit CIP codes 5138 or 5139 with positive award counts, and AWLEVEL retains its IPEDS meaning. Historical tuition from IC2023_AY, when available, is tuition only, not mandatory fees or personal net price. Missing values are null. The national dataset is not a list of approved nursing programs; human verification of exact program, accreditation, board approval and current cost remains required. The snapshot workflow validates data and commits only successful output; a Git push never force-overwrites concurrent edits. The initial successful import did not commit because the subsequent summary step failed; that reporting step was revised.


## Version 1.6: Real institutional machine learning

The decision supported is **which institutions are comparable to an institution the student is considering**, not admission eligibility. K Means discovers institutional patterns; exact nearest-neighbor retrieval finds comparable institutions using the same feature representation. Human decisions remain authoritative.

### Data, Model, Metric, Human

| Component | Implementation |
|---|---|
| Data | 5,912 IPEDS HD2024/C2024_A institutions across 50 states and DC. Undergraduate historical tuition from IC2023_AY (2023–24). 3,426 records have both tuition values; 2,486 lack one or both. No fabricated enrollment, completion or tuition. |
| Model | Eight features: log1p in-state and out-of-state tuition; three one-hot institutional level indicators and three one-hot ownership indicators. Standardize only numerical features using training statistics. Fixed four-cluster K Means (seed 2372, 20 initializations); exact Euclidean nearest neighbors, same-level filter by default. |
| Metric | Stratified 80/20 institution-level split by level. Held-out silhouette and Davies-Bouldin; exported inference must reproduce scikit-learn labels on the holdout. See real_model.json and GET /api/real/model for measured values. Metrics do not measure student satisfaction, educational quality or admission accuracy. |
| Human | Choose anchor and filters; review source; accept for further review, reject, or clear decisions. Review current costs, academic program, licensure eligibility and aid separately. No automated applications or admission decisions. |

### Business workflow and responsibility
```mermaid
flowchart TD
    S([Start]) --> I[Inputs: anchor institution and student preferences]
    I --> P[Process: validate catalog fingerprint and available features]
    P --> D{Required features available?}
    D -->|No| X[Human: select another anchor or use unranked discovery]
    X --> I
    D -->|Yes| M[Decision support: K Means segment and nearest neighbors]
    M --> A[Action: compare tuition differences and institutional characteristics]
    A --> H{HITL: review source and decide}
    H -->|Reject or revise| I
    H -->|Accept for further review| O[Outcome: reviewed college options]
    O --> E([End: student verifies and applies independently])
```
The software handles validation, feature transformation, fixed eligibility filters and display. AI handles learned cluster assignments; similarity retrieval uses distances rather than learned admission labels. Humans choose the anchor, interpret suitability, check institutional evidence and decide whether to pursue each option. Rejection and acceptance are browser session state, not a persistent audit log.

### Reproduction and monitoring
`python train_real.py` after installing scikit-learn 1.6.1 and numpy 2.2.6 builds real_model.json from scorecard_catalog.json. The separate GitHub Actions workflow tests and publishes the artifact. Runtime uses pure Python inference; the free Render configuration is unchanged. The model stores a canonical catalog SHA-256 and inference fails closed when the artifact and dataset mismatch. Model coverage is reported by institutional level; records lacking required features remain searchable but are excluded from comparison. Less-than-two-year institutions are especially underrepresented in the tuition subset. Retrain after data refresh. No continuous drift detection, demographic fairness assessment or outcome-label validation is claimed. An alternative source with a different schema is not silently treated as IPEDS.

Endpoints: GET /api/real/model and GET /api/real/similar?id=UNITID (optional state, category, same_level, limit). Use Nationwide Discovery and select Find similar colleges. View Real ML Intelligence for metrics and HITL review. The original synthetic College Matching and Model Evaluation pages are teaching demonstrations, not real admissions predictions. Real ML covers historical tuition and institution sector, not rankings or probability of acceptance.


### Measured training results (December 10, 2026)
Training workflow: https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48665737430 . Actual artifact: real_model.json. The initial run trained on 2,740 institutions and evaluated 686 independent holdout institutions; silhouette 0.394929, Davies-Bouldin 0.82619. Exported pure Python inference reproduced all 686 holdout cluster labels. Twenty-one backend, importer and real ML regression tests passed, and Node JavaScript syntax validation passed. These are internal validation metrics, not predictive accuracy or external student outcome validation.

| Learned segment | Training members | Median in-state tuition | Median out-of-state tuition |
|---|---:|---:|---:|
| 1 | 809 | 35,878 | 35,950 |
| 2 | 744 | 3,562 | 7,504 |
| 3 | 1,183 | 11,160 | 15,000 |
| 4 | 4 | 0 | 0 |

Segment 4 is a small group of reported zero-tuition records (two holdout assignments). Investigate the source and current actual costs before interpreting these as free attendance. Segments are descriptive, not rankings. The observed tuition subset is heavily underrepresented for institutions under two years (47 of 1,658); discovery remains available for institutions excluded from ML. Similarity retrieval is not independently validated against human relevance labels.

Browser smoke test: browser_smoke.py checks national search, anchor selection, model evidence, acceptance after source acknowledgement, rejection, clearing the decision and affordability rendering. The browser GitHub workflow is separate from training. The initial run could not install Chromium on the default Ubuntu 26.04 runner, so the workflow now uses Ubuntu 24.04. Inspect the Actions results for the actual test status.


## Version 1.7: Academic program and knowledge intelligence

The academic program index is derived from the same IPEDS C2024_A archive as the validated national catalog. SHA-256 equality is required before importing. The program index retains distinct institution, six-digit 2020 CIP and award-level combinations with positive first-major award counts (MAJORNUM=1); aggregate award levels and aggregate CIP codes are excluded to avoid double counting. NCES may impute missing responses. Records describe historical awards from July 2023 through June 2024, not current offerings or unique people. The separate program_index.json file leaves the national ML catalog fingerprint unchanged. Search supports any two-, four- or six-digit CIP code and a curated vocabulary of common subjects; exact titles are only provided for mapped codes, otherwise the broad family and exact code are shown. It is not a full semantic title index.

Nursing filters use registered nursing CIP 51.3801, practical/vocational nursing 51.3901, nursing assistant 51.3902, or broad nursing-related groups 51.38 and 51.39. AWLEVEL 3 is associate, 5 bachelor, 7 master, 17–19 doctoral levels; 20 and 21 are distinct short certificates, and 2 and 4 are longer certificates. Exact ADN/BSN designation, RN-to-BSN, ABSN, clinical arrangements, board approval and accreditation must be verified with the institution. No guaranteed pathway or license eligibility is inferred.

The Academic Advisor is a curated official-source retrieval module, not an LLM or RAG generator. It includes Federal Student Aid FAFSA and scholarship information, transfer planning resources, ACEN/CCNE/NCSBN, HRSA Nurse Corps Scholarship and NCES. It does not determine scholarship availability, eligibility, financial awards or transfer credit. Nurse Corps applicants must check current eligibility and service obligation. The program review checklist requires source acknowledgement before adding a program and can be cleared in-session; no persistent audit log.

Workflow: Inputs (subject, geography, credential) → Process (validate source archive, join by UNITID, select positive first-major records) → Decision (rule-based search/filter, not ML) → Action (show evidence and source links, human acknowledgement) → Outcome (student/advisor verifies requirements and chooses further review). The existing trained K Means and nearest-neighbor module remains a separate AI application. No automated application.

Endpoints: GET /api/programs/status; GET /api/programs/search?q=registered%20nursing&state=TX&credential=3; GET /api/advisor/resources?topic=nursing. Run python program_intelligence.py to reproduce the index. GitHub Actions imports, validates, tests and publishes the artifact; Render automatically deploys the resulting commit without configuration changes. If the index is missing or mismatched, program search fails closed while other modules remain available.

Sources: https://nces.ed.gov/ipeds/datacenter/DataFiles.aspx?gotoReportId=7&year=2024 ; https://nces.ed.gov/ipeds/cipcode/Default.aspx?y=56 ; https://studentaid.gov/resources/transfer-students ; https://studentaid.gov/articles/scholarship-tips/ ; https://bhw.hrsa.gov/programs/nurse-corps/scholarship .

The previous release browser acceptance smoke test completed successfully: https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48665995581 . New program index and test results are recorded in the program workflow; production verification is separate.


### Measured program index release (December 10, 2026)
The program import and publication workflow completed successfully: https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48666846969 . The generated index contains 194,504 positive first-major institution/CIP/credential award records, 1,549 distinct six-digit fields and 5,693 institutions. There are 2,603 registered nursing records (including 1,063 associate and 1,079 bachelor records) and 1,028 practical/vocational nursing records; categories overlap and counts are not unique schools or currently approved programs. All 27 automated regression tests and the JavaScript syntax check passed. Program index browser interaction tests are in browser_smoke.py; check their separate workflow status. The previous 1.6 model artifact and dataset are unchanged.


## Version 1.8: Grounded academic advisor

Default mode is deterministic evidence retrieval and extractive response construction, not an LLM. The user asks a question and optionally supplies an explicit subject/CIP, state, credential, historical tuition budget, residency basis or anchor UNITID. Keyword routing identifies nursing, funding, transfer and program topics. The program engine retrieves up to 100 historical matching records, then displays up to five examples (budget sorts only that bounded page, not a comprehensive national ranking). The existing K Means/nearest-neighbor engine supplies up to three similar institutions when a valid anchor is provided. Official guidance is selected from the curated resource list. Every evidence item receives an E-number; every extractive claim references its evidence item. Explicit filters are used; location and degree are not reliably inferred from free text. No conversational memory is sent to the server, and the browser conversation is session-only.

Optional retrieval-augmented generation is implemented using the OpenAI Responses API with strict JSON Schema claims and citations. It is disabled by default. To enable, an authorized service owner must configure OPENAI_API_KEY, ICAPP_LLM_MODEL (a supported structured-output model ID), and ICAPP_ADVISOR_ACCESS_TOKEN (a separate high-entropy secret), as Render environment variables. Do not commit secrets. An authorized user must explicitly consent and provide the advisor token for each generated request. The browser never receives the provider key. The server limits generation to ten attempts per hour per process, caps output at 800 tokens and uses a 25-second HTTP timeout. This is a lightweight guard, not a durable billing or access-control system: restarts reset the limit. API usage may incur charges; configure provider project budgets/limits separately. No external calls in default mode. No live provider call was required for the automated tests; mock generation and fallback tests are not evidence of real provider performance.

The optional LLM receives only the question, retrieved public evidence and limitations; no tools or arbitrary URL retrieval are provided. store=false is requested, not a guarantee of provider zero retention. Do not enter personal or sensitive data. Model output must have allowed citation IDs, nonempty claims and bounded claim lengths, otherwise original evidence is returned. Citation ID validation does not prove factual entailment or eliminate hallucinations. Human review is required, including checking current admissions, deadlines, aid, accreditation and licensure. No automatic acceptance or eligibility decisions.

### Business workflow
Inputs (question and explicit filters) → Process (validate, retrieve and attach evidence IDs) → Decision (is sufficient evidence present? choose extractive answer or authorized optional generation) → Action (display citations, uncertainty and next steps) → Outcome (human reviews, verifies or revises). If no matching evidence exists, the system states the gap and directs the student to official resources; it does not invent programs. The previous real ML remains the trained AI component; optional LLM generation is a distinct inference component.

Endpoints: GET /api/advisor/status and POST /api/advisor/ask. Example body: {"question":"registered nursing in Texas","subject":"registered nursing","state":"TX","credential":"3","budget":5000}. The UI is Grounded Advisor. Test suite: test_grounded_advisor.py and .github/workflows/advisor.yml. No changes to the default Render build or start commands. Previous 1.7 browser test passed: https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48667031837 .
Provider documentation: https://developers.openai.com/api/docs/guides/structured-outputs .


## Version 1.9: Local student workspace and governance

The Quality and Governance page reports on-demand quality evidence for the loaded release. GET /api/governance/quality verifies institutional identifiers, jurisdiction coverage, tuition completeness, reported zero tuition, model/catalog fingerprint and program/archive fingerprint. Coverage is broken down by institutional level. Quality flags are not automatic admission decisions, evidence of fraud or continuous production monitoring. The current release's risk register is a manually defined design assessment, not a certified risk analysis. The national catalog has 5,912 records, no duplicate UNITIDs, 51 jurisdictions, 3,426 model-eligible records, 2,486 records with missing tuition and 11 records with at least one reported zero tuition. These zero values require source verification, not an assumption of free attendance. Model quality metrics are inherited from the evaluated artifact; no student outcome validation or drift baseline is asserted.

The local workspace records human college acceptance/rejection/removal, program review selection/removal, synthetic demo shortlist changes (explicitly labeled synthetic), illustrative readiness task completion/reopening and advisor source acknowledgement/withdrawal. An accepted college or program requires acknowledgement in the interface; rejection may be made without it. College events include the anchor, model version, historical tuition year, distance, source URL, acknowledgement status and a controlled decision reason. Program events include the historical award record and release. Advisor acknowledgements retain evidence IDs, source titles/URLs and response mode, not question text, generated text, tokens or personal profile data. Each event records local UTC time, sequence, action and before/after snapshots. Clearing an individual decision preserves its history. Clearing all local records after confirmation deletes history and current records. A history limit of 1,000 events requires export/reset before further changes. A failed storage write does not silently mark a decision saved. If browser storage is unavailable, session-only mode is displayed. A storage-change event and revision check reduce stale-tab overwrites but do not provide transactional cross-tab concurrency.

Local storage is scoped to the browser origin and profile. It survives reloads and ordinary Render restarts but can be cleared, modified, lost, exposed on a shared device or become unavailable in private browsing. No centralized student account, encryption, identity verification, immutable audit trail, backup/restore service or cross-device synchronization is provided. Do not use this prototype as a regulated QA system or enter identifying information. Export review evidence as JSON includes current local records, event history and the most recently retrieved quality snapshot, if available. The export is not signed or independently verified. Export before clearing if you need to retain it. The grounded conversation itself remains session-only.

Business workflow: Inputs (student intent and official evidence) → Process (retrieve data, validate source and model versions) → Decision (compare/accept/reject or request clarification) → Action (record human choice, reason, evidence and revision) → Outcome (reviewable shortlist and local quality evidence). Human verification and final authority remain essential. This is deterministic governance software around the existing machine learning and optional LLM, not a new trained AI model.

Validation: test_governance.py, test_workspace.js, browser_smoke.py and .github/workflows/governance.yml. The earlier Version 1.8 browser test passed at https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48667975088 . No change to Render configuration or paid database is required.


## Version 2.0: Integrated student experience
iCAPP 2.0 introduces a responsive dashboard, grouped navigation, mobile drawer, light/dark theme, guided subject/state/credential/budget preferences, direct real-college saving and a unified My Workspace. Start with Guided Journey; explore matching programs, browse colleges or prefill a grounded advisor question. Program search does not use budget as an eligibility filter; college search uses historical tuition. Real college and program decisions require source acknowledgement. My Workspace displays accepted/saved colleges and program reviews, preparation tasks and evidence export. Existing synthetic classroom modules remain in the Research Lab and are visibly distinguished. Preferences themselves are not persisted; saved decisions and theme persist locally. No registration, account, database or paid model is required.

Five-stage workflow: Inputs (subject and preferences) → Process (validate and retrieve federal data) → Decision (compare options; learned clustering where appropriate, ordinary filtering elsewhere) → Action (inspect official evidence, save or reject) → Outcome (human-reviewed plan and preparation checklist). See MODEL_CARD.md for consolidated intended use, metrics, limitations and risk controls. Version 1.9 browser validation passed: https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48669582207 . The 2.0 release retains the same data/model artifacts and uses browser/local API testing; no global UX benchmark or accessibility certification is claimed.

### Demonstration
Open the deployed app, choose Start my journey, enter registered nursing, Texas and associate degree, explore matching programs, acknowledge historical evidence and add one to the review checklist. Return to Guided Journey and browse colleges, acknowledge source verification and save a college. Open My Workspace to view both selections, complete an illustrative preparation task, export evidence and inspect Quality and Governance. Show the Real ML Intelligence metrics separately to explain Data, Model, Metric, Human. Use the optional advisor in evidence mode; live LLM generation is disabled. Clear your local workspace after a shared-device demonstration.


## Version 2.1: Market benchmark improvement
The product comparison review identified a major usability gap: users could find similar institutions but lacked a dedicated side-by-side view. The Compare Colleges workspace accepts up to four distinct federal institution identifiers from national discovery, program search, similar-college results or saved colleges. It compares historical in/out-of-state tuition, location, ownership, level, nursing award evidence, matching subject/credential award records, budget status, and available model features. Guided journey filters carry into comparison. Reported zero tuition is flagged for review, missing values remain unknown, and official sources and the federal Net Price Calculator Center are linked. Comparison choices are temporary within the open page session; saved college/program reviews persist locally. There is no inferred quality rank or individualized net price.

Market references reviewed December 10, 2026: https://www.collegesref.com/compare ; https://collegelens.ai/compare-schools ; https://uniscorecard.com/ ; https://bigfuture.collegeboard.org/ ; https://www.collegevine.com/sage ; https://www.niche.com/about/college-search/ . Publicly documented competitor capabilities inform feature priorities; this is not a controlled usability study or proof of superiority. See BENCHMARK.md for the product evaluation plan. No changes to trained model/data artifacts or Render configuration.


## Version 2.2: Ask iCAPP
The Grounded Advisor now accepts ordinary natural-language queries through POST /api/advisor/chat. Deterministic interpretation recognizes a supported subject or CIP code, US state names and explicit uppercase abbreviations, associate/bachelor/master credentials, explicit tuition budget phrases and residency basis. The response displays interpreted preferences. Optional advanced filters override the interpreter. Users can explicitly reuse the last interpreted preferences for a follow-up; context remains in the browser session. Ambiguous multiple states/subjects/credentials request clarification unless the user supplies an explicit filter. This is not unrestricted natural language understanding. It does not verify delivery format or bridge program availability.

The advisor's academic search now sorts the full matching record set by known positive historical tuition when a budget is supplied, before pagination. Above-budget examples remain visible; missing/zero tuition is placed after known positive values. Zero tuition requires source verification. Up to five award records are returned; not a comprehensive ranking of program fit or current affordability. Evidence carries federal institution IDs, enabling direct selection for the four-college comparison. Users can also open matching program discovery using the resolved preferences. Optional generation is still disabled unless the existing protected model configuration is explicitly enabled.

Account architecture is a planned separate service: preserve guest discovery, use a dedicated managed identity project, verified email authentication, owner-scoped authorization, opt-in local-to-cloud migration, secure session handling, and account data export/deletion. No cloud login or synchronization is enabled in this release. Do not reuse unrelated databases, store passwords in browser storage, or expose privileged credentials. Validate cross-account isolation and session revocation before accepting real user data. Product priorities after this release: federal net price and outcomes data, career-to-program crosswalks, regulated nursing pathways and verified transfer/funding planning.


## Version 2.3 account pilot (release branch)
Guest discovery, matching, comparison and evidence retrieval remain available without an account. Optional account UI uses Supabase email OTP verification with an in-memory access token, explicit save/reload of a private workspace, separate guest state, and optimistic revision checks. The account client does not store access tokens, refresh tokens, email addresses, or passwords in localStorage. A reload requires a new sign-in. No raw advisor questions or generated responses are uploaded by the normal workspace flow. Local guest records are copied only on explicit request to a new empty account workspace. Save is manual; unsaved edits can be lost. Deleting a cloud workspace does not delete the auth account. The snapshot is user editable, not an immutable audit log.

Database: dedicated iCAPP Free organization, icapp-production, East US North Virginia. Table public.student_workspaces references auth.users by user_id with cascade deletion. RLS permits owner-only SELECT, INSERT, UPDATE, DELETE and excludes anonymous auth identities. No grants to anon. Database limits payload size and event count. Database migration versions 20261210235343 and 20261210235542 are applied on the dedicated project. SQL role simulation validated owner reads, cross-account denial for SELECT/UPDATE/DELETE/INSERT, and rolled back temporary identities and rows. The security advisor reported zero findings after revoking unnecessary EXECUTE rights on public.rls_auto_enable(). These are database checks, not an independent security certification.

Activation checklist (do not enable public registration until complete):
1. Confirm Authentication > Sign In / Providers has email enabled and anonymous sign-ins disabled. Verify email confirmation requirements.
2. In Authentication > Email Templates, configure both Magic Link/OTP and Confirm signup templates to display the one-time code using {{ .Token }}. Do not send credentials or tokens to GitHub.
3. Set the site URL to https://icapp-uucb.onrender.com and allow only intended redirect URLs. The pilot uses code verification, not links or redirect tokens.
4. Supabase built-in email is restricted to project organization members and rate limited. Test with an authorized organization member first; public registration requires a configured SMTP provider and verified deliverability, abuse protection and cost review.
5. Configure Render ICAPP_SUPABASE_URL=https://oxgcgfhxpdkqxmvhayeq.supabase.co and ICAPP_SUPABASE_PUBLISHABLE_KEY (modern sb_publishable_ key only). ICAPP_AUTH_PILOT defaults to off; set to 1 only when the activation checks are met and the functional release is approved. No service role or secret key is required. The config endpoint never returns a privileged key.
6. Verify real OTP delivery, expiration, login/logout, cloud save/restore, and cross-account REST isolation with authorized test accounts. Mock browser/API tests do not substitute for live provider tests. Add public privacy notice, abuse prevention, user account deletion process, and security review before external users are invited.

Sources: https://supabase.com/docs/guides/auth/auth-email-passwordless ; https://supabase.com/docs/guides/auth/auth-email-templates ; https://supabase.com/docs/guides/auth/auth-smtp ; https://supabase.com/docs/guides/database/postgres/row-level-security .


### December 10, 2026: Free-plan pilot adjustment
Supabase's June 3, 2026 policy restricts customization of auth email templates for new Free projects using default SMTP. The previous OTP template step is superseded for this project. See https://supabase.com/changelog/46599-changes-to-email-template-customisation-on-free-tier .
The default configured pilot mode is now ICAPP_AUTH_MODE=email_password_pilot. It supports sign-in of existing provisioned accounts with confirmed email and does not expose signup. Before activation, the owner must disable public signup and anonymous sign-ins in Supabase Auth, leave email confirmation enabled, set the correct site URL, and manually create a pilot account for an email they control, using a unique strong password. Only mark an email confirmed if ownership is already verified by the administrator; this is an administrative pilot, not proof of actual email delivery. Never provide passwords in chat or GitHub. Keep ICAPP_AUTH_PILOT=0 until provider settings and validation are ready. The OTP path remains available with ICAPP_AUTH_MODE=email_otp_pilot and suitable SMTP/template configuration. UI gating is not a substitute for disabling public signup at the provider.
The four Render variables have been prepared without triggering a deploy, using only the modern publishable key and a disabled feature flag. No new paid service or privileged key was provisioned. Live password sign-in, account-specific REST isolation and actual cloud recovery still require real pilot testing; simulated tests do not establish that the provider is configured correctly.


## Version 2.4: Financial and educational outcome intelligence
Adds a separate public NCES IPEDS outcome artifact joined to the 5,912-institution catalog by UNITID. The Financial Outcomes page searches by name, state or UNITID, reports coverage and cohort definitions, links federal evidence and adds schools to the existing four-school comparison. The comparison includes net price, Pell Grant and federal student loan participation, and graduation within 150% of normal time. No weighted rank, personalized financial aid determination or prediction is inferred from these historical outcomes.

Verified import: SFA2223 (2022-23) and DRVGR2023 (2023 reporting year); more recent archive endpoints returned HTTP 404. SFA uses NPIST2 for public resident net price and NPGRN2 for private grant-recipient net price, PGRNT_P and FLOAN_P for first-time full-time undergraduate aid participation. Graduation uses GRRTTOT for the adjusted full-time first-time cohort (2017 entry at four-year and 2020 entry at less-than-four-year institutions). Program-period net price can differ from annual costs. Missing, negative/sentinel and invalid percentage values are treated as unknown. Percentages are not eligibility or individual probability; cohort definitions limit comparisons across institution types. NCES may impute records. Net price does not represent an individual estimate. Official calculators: https://collegecost.ed.gov/net-price .

Measured coverage: 5,511 institutions have a record in at least one archive; 5,106 net price, 5,229 Pell and loan participation each, and 5,135 graduation rate values. Archive URLs, SHA-256 hashes, cohort labels and field coverage are stored in outcomes.json and exposed through GET /api/outcomes/status. GET /api/outcomes/search supports public lookup and pagination; GET /api/national/compare includes the same values. Dataset publication evidence: https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48683953518 .

The independent College Scorecard debt and earnings retrieval attempted three official institution archives, each returning HTTP 403. No debt or earnings artifact was generated. These measures remain unavailable in this release; no synthetic substitute or salary guarantee. Retrieval evidence: https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48684358682 . Official additional source: https://collegescorecard.ed.gov/ .

No changes to the trained model artifact, national catalog, Supabase schema, account client, or production account environment variables. Private authentication remains invitation-only. Account and guest regression tests are part of the release validation workflow. No new infrastructure or paid services.


## Version 2.5: Career Pathway Intelligence
Career Pathways connects occupations to historical postsecondary awards. The student searches by occupation title, SOC code or common career interest, reviews BLS national median annual wages (2025), projected employment change and average annual openings (2025–35), typical entry education, relevant experience and training, then explores linked CIP fields by state and credential. Related institutions can be added to comparison or opened in Financial Outcomes. No personal data, model retraining, or new account permissions are required.

Source: [BLS Table 1.2](https://www.bls.gov/emp/tables/occupational-projections-and-characteristics.htm). The official bulk BLS workbook returned HTTP 403; the seed uses 13 selected line-item occupations transcribed from the published table. The [NCES 2020 CIP to 2018 SOC crosswalk](https://nces.ed.gov/ipeds/cipcode/Files/CIP2020_SOC2018_Crosswalk.xlsx) downloaded and passed parsing/coverage checks. The joined snapshot contains 13 occupations, 145 occupation/field links and 96 distinct academic fields that occur in the existing IPEDS program index. The crosswalk is a conceptual education/occupation relationship, not proof of qualification, job placement or a licensed pathway. For example, BLS lists bachelor's education as typical for registered nurses; approved associate degree and diploma routes may also exist, and individual state licensure requirements must be verified. Occupation wages are not institution-specific graduate earnings or individual salary predictions. No estimates substitute for missing financial measures.

Data import evidence: https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48685621019 . See careers.json for source modes, crosswalk hash and occupation records. API endpoints: GET /api/careers/status, GET /api/careers/search, GET /api/careers/{soc}/programs. The full application/account regression suite includes career source and pathway tests. All private account and existing financial outcomes functionality remains intact.



## Version 2.6: Nursing Navigator

Six nursing exploration routes: nurse aide, practical/vocational nursing, associate RN, bachelor RN, licensed-nurse degree progression and graduate nursing. Separate institution location and intended practice jurisdiction filters. Historical IPEDS awards do not verify current approval, accreditation, prerequisites, bridge format, NCLEX pass rate or licensure eligibility. Texas BON, NCSBN, NCLEX, ACEN and CCNE source references are provided.

### Terminal and exit examination intelligence

Program-specific evidence distinguishes a passing examination required for graduation, a required assessment with an unverified passing threshold, a course-graded exit assessment, an exam with no separate passing score required for completion, explicit absence of a separate exam, and unverified policy. HESI-A2 and TEAS entrance tests are not exit exams; NCLEX is a separate professional licensure examination. Policies are keyed to UNITID, CIP and credential and display the narrower documented track/cohort scope, source, date reviewed, threshold, retakes and consequences where established. A missing or unverified policy is never interpreted as absence of an exit exam. The initial curated records cover five schools with documented exit assessments and HCC with entrance-only evidence (exit policy unknown). The explicit no-exam category currently has no verified entries. Confirm all policies with the institution before enrollment.

See [limitations and corrective action register](LIMITATIONS.md), [source-specific policy records](nursing_exam_policies.py), and official school links in the application. Existing data, machine learning model, private authentication and financial outcomes are unchanged. No new infrastructure costs.

## Version 2.7: Scholarship Intelligence

A curated, sponsor-sourced funding discovery pilot with six records covering individual awards, directories, grants and a research resource. Search by keyword, geography, education pathway, funding type and documented cycle status. Closed cycles remain closed, missing dates remain unverified, and the HCC Foundation 2026–27 published window is classified only within the stated dates (June 15 to December 15, 2026). A published window is not live portal availability. Published maximum award amounts are not promised funding and are not subtracted from net price. No personal eligibility assessment, data storage, application submission or new infrastructure. Sponsor and application links are provided for human verification. Source review: December 10, 2026. API: GET /api/scholarships/status and GET /api/scholarships/search. Six additional Python tests, browser checks and a public read-only production qualification are required for release. See the Actions workflow and pull request #5 for the exact release evidence; production version is confirmed from the service and not inferred from this README.

## Version 2.8: Transfer Intelligence

Selected 16 HCC pathway listings from the [official articulation table](https://www.hccs.edu/programs--courses/university-transfer--degree/partner-university--transfer-agreements/articulation-agreements/) reviewed December 10, 2026, with nine receiving institutions in Texas and Louisiana. Search by receiving school, destination state, sending credential or academic pathway. Listings do not establish the current signed agreement, admission or individual course applicability. Unknown credit totals remain null. Seven official resources and six advisor verification tasks support the workflow; Texas public institution guidance is not extrapolated to private or interstate transfers.

The credit review calculator uses only user-entered official evaluation totals: completed minus accepted equals credits not accepted, accepted minus applicable equals accepted credits not applied to the degree, and completed minus applicable equals all credits not applied. Missing totals remain unknown. This is ordinary arithmetic, not ML or transcript analysis. Numeric inputs are sent to the API; do not enter identifying information. The application does not explicitly persist these totals, and normal HTTP access logging may record requests. No automatic credit evaluation or student application.

API: GET /api/transfer/status, /api/transfer/search, /api/transfer/resources, /api/transfer/credit-review. Six additional Python regression tests and browser coverage added. Production release requires all staging checks and public 2.8 qualification; see Actions for verified status.

## Version 2.9: Application Companion

Route-specific checklists for first-year, transfer, selective health sciences and returning applicants. The student enters an application deadline and an independent aid deadline only if confirmed; blank dates remain unknown. Suggested milestones are deterministic offsets (30, 28, 21, 14, 7 and 2 days before the application deadline when applicable), not institutional requirements. Past targets and due dates are labeled; receipt verification has no inferred date. The student submits personally via the official portal. HCC application types and selective admission guidance, Common App guides, and Federal Student Aid's separate federal/state/school deadlines provide official reference links.

The checklist tracks self-reported progress in the current page session only. A changed route/date invalidates the plan, and account transitions or workspace reset clear it. Export a JSON copy explicitly if needed. The module does not request names, email addresses, documents, credentials or essays. Route and date inputs are transmitted in a POST body; no new cloud schema, account permissions or explicit plan persistence. Normal hosting telemetry may still exist. No automated submissions, reminders, document processing, eligibility decisions or new ML models. The original illustrative Application Planner remains unchanged.

API: GET /api/companion/status and /api/companion/resources; POST /api/companion/plan. Seven additional Python regression tests, browser plan/export/mobile checks, mock account isolation checks and public production qualification are required. See the exact Actions run for release evidence.

## Version 3.0: Integrated MVP

The Dashboard opens the Integrated Journey. Choose first-year, transfer, selective health sciences or returning applicant; enter optional academic interest, state, credential and tuition budget. Route-specific review steps carry applicable preferences into program and college discovery, career exploration, comparison, institutional outcomes, scholarship discovery and the Application Companion. Transfer pathways are included for the transfer route, and nursing guidance is included for selective health sciences when relevant. The student can use existing modules independently. Only published evidence is displayed; no route constitutes an eligibility determination.

The journey summarizes actual saved college and program review counts, illustrative preparation tasks and current session-only application checklist progress separately. A public module availability panel reports actual loaded evidence and functionality for nine core modules. Availability is not freshness, completeness, accuracy or security certification. Missing catalog evidence degrades dependent modules explicitly. User-entered preferences are session-only and reset on workspace/account changes; the existing saved workspace and invitation-only cloud controls are unchanged. Applicable filters may be passed to existing search endpoints, so use only non-identifying academic interests and budget values. Clearing the journey preferences does not delete saved workspace evidence or clear every destination module.

API: GET /api/integrated/journey?route=transfer and GET /api/integrated/status. The orchestration is deterministic software, not a new predictive AI model. The existing institutional ML, evidence retrieval and all prior release modules retain their original limits. Seven added Python tests, integrated browser workflow, mock account privacy acceptance and public production qualification extend the regression suite. Verify the exact release commit and all workflow results through Actions before relying on production. No automated submission, new account permissions, new personal-data persistence or new paid infrastructure.

```mermaid
flowchart TD
    A[Choose route and academic preferences] --> B[Discover colleges and programs]
    B --> C[Review career and relevant nursing or transfer evidence]
    C --> D[Compare costs and institutional outcomes]
    D --> E[Review scholarships and funding sources]
    E --> F[Review saved evidence]
    F --> G[Prepare application plan]
    G --> H[Student and advisor verify official requirements]
    H --> I[Student applies through official institution portal]
```

## Developer and skills demonstrated

[![LinkedIn: Idris Junaid](https://img.shields.io/badge/LinkedIn-Idris%20Junaid-0A66C2?logo=linkedin)](https://www.linkedin.com/in/idris-junaid-045b1b1bb/) [![Academic email: HCC](https://img.shields.io/badge/Academic%20email-HCC-096d65?logo=gmail)](mailto:W218521261@student.hccs.edu)

**Skills demonstrated**

![Skill: Python](https://img.shields.io/badge/Skill-Python-3776AB?logo=python) ![Skill: FastAPI](https://img.shields.io/badge/Skill-FastAPI-009688?logo=fastapi) ![Skill: JavaScript](https://img.shields.io/badge/Skill-JavaScript-F7DF1E?logo=javascript) ![Skill: Machine learning](https://img.shields.io/badge/Skill-Machine%20learning-2563eb?logo=scikitlearn) ![Skill: K Means](https://img.shields.io/badge/Skill-K%20Means-2563eb) ![Skill: Nearest Neighbors](https://img.shields.io/badge/Skill-Nearest%20Neighbors-2563eb) ![Skill: Federal data ETL](https://img.shields.io/badge/Skill-Federal%20data%20ETL-096d65) ![Skill: Evidence retrieval](https://img.shields.io/badge/Skill-Evidence%20retrieval-096d65) ![Skill: PostgreSQL](https://img.shields.io/badge/Skill-PostgreSQL-4169E1?logo=postgresql) ![Skill: Supabase Auth & RLS](https://img.shields.io/badge/Skill-Supabase%20Auth%20%26%20RLS-3FCF8E?logo=supabase) ![Skill: GitHub Actions](https://img.shields.io/badge/Skill-GitHub%20Actions-2088FF?logo=githubactions) ![Skill: Playwright](https://img.shields.io/badge/Skill-Playwright-2EAD33?logo=playwright) ![Skill: Render deployment](https://img.shields.io/badge/Skill-Render%20deployment-46E3B7?logo=render) ![Skill: Human in the Loop](https://img.shields.io/badge/Skill-Human%20in%20the%20Loop-143450) ![Skill: AI governance](https://img.shields.io/badge/Skill-AI%20governance-143450) ![Skill: Responsive UX](https://img.shields.io/badge/Skill-Responsive%20UX-143450) ![Skill: Occupational analytics](https://img.shields.io/badge/Skill-Occupational%20analytics-096d65) ![Skill: CIP SOC crosswalk](https://img.shields.io/badge/Skill-CIP%20SOC%20crosswalk-096d65) ![Skill: Regulatory evidence mapping](https://img.shields.io/badge/Skill-Regulatory%20evidence%20mapping-096d65) ![Skill: Policy classification](https://img.shields.io/badge/Skill-Policy%20classification-096d65) ![Skill: Risk and corrective action](https://img.shields.io/badge/Skill-Risk%20and%20corrective%20action-143450) ![Skill: Scholarship data intelligence](https://img.shields.io/badge/Skill-Scholarship%20data%20intelligence-096d65) ![Skill: Temporal policy validation](https://img.shields.io/badge/Skill-Temporal%20policy%20validation-096d65) ![Skill: Educational funding analytics](https://img.shields.io/badge/Skill-Educational%20funding%20analytics-096d65) ![Skill: Transfer credit intelligence](https://img.shields.io/badge/Skill-Transfer%20credit%20intelligence-096d65) ![Skill: Articulation agreement mapping](https://img.shields.io/badge/Skill-Articulation%20agreement%20mapping-096d65) ![Skill: Academic decision support](https://img.shields.io/badge/Skill-Academic%20decision%20support-096d65) ![Skill: Application workflow design](https://img.shields.io/badge/Skill-Application%20workflow%20design-096d65) ![Skill: Deadline planning](https://img.shields.io/badge/Skill-Deadline%20planning-096d65) ![Skill: Session privacy testing](https://img.shields.io/badge/Skill-Session%20privacy%20testing-096d65)

**Developer:** Idris Junaid | [LinkedIn](https://www.linkedin.com/in/idris-junaid-045b1b1bb/) | [Academic email](mailto:W218521261@student.hccs.edu)
