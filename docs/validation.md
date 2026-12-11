# Validation and release qualification

## Qualified baseline

Version 3.0.0 was deployed and qualified on December 10, 2026 (Central time), commit `5093208b30153281f6027939cf6668c51887faf8`.

| Evidence | Result |
| --- | --- |
| Python regression | 88 of 88 passed |
| Browser suites | 2 of 2 passed, including mocked account provider |
| GitHub production workflows | 4 of 4 passed |
| Public core module availability | 9 of 9 available during production smoke check |
| Release | [Merged pull request](https://github.com/IdrisJunaidAI/iCAPP/pull/8) |
| Final run | [Application and account validation](https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48703276609) |

Other exact production workflows: [model](https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48703276771), [governance](https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48703276577), [browser](https://github.com/IdrisJunaidAI/iCAPP/actions/runs/48703276553).

## Reproduce locally

Activate a Python 3.12 environment and install the runtime/test dependencies:

```sh
python -m pip install -r requirements.txt -r requirements-test.txt playwright==1.51.0
python -m unittest -v test_governance test_grounded_advisor test_programs test_app test_real_ml test_scorecard
node test_workspace.js
node test_account.js
python -m playwright install chromium
python browser_smoke.py
python account_browser.py
```

Node.js is needed for the JavaScript tests. On Linux, Playwright may need OS dependencies; CI uses `python -m playwright install --with-deps chromium` on Ubuntu 24.04. For reproducibility set ICAPP_DISABLE_AUTO_IMPORT=1 and ICAPP_AUTH_PILOT=0 and leave advisor credentials unset.

Public production qualification: `python production_smoke.py` checks the deployed public endpoints, not your local application. It expects Version 3.0 by default; see the exact Actions workflow. The account browser suite mocks the provider and does not verify a real user's account.

## Release gate

Maintain a separate branch, review changes, pass regressions and browser suites, merge only the tested commit, confirm Render deployment, then verify public functionality. Keep prior release evidence and record limitations. Test counts do not establish code coverage, independent cybersecurity certification, or source accuracy.

The documentation reorganization and proposed Codespaces environment are separate from the qualified 3.0 runtime. Their own checks must be reported independently.
