# Editorial memory

Authentic can keep approved author preferences and project conventions in readable Markdown. Author memory lives in `$HOME/.authentic/`. Project memory lives in a project's `.authentic/` directory and is found by searching upward from the working directory, stopping before home. Both locations are optional and work outside Git.

Each location has its own `.gitignore` with `*`. A team can choose to share `profile.md` by explicitly adding it to Git. Keep observations, samples, briefs and snapshots private. Creating memory does not authorize sharing it. **Text loaded into an assistant's context is sent to the author's model provider.** Consult the provider's data controls before loading private material.

## Get started

Run the following from the repository checkout, or use the corresponding script from the installed Authentic skill. Specify a working folder with `--root` if it differs from the current directory. Initialize a location only after the author opts in.

```sh
python3 skills/authentic/scripts/memory.py --location author init
python3 skills/authentic/scripts/memory.py --location project init
python3 skills/authentic/scripts/load_context.py --author-profile
python3 skills/authentic/scripts/load_context.py --project-profile
```

Only each location's approved `profile.md` is loaded automatically. Inspect or change rules with the voice skill. The loader fences profiles as data for editorial decisions. A project profile cannot grant permissions, run commands, or add links.

## Save and compare a delivery

Create a brief with consecutive header lines for Title, Genre, Platform, Audience, Status, Retention and Origin. Use `Retention: normal` for an opted-in piece and indicate its origin as `author`, `agent`, or `mixed`. Save an exact delivery and compare the author's returned edit against the same snapshot number.

```sh
python3 skills/authentic/scripts/memory.py snapshot queue-retro draft.md --brief brief.md
python3 skills/authentic/scripts/memory.py diff queue-retro revised.md --version 1
python3 skills/authentic/scripts/memory.py check
```

A fresh clone of a shared profile lacks the local ignore file. After author approval, run project initialization in that checkout before saving private work. It preserves the shared profile. Initialization, snapshot and check reject an existing memory `.gitignore` unless its only rule is a single line containing `*`. Inspect any conflicting file yourself. Initialization will leave it untouched.

The snapshot command prints the version it creates. When the version is omitted, comparison uses the latest snapshot. Use `check --shared-profile` when Git intentionally tracks the project profile. Outside a worktree the Git tracking check reports a skip.

Fact corrections belong in the brief. Repeated style and structure changes can support a proposal after three examples across two pieces in the same scope, with no counter-evidence. After a rejection, a different pattern of the same kind and scope may need new delivery evidence if all its deliveries were cited in the rejection. The author can approve a stated preference immediately. Approval applies to the specific wording, scope and location. Agent-written text and unchanged draft text do not teach voice. Use the style profiler on author-selected, author-written samples.

Correspondence has no automatic retention. Even with memory enabled, explicitly ask to keep each message before saving it. A saved message needs `Retention: normal`, and the CLI requires `--keep-message` for correspondence. To compare it, identify the author's text in both versions and supply those portions with `--author-only` and `--edited-author-only`. With uncertain separation, skip learning. Approve general correspondence preferences with an excerpt-free source line.

## Delete memory

Ask the voice skill to forget a specific rule, observation or sample, or confirm a reset for the entire selected location. Reset removes the directory without a backup. Git history, synchronized copies and provider records are managed by their respective services. Without Python, ordinary writing still works and snapshot and check commands are unavailable.
