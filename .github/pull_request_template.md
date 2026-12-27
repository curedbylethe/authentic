## Summary
<!-- 1-3 bullet points describing what changed and why -->

## Type of change
- [ ] Bug fix (non-breaking change that fixes an issue)
- [ ] New feature (non-breaking change that adds functionality)
- [ ] Breaking change (fix or feature that changes existing behavior; explain below)
- [ ] Documentation update
- [ ] Security fix
- [ ] Refactor / chore (no functional change)

## Linked issue
<!-- e.g. Closes #123, Refs #456 -->

## Test plan
- [ ] Tests pass (`python3 -m pytest tests/ -v`)
- [ ] Validators pass (`python3 scripts/validate_skills.py --root .`, `python3 scripts/consistency_check.py --root .`, `python3 scripts/check_secrets.py`, `uv lock --check`)
- [ ] Manual verification completed for user-facing flows

## Documentation and ownership
- [ ] Changes stay inside package ownership in `AGENTS.md`
- [ ] `docs/CONTRIBUTORS.md` and `NOTICE` updated if third-party material changed

## Security checklist (if applicable)
- [ ] No hardcoded secrets, API keys, or credentials
- [ ] No `Bash` tool grants in retained agent frontmatter
- [ ] No skill `allowed-tools` preapprovals
- [ ] Trust boundaries updated in `SECURITY.md` if new untrusted-data surfaces were introduced

## Contributor reference
See [CONTRIBUTING.md](CONTRIBUTING.md) for setup and conventions.
