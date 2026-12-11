# iCAPP

**Intelligent College Application and Student Decision Support System**

Intelligence for Your Academic Future

ITAI 2372 | Artificial Intelligence Applications | Houston Community College | Fall 2026

**Version 3.0.0 | Integrated research MVP**

[![Qualified v3.0: 88 tests passed](https://img.shields.io/badge/Qualified%20v3.0-88%20tests%20passed-brightgreen)](https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48703276609) [![Application and account validation](https://github.com/IdrisJunaidAI/iCAPP/actions/workflows/accounts.yml/badge.svg?branch=main)](https://github.com/IdrisJunaidAI/iCAPP/actions/workflows/accounts.yml)

**Students: [start here](docs/student-quickstart.md).** Explore the [live application](https://icapp-uucb.onrender.com) in your browser without installing software. For development, see the proposed Codespaces configuration and local setup guide.

[Live application](https://icapp-uucb.onrender.com) · [API documentation](https://icapp-uucb.onrender.com/docs) · [Module availability](https://icapp-uucb.onrender.com/api/integrated/status)

iCAPP connects college discovery, academic programs, institutional comparisons, financial and career evidence, nursing, funding, transfer pathways and application planning in one student journey. It combines public institutional evidence, descriptive machine learning and transparent deterministic rules with human review.

## Highlights

- Integrated student journey for first-year, transfer, selective health sciences and returning applicants.
- Nationwide institutional and historical academic award discovery.
- Descriptive institutional K Means and nearest-neighbor retrieval with source traceability.
- Financial outcomes, career pathways and nursing policy exploration.
- Curated scholarship and transfer evidence; unknown requirements remain unknown.
- Application Companion with separate deadline inputs, checklist progress and JSON export.
- Guest workspace and invitation-only account pilot with explicit cloud saves.
- Model evidence, governance limitations, human authority and automated release qualification.

## Architecture

```mermaid
flowchart TD
    A[Student browser] --> B[Integrated journey and workspace]
    B --> C[FastAPI application]
    C --> D[Public evidence snapshots]
    C --> E[Descriptive ML and evidence retrieval]
    C --> F[Academic decision support modules]
    B --> G[Optional owner scoped cloud workspace]
    B --> H[Student verifies requirements and applies personally]
```

The application is intentionally cohesive. The frontend uses JavaScript and CSS; FastAPI serves the application and domain APIs. The optional cloud workspace uses Supabase. Deterministic features work without model credentials. See [architecture](docs/architecture.md) and [complete development history](docs/development-history.md).

## Prerequisites

For the hosted guest experience: a web browser.

For local development: Git and Python 3.12. Node.js is required for JavaScript regression tests; Playwright and Chromium are required for browser tests. Optional training dependencies are separate from runtime dependencies.

## Quick start

```sh
git clone https://github.com/IdrisJunaidAI/iCAPP.git
cd iCAPP
python -m venv .venv
```

Activate the environment, then run:

```sh
python -m pip install -r requirements.txt
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000. For a browser based development environment, see [student quickstart](docs/student-quickstart.md). The new Codespaces configuration has not yet been smoke-tested in a provisioned codespace.

| Resource | Address |
| --- | --- |
| Local application | http://127.0.0.1:8000 |
| API documentation | http://127.0.0.1:8000/docs |
| Health | http://127.0.0.1:8000/health |
| Integrated module status | http://127.0.0.1:8000/api/integrated/status |

## Configuration

Guest mode does not require credentials. [.env.example](.env.example) documents safe development settings. Export settings in your shell; the example is not automatically loaded.

| Variable | Safe development value | Purpose |
| --- | --- | --- |
| ICAPP_AUTH_PILOT | 0 | Keep the account pilot disabled |
| ICAPP_DISABLE_AUTO_IMPORT | 1 | Use checked-in evidence snapshots |

Do not commit keys, passwords, tokens or private student information. Protected advisor and cloud configuration are intentionally omitted from the example.

## Useful commands

```sh
# Install test dependencies
python -m pip install -r requirements-test.txt playwright==1.51.0

# Run backend regressions
python -m unittest -v test_governance test_grounded_advisor test_programs test_app test_real_ml test_scorecard

# Run JavaScript regression tests (requires Node.js)
node test_workspace.js
node test_account.js

# Browser acceptance
python -m playwright install chromium
python browser_smoke.py
python account_browser.py
```

See [validation](docs/validation.md) for prerequisites, safe test environment and production qualification.

## Data and AI boundaries

Federal institutional and historical award evidence is derived from public datasets; the synthetic teaching lab is separate. Reported historical awards do not prove current offerings, accreditation, board approval or eligibility. K Means and similarity retrieval are descriptive. The integrated journey and application planning use ordinary deterministic logic. Optional protected advisor generation does not replace evidence or institutional decisions.

Official sources and release-specific model metrics are preserved in the [development history](docs/development-history.md). See [limitations and corrective actions](LIMITATIONS.md).

## Validation

The exact qualified 3.0 production commit passed 88 Python regression tests, two browser suites, four GitHub workflows and the public production qualification of all nine core modules. This is software validation, not independent security certification or comprehensive source verification.

[Qualified release PR](https://github.com/IdrisJunaidAI/iCAPP/pull/8) · [Production test evidence](https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48703276609) · [Validation guide](docs/validation.md)

## Security boundary

- Guest discovery without credentials; invitation-only account pilot.
- Owner-scoped cloud workspace access and explicit saves.
- Separate guest and account state; no new persistent profile for integrated journey or companion.
- No automatic admission, transfer credit, funding or application decision.
- Never enter private student records, application credentials or documents.

See [Security](SECURITY.md), [Code of conduct](CODE_OF_CONDUCT.md), [Contributing](CONTRIBUTING.md) and [License notice](LICENSE). No open source license has been selected.

## Project layout

```text
.devcontainer/                 Proposed browser development environment
.github/workflows/             Automated checks and release gates
docs/                          Quickstart, architecture, validation, history
main.py                        FastAPI application and primary API routes
index.html                     Student interface and journey
design.css                     Responsive visual design
workspace.js / account.js      Browser workspace and account controls
integrated_journey.py          Integrated route orchestration
application_companion.py       Application planning
transfer_intelligence.py       Transfer evidence
scholarship_intelligence.py    Scholarship evidence
*_model.json / *_index.json    Exported model and academic evidence
scorecard_catalog.json         Public institutional snapshot
outcomes.json / careers.json   Public outcomes and occupation evidence
institutions.json              Separate synthetic teaching dataset
test_*.py / test_*.js          Regression tests
browser_smoke.py               Application browser acceptance
account_browser.py             Mock account browser acceptance
production_smoke.py            Public production qualification
render.yaml                    Deployment configuration
requirements*.txt              Runtime, test and training dependencies
```

The deployed application files remain in their existing locations to preserve the validated runtime and Render configuration.

## Current scope

Version 3.0 is an integrated academic research MVP. Public guest access is available; account registration is not open. Curated scholarship, transfer and nursing policy coverage remains limited. The student confirms official requirements and applies personally. Wider rollout requires independent usability, accessibility, privacy and security evaluation.

## Developer and skills demonstrated

[![LinkedIn: Idris Junaid](https://img.shields.io/badge/LinkedIn-Idris%20Junaid-0A66C2?logo=linkedin)](https://www.linkedin.com/in/idris-junaid-045b1b1bb/) [![Academic email: HCC](https://img.shields.io/badge/Academic%20email-HCC-096d65?logo=gmail)](mailto:W218521261@student.hccs.edu)

**Skills demonstrated**

![Skill: Python](https://img.shields.io/badge/Skill-Python-3776AB?logo=python) ![Skill: FastAPI](https://img.shields.io/badge/Skill-FastAPI-009688?logo=fastapi) ![Skill: JavaScript](https://img.shields.io/badge/Skill-JavaScript-F7DF1E?logo=javascript) ![Skill: Machine learning](https://img.shields.io/badge/Skill-Machine%20learning-2563eb?logo=scikitlearn) ![Skill: K Means](https://img.shields.io/badge/Skill-K%20Means-2563eb) ![Skill: Nearest Neighbors](https://img.shields.io/badge/Skill-Nearest%20Neighbors-2563eb) ![Skill: Federal data ETL](https://img.shields.io/badge/Skill-Federal%20data%20ETL-096d65) ![Skill: Evidence retrieval](https://img.shields.io/badge/Skill-Evidence%20retrieval-096d65) ![Skill: PostgreSQL](https://img.shields.io/badge/Skill-PostgreSQL-4169E1?logo=postgresql) ![Skill: Supabase Auth & RLS](https://img.shields.io/badge/Skill-Supabase%20Auth%20%26%20RLS-3FCF8E?logo=supabase) ![Skill: GitHub Actions](https://img.shields.io/badge/Skill-GitHub%20Actions-2088FF?logo=githubactions) ![Skill: Playwright](https://img.shields.io/badge/Skill-Playwright-2EAD33?logo=playwright) ![Skill: Render deployment](https://img.shields.io/badge/Skill-Render%20deployment-46E3B7?logo=render) ![Skill: Human in the Loop](https://img.shields.io/badge/Skill-Human%20in%20the%20Loop-143450) ![Skill: AI governance](https://img.shields.io/badge/Skill-AI%20governance-143450) ![Skill: Responsive UX](https://img.shields.io/badge/Skill-Responsive%20UX-143450) ![Skill: Occupational analytics](https://img.shields.io/badge/Skill-Occupational%20analytics-096d65) ![Skill: CIP SOC crosswalk](https://img.shields.io/badge/Skill-CIP%20SOC%20crosswalk-096d65) ![Skill: Regulatory evidence mapping](https://img.shields.io/badge/Skill-Regulatory%20evidence%20mapping-096d65) ![Skill: Policy classification](https://img.shields.io/badge/Skill-Policy%20classification-096d65) ![Skill: Risk and corrective action](https://img.shields.io/badge/Skill-Risk%20and%20corrective%20action-143450) ![Skill: Scholarship data intelligence](https://img.shields.io/badge/Skill-Scholarship%20data%20intelligence-096d65) ![Skill: Temporal policy validation](https://img.shields.io/badge/Skill-Temporal%20policy%20validation-096d65) ![Skill: Educational funding analytics](https://img.shields.io/badge/Skill-Educational%20funding%20analytics-096d65) ![Skill: Transfer credit intelligence](https://img.shields.io/badge/Skill-Transfer%20credit%20intelligence-096d65) ![Skill: Articulation agreement mapping](https://img.shields.io/badge/Skill-Articulation%20agreement%20mapping-096d65) ![Skill: Academic decision support](https://img.shields.io/badge/Skill-Academic%20decision%20support-096d65) ![Skill: Application workflow design](https://img.shields.io/badge/Skill-Application%20workflow%20design-096d65) ![Skill: Deadline planning](https://img.shields.io/badge/Skill-Deadline%20planning-096d65) ![Skill: Session privacy testing](https://img.shields.io/badge/Skill-Session%20privacy%20testing-096d65)

**Developer:** Idris Junaid | [LinkedIn](https://www.linkedin.com/in/idris-junaid-045b1b1bb/) | [Academic email](mailto:W218521261@student.hccs.edu)
