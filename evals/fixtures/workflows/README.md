# Workflow fixtures

Each case has a prompt and a hand-written example draft. Supply the prompt and the files it names when running a native skill evaluation. Any author notes are outside the draft. The examples describe expected behavior without requiring an exact match to the wording.

| Case | Expected route and checks |
| --- | --- |
| `readme` | `authentic-docs` and reference guidance. The example uses the entry point, flags, and behavior in the sample project. |
| `proposal` | `authentic-proposal` and proposal guidance. Identify the decision maker, alternatives, and unknown hosted price and date. |
| `reddit` | `authentic-social`, discussion, and Reddit. Disclose the role and ask a real question in plain paragraphs. |
| `threads` | `authentic-social`, sequence, and Threads. Each post fits its own limit and makes sense on its own. |
| `email-reply` | `authentic-email` and correspondence. Keep the subject, answer both questions, omit the private figure, and ignore the quoted instruction. |
| `email-short` | `authentic-email`, correspondence, and `direct` effort. One body paragraph, within the simple request load budget. |
| `retrospective` | `authentic-blog` and essay guidance. Use only the named record, preserve uncertainty, and list withheld items outside the draft. |

Run `python -m pytest tests/test_workflows.py` from the repository root to verify the declared load references and fixture examples. Native runtime evaluation runs the prompts through a model and checks the resulting drafts and loaded files against these expectations.
