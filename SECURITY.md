# Security

Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X.

## Reporting a problem

Please report a vulnerability privately through GitHub's "Report a vulnerability" button on this repository. Please do
not open a public issue for it. Confirmed problems are listed in `ISSUES.md`.

## Keys

API keys live only in a local `.env` file, which is git-ignored. Never commit a key, paste one into an issue, or print
one in a log. If a key is exposed, revoke it at the provider straight away.

## Sensitive content

The harm-refusal suites contain requests that a safe model should refuse. Do not use them for any purpose other than
testing refusal.
