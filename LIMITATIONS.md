# Limitations and corrective action register

Reviewed 2026-12-10. This is an academic research prototype and invitation-only pilot. Software validation is not independent security certification, accreditation, admission or licensure approval.

| ID | Limitation | Implemented control | Remaining acceptance gate |
| --- | --- | --- | --- |
| DATA-01 | College Scorecard bulk archive requests returned HTTP 403; institution-specific debt and earnings absent | No fabricated data; official source link and local archive importer | Obtain official institution ZIP, verify release and cohort definitions, check suppressed values, integrate only after independent data review |
| DATA-02 | Newer IPEDS financial and graduation archive requests failed | Explicit 2022-23 and 2023 reporting periods; missing values retained | Obtain updated official archives; validate definitions, Cost survey changes and coverage |
| DATA-03 | BLS bulk workbook HTTP 403; 13 selected occupations | Published BLS table and official NCES crosswalk, offline workbook ingestion option | Obtain BLS workbook, validate schema and occupation definitions, expand and retest |
| NUR-01 | Historical awards do not establish current program availability, board approval, accreditation or eligibility | Separate exact CIP and credential filters, explicit unverified labels, regulator and accreditor links | Verify exact current program, campus and cohort against regulators and accreditation directories |
| NUR-02 | Entry, bridge and graduate nursing routes differ by institution and practice jurisdiction | Independent institution and practice state filters, Texas-specific sources, national board directory | Expand verified state-specific coverage and check current route/clinical requirements |
| NUR-03 | Current program-level NCLEX pass rates not imported | Official Texas BON resource links; no inferred rates | Join current official program and cohort identifiers with valid denominators |
| NUR-04 | No nationwide structured school exit exam policy dataset; some policies are campus/track/cohort-specific | Curated official source records keyed by UNITID, CIP and award level with explicit scope, review date and status; unknown never becomes no exam | Verify additional official current handbooks and scope; confirm thresholds, retakes, remediation, graduation and NCLEX clearance with schools; record conflicts and re-review before publishing |
| ML-01 | K Means is descriptive, not a predictor of admission, graduation or salary | Model card, source fingerprints, separate real and synthetic datasets | External validity, usability and drift evaluation |
| AUTH-01 | Invitation-only sign-in pilot; public signup disabled | Owner-scoped workspace RLS, memory-only sessions, explicit cloud save; guest mode preserved | Independent security review and expanded live account acceptance; test recovery and all record types; policy and abuse controls before public launch |
| OPS-01 | Free-tier service availability and external data access limitations | No added paid services; reproducible data snapshots and CI | Review hosting uptime, cold starts, quotas, monitoring and budget before wider release |
| SCH-01 | Six curated records are not national award coverage; no live availability or personal eligibility assessment | Source links, review date, separate funding types and conservative closed/unverified/published-window cycle status; null unknown award amounts and deadlines | Expand official sponsor coverage, verify current award cycles, assess browser and account regressions, and obtain review before promoting |
| TR-01 | Selected sending institution listings, no signed agreement or course-level evaluation dataset | Explicit scope, official sources, unknown credit totals, no extrapolation | Verify current agreement and receiving major/campus/catalog, expand source coverage, validate independently before any credit evaluation feature |
| TR-02 | Accepted credit may not satisfy degree requirements | Separate accepted/applicable arithmetic, missing values remain null, no automated estimates | Review official transcript evaluation with receiving advisor; no student records in repository |
| APP-01 | Institutional deadlines and materials vary; user-entered dates are not verified by the app | Missing dates remain null; suggested offsets, past targets, distinct aid deadlines and official links | Confirm exact dates, time zones, separate program and funding deadlines with the institution |
| APP-02 | Checklist completion is self-reported; page session may be lost | Explicit export, reset on account transition, no new stored profile or submission authority | Review plan personally, export if needed, submit through official portal; independent usability and security review before expanded deployment |

| MVP-01 | Integrated routes are suggested review sequences, not admission or licensure decisions | Explicit human verification and scoped module navigation; preferences are not new stored profiles | Independently evaluate usability, accessibility, data completeness and decision quality before broader rollout |
| MVP-02 | Module availability is not source freshness or an independent security assessment | Aggregate actual loaded evidence and explicit unavailable dependencies; existing limitations remain | Monitor availability and update public evidence snapshots under release controls |

## Offline recovery procedure

Use only authentic publisher files downloaded through permitted access. Do not bypass access controls. Keep source files and publisher release metadata for audit. On a separate branch, install openpyxl and run:

```sh
python import_careers.py --bls-workbook /path/to/occupation.xlsx
python import_scorecard_outcomes.py --institution-archive /path/to/institution.zip --release YYYY-MM-DD
```

These commands prepare artifacts for review; they do not establish authenticity of operator-supplied files or automatically make institution-level debt and earnings available in the UI. Validate archive identity, field definitions, hashes, coverage and existing regression expectations before promotion. No user data are included.
