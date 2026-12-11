# Architecture

iCAPP is intentionally a cohesive FastAPI application with a JavaScript browser interface, public evidence snapshots, descriptive institutional machine learning and optional owner-scoped cloud workspace. It does not need additional microservices to reproduce the documentation conventions of Applied AI Studio.

```mermaid
flowchart TD
    A[Student browser] --> B[Integrated journey and workspace]
    B --> C[FastAPI application]
    C --> D[Public institutional and program snapshots]
    C --> E[Descriptive ML and evidence retrieval]
    C --> F[Nursing funding transfer and application modules]
    B --> G[Optional Supabase account workspace]
    G --> H[Owner scoped access]
    C --> I[Optional protected advisor generation]
    B --> J[Student verifies evidence with institution]
```

| Boundary | Implementation |
| --- | --- |
| Browser | index.html, design.css, workspace.js, account.js |
| HTTP API | main.py and domain modules |
| Public evidence | scorecard_catalog.json, program_index.json, outcomes.json, careers.json |
| Teaching data | institutions.json, separate from real institutional ML |
| Descriptive model | real_model.json and train_real.py |
| Application domains | scholarship_intelligence.py, transfer_intelligence.py, application_companion.py, integrated_journey.py |
| Deployment | render.yaml |
| Validation | GitHub Actions, Python unittest, JavaScript and Playwright |

K Means and similarity retrieval are descriptive, not predictions of admission, graduation or personal salary. The integrated journey uses deterministic orchestration. The optional grounded advisor is distinct from the default evidence retrieval mode.

Guest data and optional cloud workspace records are separate. Cloud access remains invitation only; no credentials should be committed. Application Companion and Integrated Journey preferences are session scoped and are not new cloud profile records. The student's review and institutional decisions remain authoritative.

See [development history](development-history.md), [security](../SECURITY.md), and [limitations](../LIMITATIONS.md).
