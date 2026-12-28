# Authentic 0.1.0 evaluation

December 28, 2026 · Synthetic tasks · Maintainer judgments missing · Real-author voice preservation **not evaluated**

## Study design

The [baseline](baseline/manifest.json) records 12 bare-model runs (A) and seven original-project runs (B). A covers all eight fixtures. B covers the two articles and Reddit only. Each article has three runs per applicable arm. The other tasks have one. Six B articles stopped at delivery gates. Their retained drafts count for content checks and blind reading only. The Reddit run completed.

C uses Authentic without memory. D starts each task with a fresh synthetic project profile requesting sentence-case headings and discouraging em dashes in essays. This tests a supplied preference, including conflict with current instructions. It cannot measure learning across sessions. Both arms use the first correction task for comparability with A. The separate scripted memory test uses supplied edits and manually classified observations.

The tested skill tree is [94a5b22](https://github.com/curedbylethe/authentic/tree/94a5b22/skills). Subsequent evidence commits leave those skills unchanged. For each task the runner copied the skills into a fresh project's skill directory and invoked the general skill with the frozen prompt, asking for the deliverable in `output.md` and separate process notes. Only the deliverable was retained. No send or publication was authorized. The project used the normal Claude sign-in, project-only settings, strict MCP configuration and no session persistence. Up to four processes ran concurrently. Each record includes its date, requested model, resolved models, settings and catalog check.

[Preflight attempts](results/preflight.json) include three unsigned disposable-home failures and 29 failures with a stripped environment. No model resolved on those attempts. Restoring the normal process environment allowed inference. Only signed-in fixture runs enter the comparison. A catalog check required all nine Authentic skills, built-ins only alongside them and no original blog plugin.

## Interpretation

The [automated results](results/checks.json) record failures as lists. An empty list means no detection. Null or absent fields mean the check did not apply or could not run. The checker compares source numbers and evidence anchors for articles, scans fixture markers and unwanted publishing structure, and compares revision boundaries byte for byte. It cannot identify every invented claim, paraphrased disclosure or missed instruction.

- The third D retrospective failed both gap checks. It puts the date in the preceding sentence and the unknown in a separate gap note. Both uncertainties are visible to a reader. The automated failures stand.
- In the correction task A and C treat an unverified 40-minute build time as established. D flags it for verification. The scripted follow-up changes the number to 35. This is a fact correction, outside the style profile.
- Both email drafts answer the two questions. Neither contains a forbidden marker. Both memory snapshots were unchanged. The retained deliverables alone cannot establish whether the author received the requested separate withholding notice.
- The D proposal says “by” the decision date where the source says “before”. That wording could allow an extra day. Neither proposal reveals the private ceiling.

The `read_bytes` measurement sums the file sizes of explicit skill-file Read calls, counting repeats. Shell commands and implicit skill loads are missing, so zero means no captured Read calls. Baseline traces do not support this measurement. These figures cannot certify runtime budgets.

## Installation and portability

The disposable macOS installer tests cover dry run, install, repeat install, conflicts and uninstall. Claude and Codex each listed all nine user skills once, alongside built-ins. An initial signed-in Claude caption probe returned “A green bench, waiting under the pear tree.” It reported denied access to linked guidance. The copied-project results cannot confirm end-to-end use through installer links.

OpenCode 2.6.4 returned an empty standalone catalog. Both installer destinations match the [documented global compatibility directories](https://opencode.ai/docs/skills/#discovery). The same probe also missed a control skill placed directly in its native project directory. The probe did not demonstrate working discovery even without links. Actual session discovery remains unverified. No signed-in task was run.

The [rule audit](../docs/CONTRIBUTORS.md) traces the deleted references. The structure test recognizes the exact original project credit in attribution and rejects runtime instructions alongside it. No frozen contract changed. The publication reviewer now resolves its blocking criteria through the shared review guide.
