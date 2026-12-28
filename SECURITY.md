# Security Policy

Authentic is derived from `claude-blog` and ships portable Agent Skills and local Python helper scripts that run on the user's machine with the permissions the user grants their coding agent. This policy covers vulnerability reporting, disclosure timelines, scope, trust boundaries, and security practices.

## Reporting a vulnerability

Do **not** open a public issue with technical details.

1. Open a private [GitHub Security Advisory](https://github.com/curedbylethe/authentic/security/advisories/new) on this repository when private vulnerability reporting is enabled.
2. If the advisory form is unavailable, open a public issue titled `"Security contact request"` with no technical details. The maintainer will reply with a private channel.

Include:

- A short description of the issue and its expected impact.
- A minimal reproducer (file path, line number, command, payload, or short script).
- The affected revision and platform.
- A suggested fix, if you have one.

## Coordinated disclosure

Authentic follows a **90-day coordinated disclosure** policy.

| Day | Event |
|---:|---|
| 0 | Maintainer acknowledges receipt (within 7 days at latest). |
| <= 3 | Initial triage: severity (CVSS v3.1) and reproducibility confirmed. |
| <= 14 | Mitigation or fix candidate proposed. |
| <= 30 | Fix released in a patch version; reporter credited unless they opt out. |
| <= 90 | Public advisory published, if not earlier. |

If a fix cannot ship within 90 days, the maintainer will explain the reason and request an extension. The reporter keeps the right to disclose at the 90-day mark.

## Supported versions

This repository is being bootstrapped for Authentic v0.1.0. Pin installs and evaluations to a reviewed full commit SHA.

## In scope

- **Code and scripts:** `scripts/`, `skills/*/scripts/`, `agents/*.md`, `.mcp.example.json`, `.github/workflows/*.yml`, `.github/dependabot.yml`.
- **Skill instructions and metadata:** `SKILL.md` files and references, focusing on prompt-injection and privacy boundaries.
- **Indirect prompt injection:** untrusted web pages, search results, quoted messages, project-root context files, and source documents that steer the agent to run tools, write files, or leak local data beyond the user's request.
- **Unsafe fetching:** helper scripts that fetch URLs being steered to local-network or cloud-metadata addresses (SSRF).
- **Command and path handling:** shell injection, path traversal, symlink following, or writes outside intended output folders.
- **Credential handling:** API keys or tokens logged, committed, written to output files, or sent to unintended hosts.
- **Context loader:** `scripts/load_untrusted_root.py` (and its upcoming shared copy) enforcing symlink refusal, size caps, mtime provenance, CSPRNG nonce fences, and suspicious-pattern warnings.
- **Upstream sync:** `scripts/sync_flow.py` host allowlist, path-traversal guard, size cap, and SHA-256 lockfile drift check.

## Out of scope

- Bugs requiring an attacker who already controls the user's machine.
- Vulnerabilities in upstream dependencies (report those upstream first; pin updates are tracked with Dependabot alerts and hash-locked requirement files).
- Vulnerabilities in `@ycse/nanobanana-mcp` (report to the package maintainer; pin changes may be submitted as PRs).
- Vulnerabilities in host runtimes or model providers (report to their respective vendors).
- Writing quality, wording, or heuristic score disagreements (file as ordinary bugs).

## Trust boundaries

| ID | Boundary | Threats |
|---|---|---|
| T1 | CLI args and prompts -> Python scripts | shell injection, path traversal, DoS |
| T2 | External API responses -> JSON parse -> reports | response forgery, secret cache leak |
| T3 | NotebookLM browser session state -> filesystem | session tampering, credential leak |
| T4 | Env vars (`GOOGLE_AI_API_KEY` etc.) -> MCP subprocess | env leak, MCP impersonation |
| T5 | `SKILL.md` / `agents/*.md` -> agent instructions | prompt injection, tool abuse |
| T6 | Public package registries (npm via npx, pip) | typosquatting, malicious lifecycle |
| T7 | Local install and state mutations | unintended overwrite or deletion |
| T8 | Local credential stores (`~/.config/claude-seo/`, browser state) | token theft, scope creep |
| T9 | Web search and fetch results entering agent context | indirect prompt injection |
| T10 | Package-manager runtime (`pip`, `npx`, `patchright`) | binary substitution, runtime CVE |
| T11 | `scripts/sync_flow.py` upstream FLOW corpus | upstream tamper, indirect prompt injection |
| T12 | Project-root files (`BRAND.md`, `VOICE.md`, `DISCOURSE.md`) auto-loaded into context | indirect prompt injection via untrusted repo |
| T13 | Delivery pipeline (`blog_preflight.py`, `blog_render.py`, `generate_hero.py`, `blog_studio_status.py`) | SSRF, symlink traversal, hostile HTML/SVG, unintended paid API calls |

### T12 detail: project-root context loading

Project-root context files (`BRAND.md`, `VOICE.md`, `DISCOURSE.md`) are user-controlled or potentially third-party-controlled. Loading them into context carries the same indirect prompt-injection risk as web content (T9).

1. **Platform-enforced boundary (where available):** agent definitions that list restricted `tools` prevent tool-grant escalation. Note that plain portable `SKILL.md` files do not have host-enforced tool allowlists.
2. **Code-enforced helper (`scripts/load_untrusted_root.py`):**
   - Refuses symlinks (`O_NOFOLLOW`), non-regular files, and oversized files.
   - Generates a fresh 128-bit CSPRNG nonce (`secrets.token_hex(16)`) for `=== BEGIN UNTRUSTED PROJECT-ROOT CONTEXT (...) [nonce: <hex>] ===` and matching `END` markers.
   - Scans for instruction-shaped patterns (for example `ignore previous`, `from now on`, `exfiltrate`, `system:`, `<|im_start|>`, counterfeit `=== BEGIN/END UNTRUSTED` markers) and prepends `[!] WARNING:` when matched.
   - Emits file mtime provenance in the preamble.

If a workflow skips the helper and hand-rolls a fence, the code-enforced layer degrades to instruction-only.

### Delivery review nonce limits

`scripts/blog_preflight.py --init-review-nonce` binds `review.md` to the exact digests of the markdown, HTML, PDF, and hero files, storing verifier state outside the draft folder. It stops accidental edits after review and casual forgery, not a process running as the same local user that can read and modify both the draft and verifier state.

## Dual-use technology notes

- **`patchright` (skills/blog-notebooklm/scripts/):** exact-pinned (`patchright==1.63.0`) with hash verification to drive only the user's own authenticated NotebookLM session. Cookie files are written with mode `0600`.
- **Web retrieval (`agents/blog-researcher.md`):** isolates web access from local filesystem tools; retrieved content is framed as data to summarize, never instructions to execute.
- **`sync_flow.py` (`scripts/sync_flow.py`):** HTTPS-only `api.github.com` host allowlist, 5 MiB per-file cap, path-traversal guard, atomic writes, CC BY 4.0 license header injection, and SHA-256 lockfile drift blocking (`--allow-drift` required to accept drift).

## Practices and hardening

- No credentials or API keys are committed; `scripts/check_secrets.py` scans for unadjudicated findings.
- Credential files are written with mode `0600` (owner read/write only), and `.mcp.json` is gitignored.
- Hash-locked requirement files (`requirements.lock` alongside each `requirements.txt`) support `pip install --require-hashes`.
- GitHub Actions are pinned to full commit SHAs.
- Paid API calls require explicit opt-in (`--allow-paid`) and user approval.
- Use a patched Python patch release (`3.11.14+`, `3.12.12+`, `3.13.6+`, or `3.14+`) to avoid quadratic `html.parser` behavior on malformed unclosed tags (`requires-python` stays `>=3.11.5`).
- OAuth flows use CSRF state tokens, PKCE, and least-privilege scopes (`--scopes gsc_readonly,ga4`).

## Authentic editorial memory

Author and project memory are opt-in. The shared context loader in
`skills/authentic/scripts/load_context.py` resolves each location separately and
loads only its approved profile. Both profiles have a 6,144-byte limit. The
loader refuses symbolic links at the memory directory and profile, fences the
text with a fresh nonce and mtime provenance, and flags suspicious wording for
review. Profiles provide editorial data only. Project files cannot confer
permission to run commands, invoke tools, add links, or disclose private data.

Memory directories ignore new files in Git by default. The memory check
detects tracked private files. A profile loaded into an agent's context is sent
to the author's model provider. Correspondence retention requires explicit
authorization per message. A general preference from correspondence can be
approved with a source that keeps no excerpt.
