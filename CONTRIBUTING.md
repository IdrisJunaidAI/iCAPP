# Contributing to iCAPP

## Development process

1. Describe the change and the business decision it supports in an issue or pull request.
2. Work from the current main branch on a separate release or feature branch.
3. Install runtime and test dependencies using the README. Use mock profiles and approved public evidence only.
4. Add tests for normal, missing, invalid and conflicting inputs. For evidence records, include the official publisher URL, reporting period, review date and limitations.
5. Run the application and account workflow, including Python regression, JavaScript tests, and both browser suites. Review the mobile layout and privacy boundaries.
6. Submit a pull request with the exact validation run, limitations, risk assessment and rollback approach. Do not merge a failing or unverified release.
7. Confirm the Render deployment and production smoke checks before starting the next numbered release.

## Evidence and human authority

Do not infer eligibility, admission, scholarship awards, transfer credits, nursing approval or licensure from historical data. Unknown values remain unknown. No student records, secrets, API tokens or private institution data may be committed. Do not bypass publisher access restrictions.

See [README](README.md), [limitations register](LIMITATIONS.md), [security policy](SECURITY.md) and [code of conduct](CODE_OF_CONDUCT.md). Contributions are subject to the repository's current rights notice; contact the maintainer before contributing material with third-party licensing restrictions.
