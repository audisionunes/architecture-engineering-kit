# Enterprise adoption security gate

[Português (Brasil)](../pt-BR/enterprise-adoption-security.md)

**Status: blocked.** This document describes requirements and evidence for an independent review. AEK currently ships skill instructions and local evaluation scripts, not an agent runtime that enforces the controls below. Do not run a corporate pilot until the organization verifies the controls for its actual agent, platform and provider and explicitly approves the pilot. Local-first does not establish offline operation or prevent model providers and integrations from receiving code.

## Responsibility and integration boundary

For planning, assume an organization-approved security platform is available. This assumption is not evidence of a particular deployment. Integrate with approved controls for isolation, network security, authentication, authorization and data protection. AEK does not need to replace those platforms. Record the platform versions, integration prerequisites, configured restrictions, independent verification and unresolved gaps for the actual pilot.

AEK remains responsible for the integrity and review of its skills, scripts, dependencies and distribution, safe defaults and relevant synthetic evaluations. The organization remains responsible for approval and the controls it operates. Keep issue #53 open until applicable evidence and review criteria are met.

## Scope and threat model

Treat the target repository, pull requests, files, skill text, model output, tool output and third-party artifacts as untrusted. The following threats require review for each deployment.

| Threat | Example exposure | Required control or evidence |
| --- | --- | --- |
| Malicious prompts and skills | Repository content induces an agent to bypass policy. | Isolate untrusted content, constrain tool access independently of prompts, review skills and test injection. |
| Unauthorized execution or writes | An agent changes files, launches a process or pushes a branch. | Default read-only mounts, deny process execution unless explicitly scoped, grant time-limited write access only to an approved path, deny autonomous push, merge and deploy. |
| Data exfiltration or credential theft | A tool reads an inherited token or sends source to an endpoint. | Remove inherited secrets and broad credentials, restrict filesystem reads and deny egress by default. Allow only approved endpoints and test DNS, proxy and direct connections. |
| Path traversal and symlink escape | An approved path resolves outside its permitted root. | Enforce filesystem access at the OS boundary and test resolved paths, symlinks and race conditions in the deployed environment. |
| Dependency, CI or update compromise | A changed dependency or build action executes attacker-controlled code. | Review immutable pins, verify published digests or signatures, scan vulnerabilities, verify provenance and prevent silent updates. |
| Privilege escalation | A process escapes isolation or accesses host services. | Use an independently verified sandbox with least privilege, restricted process creation, no privileged sockets and tested isolation. |

A policy prompt is not a security boundary. If the platform cannot enforce and demonstrate the applicable restrictions, block execution. Capture synthetic adversarial test evidence for prompt injection, prohibited write, secret access, path traversal, symlink escape and egress. Include positive controls to show the tests can detect failed enforcement. Record the platform, version, commands, expected and observed outcomes, and residual risks without sensitive data. No such end-to-end runtime evidence is provided by this repository today.

## Data-flow review

For **each actual agent and model provider**, document version, account, model endpoint, transmitted prompts and code, logs, telemetry, caches, retention, storage location, access and deletion. Inventory MCP servers and plugins, their processes, credentials, destinations and permissions. Document proxies, DNS, CI, update channels and crash reporting. Confirm destinations and retention with provider documentation and organizational configuration. Treat unknown destinations or retention as unresolved blockers. Do not submit proprietary code or data to an unapproved service. Use synthetic or locally redacted evidence.

The repository does not specify a single supported runtime or provider, and this document cannot attest to any provider's data flow. An approved endpoint can still receive sensitive context, so network approval and data classification both matter.

## Supply chain and release evidence

Review each script, hook, skill, installer, dependency and CI workflow at the candidate revision. Record source, version, immutable identity, license, provenance and review outcome. Verify artifacts against trusted digests or signatures and review release materials. Generate and assess an SBOM for any distributed executable artifact and scan it for known vulnerabilities. Document reproducible installation, verification, upgrade, revocation and rollback. Avoid curl-to-shell and silent updates. Distribution remains planned under [#28](https://github.com/audisionunes/architecture-engineering-kit/issues/28).

At the reviewed baseline, [security automation](repository-security.md) specifies pinned GitHub Actions and SHA-256-checked scanner downloads. Dependency Review, Gitleaks and offline zizmor cover specific CI risks. Their presence does not establish agent isolation or cover every dependency and release artifact. Verify the current run and configuration separately. Repository security settings are tracked in [#3](https://github.com/audisionunes/architecture-engineering-kit/issues/3).

## Pilot decision and incident response

Before approval, independently review the candidate commit, agent and provider inventory, actual enforced controls, data flows, synthetic adversarial results, supply-chain evidence, retained risks, and rollback plan. Identify an accountable owner and record the organization's security approval. Missing or failed evidence blocks the pilot.

For suspected compromise, stop the agent and relevant jobs, revoke affected tokens and integrations, contain egress, preserve appropriately redacted evidence, rotate exposed credentials and roll back to a verified version. Follow the [private vulnerability reporting policy](../../SECURITY.md). Reassess the gate when a runtime, provider, permission, endpoint, dependency or release changes.
