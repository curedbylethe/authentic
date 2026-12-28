# Authentic

Authentic gives writing agents nine portable [Agent Skills](https://agentskills.io/home) for drafting, editing, and reviewing. Start with the reader and the task, from a brief reply to a technical retrospective. The skills share editorial guidance and can apply optional, approved author preferences.

## Skills

| Skill | Use it for |
| --- | --- |
| `authentic` | General writing and help choosing a workflow |
| `authentic-blog` | Articles, essays, and technical retrospectives |
| `authentic-docs` | READMEs, documentation, and guides checked against the project |
| `authentic-proposal` | Proposals, RFCs, and decision documents |
| `authentic-social` | Social posts and sequences, including Reddit and Threads |
| `authentic-email` | Professional and personal correspondence |
| `authentic-review` | Editorial assessment without edits |
| `authentic-rewrite` | Revision within a declared scope |
| `authentic-voice` | Inspecting and managing approved author preferences |

## Setup

From a local checkout, run `bash install.sh` to link the complete set into the user skill directories. Keep the checkout in place so links and shared references keep working. See the [installation guide](docs/INSTALLATION.md) for prerequisites, dry run, uninstall, and runtime verification.

Open the agent in the project you want to document and use the matching prompt.

| Runtime | First prompt | Verification in this package |
| --- | --- | --- |
| Claude Code | `/authentic-docs Draft a README for this project.` | Native invocation untested here |
| Codex | `$authentic-docs Draft a README for this project.` | Native invocation untested here |
| OpenCode | `Use authentic-docs to draft a README for this project.` | Native invocation untested here |

For an engineering retrospective or guide, name each plan, decision log, or review you want the agent to read. Authentic treats those records as private and lists material requiring approval outside the draft.

## Privacy and memory

Correspondence is excluded from automatic retention. Voice rules apply after explicit approval and can be managed with `authentic-voice`. See [memory controls](skills/authentic/core/memory.md) and the [privacy guide](docs/PRIVACY.md). Review social and email drafts before sharing them.

## Origin

Authentic is derived from [AgriciDaniel/claude-blog](https://github.com/AgriciDaniel/claude-blog) at commit `c513e548d083446c50807536ca6bdf907c127ce1` under the MIT License. See the [license](LICENSE), [notices](NOTICE), and [contributors](docs/CONTRIBUTORS.md).

- [Migrate from the original commands](docs/migration.md)
- [Publishing an article](docs/PUBLISHING.md)
- [Report a security issue privately](SECURITY.md)
