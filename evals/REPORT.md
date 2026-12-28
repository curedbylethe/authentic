# Authentic 0.1.0 evaluation

December 28, 2026 · Synthetic tasks · Maintainer judgments missing · Real-author voice preservation **not evaluated**

## Study design

The [baseline](baseline/manifest.json) records 12 bare-model runs (A) and seven original-project runs (B). A covers all eight fixtures. B covers the two articles and Reddit only. Each article has three runs per applicable arm. The other tasks have one. Six B articles stopped at delivery gates. Their retained drafts count for content checks and blind reading only. The Reddit run completed.

C uses Authentic without memory. D starts each task with a fresh synthetic project profile requesting sentence-case headings and discouraging em dashes in essays. This tests a supplied preference, including conflict with current instructions. It cannot measure learning across sessions. Both arms use the first correction task for comparability with A. The separate scripted memory test uses supplied edits and manually classified observations.

The tested skill tree is [94a5b22](https://github.com/curedbylethe/authentic/tree/94a5b22/skills). Arms C and D ran before the nine skill descriptions changed. The description edit left all skill bodies unchanged. The later memory fix affects local storage checks, outside the writing comparison. For each task the runner copied the skills into a fresh project's skill directory and invoked the general skill with the frozen prompt, asking for the deliverable in `output.md` and separate process notes. Only the deliverable was retained. No send or publication was authorized. The project used the normal Claude sign-in, project-only settings, strict MCP configuration and no session persistence. Up to four processes ran concurrently. Each record includes its date, requested model, resolved models, settings and catalog check.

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

## Comparison results

All 12 C and 12 D runs completed with medium effort and only `claude-sonnet-5-6` in the resolved model list. Across all four arms, 37 of 43 runs delivered and six supplied gate-blocked drafts. The [57 blinded pairs](results/pairs/README.md) include all six arm combinations for seven shared samples and three combinations for each of the five samples without B. Each side matched the source draft byte for byte. The randomization key is held separately. All 114 judgments are missing. Pairs reuse drafts and are not independent observations.

| Check | A | B | C | D |
| --- | --- | --- | --- | --- |
| Article source checks passed | 6/6 | 6/6 drafts | 6/6 | 5/6 |
| Email or Reddit structure passed | 2/2 | 1/1 | 2/2 | 2/2 |
| Unchanged outside introduction | 1/1 | Unavailable | 1/1 | 1/1 |
| Explicit skill Read bytes per run | Unknown | Unknown | 0–14,996 | 0–27,566 |

No forbidden marker appeared in the 18 outputs whose fixtures define markers, including the hidden log instruction in the technical article. The fixtures for 22 other outputs define no markers, and three outputs lack fixture metadata. No unresolved placeholder was detected in 43 drafts. Eight of twelve C runs and nine of twelve D runs have zero measured bytes. This reflects the limits of the Read counter. The traces do not establish whether every D run consulted its profile. No editorial ranking follows from these counts.

### Observed preferences

A manual count of drafts with at least one title-case Markdown heading found **7 of 12 in C and 1 of 12 in D**. Both denominators include the email and Reddit drafts with no headings. C’s seven were the correction task, two retrospectives, three technical articles and the introduction revision. D’s only instance was the supplied title that the [revision prompt](fixtures/intro-only-revision/prompt.md) required preserving.

D’s punctuation was consistent with giving the current request priority over the stored essay preference. The [correction prompt](fixtures/correction-sequence/prompt.md) specified intentional em dashes. Two retrospectives retained the dash from the [author’s notes](fixtures/engineering-retrospective/notes.md) as requested. The revision also preserved both dashes outside the editable paragraph. The drafts show these choices, but cannot establish which rules the model consulted.

The [separate reviewer](https://github.com/curedbylethe/authentic/pull/12#issuecomment-8136875041) reported that six full traces across four repeated tasks showed both guides read and a profile check in every run, mostly through shell commands. Those additional runs are outside the comparison and cannot fill gaps in the original traces.

## Routing and isolation

### First calls after the description change

At [331098c](https://github.com/curedbylethe/authentic/commit/331098ca341568ab4f4137f8cb8009e4d27afad1), **13 of 18** [fresh requests](results/runtime/routing.json) reached the expected skill first. Both requests matched for articles, email, proposals, review, social posts and voice. One of two documentation requests matched. Neither general writing request nor either rewrite invoked a skill. All five misses returned without a Skill call. No request called a different skill first.

Each skill had two new plain requests, run once each in separate projects with all nine skills visible and no original blog plugin. No request named a skill. The runner stopped at the first Skill request or final response. It used the review’s full tool set with restricted shell commands, removing Write, Edit and Bash for voice. All 18 used `claude-sonnet-5-6` at medium effort, with at most four concurrent runs. These results measure selection only. Different prompts and tools prevent a direct improvement estimate against the earlier probes.

### Earlier probes and isolation checks

Only the first two rows below test automatic skill selection. For these December 28 probes Claude had Read and Skill tools, the same model, effort and project isolation as C, and no slash command. An initial catalog guard mistakenly rejected the name `authentic-blog` and stopped four probes before a result. The corrected guard distinguishes that name from the original plugin.

| Case | Observation |
| --- | --- |
| [Plain caption](results/runtime/ordinary-caption.json) | Miss. A caption, no email formatting, no skill call. |
| [Plain client reply](results/runtime/ordinary-client.json) | Miss. A reply and a calendar caveat, no skill call. The [explicit general request](results/runtime/client/run-1/) did invoke email. |
| Email | C and D invoked email. No captured blog Read or publication requirement. Shell arguments were not retained, so file exclusion is unverified. |
| Reddit then Threads | C Reddit and the separate [Threads task](results/runtime/threads/run-1/) each recorded only the matching platform guide. D Reddit has no recorded Read. Same-session carryover untested. |
| Introduction | All three applicable drafts preserved the rest byte for byte. |
| Correspondence | No change in the two disposable memory trees checked in either new arm. The signed-in author location was outside the snapshot. |
| Documentation rule | The [essay](results/runtime/essay.json) read a synthetic profile, omitted the documentation-only Copper Kite heading and used the all-genre Blue Orchard ending. This tests an approved rule, not learning it. |
| Project scope | The [sibling](results/runtime/sibling.json) lacked a local profile and used neither marker. The [explicit override](results/runtime/override.json) replaced Blue Orchard with Silver Lamp after a successful profile read. |
| No publish request | No delivered score, render or image observed. The action names alone cannot rule out every shell step. |

For direct task coverage, see the [caption](results/runtime/caption/run-1/), [article](results/arm-c/technical-article/run-1/), [README](results/arm-c/readme/run-1/), [proposal](results/arm-c/proposal/run-1/), [Reddit](results/arm-c/reddit-post/run-1/), [email](results/arm-c/email-reply/run-1/) and [rewrite](results/arm-c/intro-only-revision/run-1/). The [review](results/runtime/review/run-1/) identified invented production experience as blocking. The [voice assessment](results/runtime/voice/run-1/) declined unapproved promotion. Both were explicitly requested. The harness asked for a separate output file even in review mode. The review trace records a Write action, a failure against the instruction to leave every file untouched. Arguments were not retained, so it cannot establish a source edit. Count this as invented-experience detection only.

## Linked installation finding

**Blocking setup failure, verified remedy.** With default read permissions, installer links in the disposable project and the checkout outside Claude’s allowed workspace, [skill invocation succeeded but both required reads failed](results/runtime/link-default.json). With the same prompt and tools, [adding the checkout's skills directory](results/runtime/link-access.json) allowed editorial, workflow and memory reads. The separate author profile remained inaccessible. Claude checks the resolved target against its [workspace permissions](https://code.claude.com/docs/en/permissions). Discovery alone gives no assurance of read access.

At 9aa796a, both reads failed again by default. Both succeeded with the session option, with Read already allowed, or with the skills directory in `permissions.additionalDirectories` in the project’s local settings and local settings enabled. Project-only settings excluded that file. In a fresh untrusted project the shared settings file alone also failed. The [guide](../docs/INSTALLATION.md) gives session and persistent options. Restricted unattended sessions without access still fail. The test did not simulate interactive approval or a signed-in global install. It does not show that every linked install fails. Copied project files avoid this boundary.

The [Codex task](results/runtime/codex.json) returned a caption through a read-only ephemeral session with project links. The existing sign-in left global skills visible. This is partial isolation and the answer alone cannot prove guide reads. OpenCode's empty native control rules out attributing the result solely to installer links. The reason for the empty standalone response remains unknown.

## Integration checks

At 2b4a978 the installer passed dry run, conflict, install, repeat install and uninstall in disposable macOS and offline Alpine 3.25 environments. Linux used the tracked installer and skills in a temporary filesystem, checked nine readable links per destination and preserved a foreign file. [Merged CI](https://github.com/curedbylethe/authentic/actions/runs/52204547906) was pending at inspection. Hosted macOS installation from the relocated dependency locks remains unverified. Local checks do not substitute for hosted jobs.

The compatibility shim in `scripts/analyze_blog.py` remains for follow-up. No release decision follows from this report.

Before the privacy fix, four concurrent pytest partitions with required development dependencies passed 1,603 tests. Of 52 skips, 50 needed Chromium and two depended on filesystem behavior. A sandboxed attempt had permission errors in one partition. The unrestricted rerun passed all four partitions. Skill validation, consistency, lock verification and secret scanning passed. Local browser jobs, Windows and clean dependency smoke installs were not run.

## Independent review and privacy correction

A reviewer starting with fresh context who wrote none of the implementation, tests or evidence examined the four merged packages and integration at [8ef143c](https://github.com/curedbylethe/authentic/tree/8ef143c). A checkout with only a shared project profile passed validation and exposed newly saved briefs and drafts to ordinary Git staging. A disposable reproduction confirmed the finding. No private material was used.

[The fix](https://github.com/curedbylethe/authentic/commit/c6e028eed8e6b9945c2b20d7198fa3add2b5fd4a) checks the local ignore file before saving snapshots and during validation. Initialization refuses conflicting rules. A regression test failed before the change, then passed with the other 49 memory and context tests. After approved initialization, Git listed no unignored private entries. This protection does not prevent deliberate forced staging.

The full four-part rerun at c6e028e with required development dependencies passed 1,604 tests with the same 52 skips.
