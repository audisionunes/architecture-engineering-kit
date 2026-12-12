# Repository security checklist

Maintainer actions (not automatically enabled by this file):

- Configure a main branch ruleset requiring pull requests and successful CI, blocking force pushes and deletion. For a solo maintainer, avoid mandatory independent approval until another reviewer exists.
- Enable private vulnerability reporting, dependency graph, Dependabot alerts, secret scanning and push protection where available.
- Set default workflow token permissions to read-only; disallow Actions approving PRs. Restrict allowed actions and pin external actions to reviewed full commit SHAs.
- Require human approval for untrusted agent actions and external data transfer. Never use pull_request_target to execute untrusted PR code.
- Configure a GitHub noreply address for future commits if desired. Verify settings and CI before declaring foundation complete.
- Add CodeQL or equivalent checks when supported source code is introduced.

## Security automation

| Check | Runs on | Coverage |
| --- | --- | --- |
| Secret scanning | PRs and pushes to `main` | Gitleaks scans reachable Git history with redaction and its built-in rules. |
| Dependency Review | PRs to `main` | GitHub's dependency graph reports new known vulnerabilities. Moderate and higher findings fail the check. |
| Workflow audit | PRs and pushes to `main` | zizmor audits workflow files offline. Checks that require GitHub API access are skipped. |
| OpenSSF Scorecard | Pushes to `main`, weekly, and manual dispatch on `main` | Advisory repository assessment. Results are in the run log. |

Each workflow grants only `contents: read`. PR workflows use GitHub-hosted runners and `pull_request`. Checkouts discard credentials. Dependency Review uses the built-in token and job summary. Scorecard uses the built-in token for GitHub API reads and needs no PAT, OIDC, or SARIF upload. All checks work on a public repository without a paid service.

### Actions policy and upgrades

Keep full-SHA enforcement enabled. With GitHub-authored actions allowed, no custom allowlist entries are required. If a separate policy blocks the official actions, allow only `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1` and `actions/dependency-review-action@bbc44d14a204704ccc493733616cd1e93a0321ec` in **Settings → Actions → General**. Both actions are MIT-licensed. Keep the dependency graph enabled and approve external PR runs as required by repository policy.

The workflows download versioned Linux x86-64 release artifacts and verify their SHA-256 before extraction. Reviewed releases are [Gitleaks 8.30.1 (MIT)](https://github.com/gitleaks/gitleaks/releases/tag/v8.30.1), [zizmor 1.33.1 (MIT)](https://github.com/zizmorcore/zizmor/releases/tag/v1.33.1), and [Scorecard 5.7.0 (Apache-2.0)](https://github.com/ossf/scorecard/releases/tag/v5.7.0). Review the upstream release, action entry point and permissions on upgrades. Update versions and verified hashes together.

### Local verification

From the repository root, install the reviewed CLIs for your platform and run:

```bash
python3 scripts/check_gitleaks.py "$(command -v gitleaks)"
gitleaks git --redact .
zizmor --offline --no-config .github/workflows
scorecard --repo=https://github.com/audisionunes/architecture-engineering-kit --show-details
```

The Gitleaks smoke test checks clean input and generates a fake GitHub token in a temporary directory. The CI scan also overrides repository-local Gitleaks configuration and ignores. Only commits reachable from the checkout and available scanner rules are covered. Dependency Review requires GitHub CI and covers dependencies GitHub can identify and match to advisories. Scorecard examines GitHub's published repository state. Restricted API data and rate limits can affect results.
