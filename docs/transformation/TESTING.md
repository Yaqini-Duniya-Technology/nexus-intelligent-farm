# Executed verification — 30 December 2026

Environment: Linux, Python 3.12.16, Node 24.24.0. This differs from the project's existing Windows/Python 3.13/3.14 CI targets.

| Check | Actual result |
| --- | --- |
| Original master workspace unittest baseline | 425 passed |
| Master + protected crop-seasons branch baseline | 510 passed |
| Final workspace suite, including new gateway tests | 515 passed, 40.168 seconds |
| New Python modules compilation | Passed |
| New product JavaScript syntax | Passed |
| All 260 feature previews via real HTTP | Passed within gateway tests |
| Protected HTTP writes, viewer denial, cross-farm denial, CSRF/Origin denial, session revocation | Passed within gateway tests |
| Unknown/legacy routes and non-allowlisted assets | Denied in gateway tests |
| Missing / malformed feature filters and escaped search text | Passed within gateway tests |
| Actual local launch against synthetic database | Successful on loopback port 8090 |
| Playwright browser acceptance attempt | Blocked: Chromium wrapper points to absent executable |
| Cloud-browser inspection attempt | Blocked: loopback connection refused; no visual acceptance |
| pytest / simulation regression | Not run: pytest and simulation dependencies unavailable |
| Windows/mobile/assistive technology | Not executed |
| Internet-facing demo isolation / load / cloud recovery | Not executed; public release blocked |
| Paid infrastructure | None created |

The final suite count is the original 510 plus five new gateway test cases. Earlier targeted output accidentally included an imported test class; the import was corrected before this final run. Counts above use the final discovery run only.

The gateway does not enable unscoped legacy modules. Existing tests cover backup/recovery and access-control primitives on fixtures; this does not certify target-cloud disaster recovery or full legal compliance. The incomplete adviser v1.1.0 package is excluded from availability claims.

Additional executed checks: the preserved combined legacy route smoke test passed; `git diff --check` passed; new browser test script JavaScript syntax passed. A narrow source scan found no matches for AWS access-key IDs, PEM private-key headers, GitHub token patterns or credential-bearing PostgreSQL URLs. This is a limited pattern check, not a comprehensive secret or dependency vulnerability audit.
