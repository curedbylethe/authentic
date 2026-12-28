# Install Authentic

Clone this repository into a directory you can keep. The installer uses only the shell and standard Unix utilities and links all nine skills back to that checkout.

```sh
git clone https://github.com/curedbylethe/authentic.git
cd authentic
./install.sh --dry-run
./install.sh
```

Run the commands on macOS, Linux, or from a Unix shell such as WSL. The installer checks both destinations before creating links, reports existing files or links it does not own, and can be run repeatedly. Keep the checkout in place so the skills and their shared files remain available.

| Runtime | User skill directories | Start an article |
| --- | --- | --- |
| Claude Code | `~/.claude/skills` | `/authentic-blog` |
| Codex | `~/.agents/skills` | `$authentic-blog` or select it from `/skills` |
| OpenCode | `~/.claude/skills`, `~/.agents/skills` | Mention `authentic-blog` by name |

### Using linked skills in Claude Code

A listed skill can still fail to read its guides when the checkout sits outside the allowed workspace. For a trusted checkout, save its skills path while you are in the checkout, then start Claude Code from your writing project in the same shell.

```sh
guides="$(pwd -P)/skills"
cd /path/to/writing-project
claude --add-dir "$guides"
```

This [extends the workspace for this session](https://code.claude.com/docs/en/permissions), including normal editing permissions. The installer changes no permissions. For unattended runs, put `--` before the prompt. Otherwise `--add-dir` can consume the prompt as another directory.

```sh
claude -p --add-dir "$guides" -- "Use authentic to read its editorial and workflow guides. Confirm whether both guides loaded."
```

For repeated use in one trusted project, merge the following entry into that project's `.claude/settings.local.json`. Replace the placeholder with the absolute path printed by `printf '%s\n' "$guides"`. Keep existing permission entries. This grants the same workspace access in future sessions that load local settings.

```json
{
  "permissions": {
    "additionalDirectories": ["<absolute path to the checkout's skills directory>"]
  }
}
```

If you restrict [settings sources](https://code.claude.com/docs/en/settings), include `local` for this option. For example, `--setting-sources project,local` loads the file while `--setting-sources project` excludes it. Use the session flag above if you need project-only settings.

If you cannot extend the workspace, copy all nine skills into the project's empty `.claude/skills` directory instead.

### Discovery and removal

Restart an existing agent session after installing if the skills are missing from its list. Run `./install.sh --uninstall` from the same checkout to remove its links. Add `--dry-run` to preview removals.

Claude Code 2.1.358 and Codex 0.180.0 each listed all nine skills once in disposable profiles. Discovery remains unverified in OpenCode 2.6.4, whose standalone catalog returned an empty list in the same test. [OpenCode skill discovery and precedence](https://opencode.ai/docs/skills/#precedence).

## Copy the skills with GitHub CLI

GitHub CLI 2.108.0 can copy the complete skill set from a local checkout. Install all nine into the same destination so their shared paths resolve. Use an empty skills directory or a destination where none of the Authentic skills are already installed.

```sh
gh skill install . --from-local --all --dir "$HOME/.claude/skills"
gh skill install . --from-local --all --dir "$HOME/.agents/skills"
```

## Optional blog dependencies

Drafting and researched Markdown need no publishing environment. The optional publishing helpers require Python 3.11.5 or later. To install them in a dedicated environment:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install '.[core,presentation]'
.venv/bin/python -m patchright install chromium
```

Use the environment's Python when running publish scripts. Install `.[advanced]` for optional grammar and semantic analysis. Consult the corresponding capability guide before setting up Claude Code-only integrations or configuring credentials.

For development, `uv sync --frozen --extra dev` installs the project dependencies from the existing lock. [Publishing](PUBLISHING.md) covers the delivery steps.
