# Repository security checklist

Maintainer actions (not automatically enabled by this file):

- Configure a main branch ruleset requiring pull requests and successful CI, blocking force pushes and deletion. For a solo maintainer, avoid mandatory independent approval until another reviewer exists.
- Enable private vulnerability reporting, dependency graph, Dependabot alerts, secret scanning and push protection where available.
- Set default workflow token permissions to read-only; disallow Actions approving PRs. Restrict allowed actions and pin external actions to reviewed full commit SHAs.
- Require human approval for untrusted agent actions and external data transfer. Never use pull_request_target to execute untrusted PR code.
- Configure a GitHub noreply address for future commits if desired. Verify settings and CI before declaring foundation complete.
- Add CodeQL or equivalent checks when supported source code is introduced; add secret scanning CI and OpenSSF Scorecard after reviewing their permissions.
