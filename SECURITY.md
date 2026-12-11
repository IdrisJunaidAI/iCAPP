# Security policy

## Supported releases

Only the current production release receives active maintenance. Staging branches are not approved for public use. iCAPP is an academic prototype with an invitation-only authentication pilot, not an independently certified secure student advising service.

## Report a vulnerability privately

Use GitHub private vulnerability reporting if enabled, or contact the repository maintainer using the contact in the README. Provide the affected version, reproduction steps using synthetic data, expected and observed behavior, and potential impact. Do not post secrets, actual student records, account identifiers or exploit details in public issues. Do not test against another person's account or disrupt production.

## Controls and response

Maintain least privilege, owner-scoped workspace access, explicit cloud saves, input validation, and guest/account separation. Review reports, reproduce safely, fix in a separate branch, run regression and browser acceptance, then verify deployment. Rotate exposed credentials and review relevant logs when necessary. No response SLA, penetration-test certification, or compliance certification is claimed.
