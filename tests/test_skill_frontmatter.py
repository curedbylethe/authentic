"""Real YAML metadata regressions and installed-relative Markdown contracts."""

from __future__ import annotations

from pathlib import Path
import re
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from validate_skills import FrontmatterError, parse_frontmatter, validate_bundle, validate_frontmatter


def skill(**updates):
    fields = dict(name="blog-fixture", description="Fixture", license="MIT", **{"user-invocable": True, "argument-hint": "<file>"})
    fields.update(updates)
    return fields


def test_maintained_bundle_uses_one_yaml_and_policy_validator():
    assert validate_bundle(ROOT) == []
    skills = ROOT / "skills"
    assert len(list(skills.glob("*/SKILL.md"))) == 9
    assert not list(skills.glob("blog*"))
    assert not (ROOT / "agents").exists()


@pytest.mark.parametrize("yaml_body", ["name: one\nname: two", "metadata:\n  version: a\n  version: b", "description: [unterminated", "- one\n- two", "null", "1: value"])
def test_real_yaml_rejects_duplicate_malformed_and_nonmapping_frontmatter(yaml_body):
    with pytest.raises(FrontmatterError):
        parse_frontmatter(f"---\n{yaml_body}\n---\nBody")


@pytest.mark.parametrize("text", ["Body", "\n---\nname: one\n---", "---\nname: one"])
def test_missing_or_unterminated_yaml_fails(text):
    with pytest.raises(FrontmatterError):
        parse_frontmatter(text)


def test_folded_description_map_metadata_and_yaml_booleans():
    fields = parse_frontmatter('---\nname: blog-fixture\ndescription: >\n  First line\n  second line\nlicense: MIT\nuser-invocable: false\nmetadata:\n  version: "1.0"\n  nested: {reviewed: true}\n---\nBody')
    assert "First line second line" in fields["description"]
    assert fields["metadata"]["nested"]["reviewed"] is True
    assert validate_frontmatter(fields) == []


def test_native_missing_invocation_defaults_true_and_misspelling_is_caught():
    fields = skill()
    del fields["user-invocable"]
    del fields["argument-hint"]
    del fields["license"]
    assert validate_frontmatter(fields, project_policy=False) == []
    assert validate_frontmatter(fields) == []
    fields["user-invokable"] = False
    assert any("misspelled" in error for error in validate_frontmatter(fields))


@pytest.mark.parametrize("updates", [{"user-invocable": "false"}, {"user-invocable": 0}, {"metadata": "version: 1"}, {"description": ["words"]}, {"allowed-tools": {"Bash": True}}, {"disable-model-invocation": []}])
def test_project_typed_metadata_rejects_wrong_shapes(updates):
    assert any("invalid type" in error for error in validate_frontmatter(skill(**updates)))


@pytest.mark.parametrize("tools", ["Read Grep", "Read, Grep", ["Read", "Grep", "Bash(git status *)"]])
def test_allowed_tools_host_support_is_separate_from_no_preapproval_policy(tools):
    fields = skill(**{"allowed-tools": tools})
    assert validate_frontmatter(fields, project_policy=False) == []
    assert validate_frontmatter(fields) == ["allowed-tools is valid host preapproval metadata, but project policy forbids skill preapprovals"]


@pytest.mark.parametrize("tools", ["Read, Grep, Bash", ["Read", "Bash"], ["Bash(git status *)"]])
def test_agent_actual_allowlist_rejects_bash_grants(tools):
    fields = dict(name="fixture", description="Fixture", tools=tools)
    assert any("Bash" in error for error in validate_frontmatter(fields, agent=True))
    assert validate_frontmatter(fields, agent=True, project_policy=False) == []


def test_agent_explicit_tools_policy_does_not_silently_inherit():
    assert validate_frontmatter(dict(name="fixture", description="Fixture"), agent=True) == ["missing required field tools"]


def test_cli_nonzero_diagnostics_for_real_invalid_file(tmp_path):
    path = tmp_path / "skills" / "blog-fixture" / "SKILL.md"
    path.parent.mkdir(parents=True)
    path.write_text("---\nname: first\nname: duplicate\n---\n")
    result = subprocess.run([sys.executable, str(ROOT / "scripts/validate_skills.py"), "--root", str(tmp_path)], capture_output=True, text=True)
    assert result.returncode == 1
    assert "skills/blog-fixture/SKILL.md: duplicate field 'name'" in result.stderr


def test_nested_google_helper_uses_resolved_skill_path(tmp_path):
    anchor = tmp_path / "trusted skill with spaces"
    runner = anchor / "scripts/google/run.py"
    runner.parent.mkdir(parents=True)
    runner.write_text("from pathlib import Path\nprint(Path(__file__).resolve())")
    cwd = tmp_path / "unrelated consumer"
    poison = cwd / "scripts/google/run.py"
    poison.parent.mkdir(parents=True)
    poison.write_text("raise AssertionError('POISON CWD')")
    text = (ROOT / "skills/authentic-blog/capabilities/google.md").read_text()
    block = next(block for block in re.findall(r"```bash\n(.*?)\n```", text, re.S) if "BLOG_SKILLS_DIR=" in block)
    block = block.replace("<absolute-skill-dir>", str(anchor))
    result = subprocess.run(["bash", "-c", block], cwd=cwd, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == str(runner)
    runner.unlink()
    result = subprocess.run(["bash", "-c", block], cwd=cwd, capture_output=True, text=True)
    assert result.returncode != 0
    assert "POISON CWD" not in result.stderr
