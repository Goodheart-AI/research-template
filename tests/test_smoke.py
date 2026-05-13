def test_smoke() -> None:
    assert True


def test_new_template_files_exist():
    """Wave 1-3 added these files. Their existence is part of the contract."""
    from pathlib import Path

    template_root = Path(__file__).parent.parent

    new_files = [
        "WORKFLOW.md",
        ".env.example",
        "scripts/model_client.py",
        "config/critical_paths.json",
        "docs/CONTEXT.md",
        "docs/agent-roles.md",
        "docs/safety-patterns.md",
        "docs/adr/index.md",
        "docs/adr/0001-template.md",
        ".claude/skills/reverse-engineer-codebase/SKILL.md",
        ".claude/skills/grill-with-docs/SKILL.md",
        ".claude/skills/adr-write/SKILL.md",
        ".claude/skills/golden-principles-audit/SKILL.md",
        ".claude/skills/research-rhythm/SKILL.md",
        ".claude/hooks/auto_route_review.py",
        ".claude/hooks/golden_principles_gc.py",
    ]

    missing = [f for f in new_files if not (template_root / f).is_file()]
    assert not missing, f"Missing template files: {missing}"


def test_agents_md_under_100_lines():
    """AGENTS.md is a map, not an encyclopedia."""
    from pathlib import Path

    agents_md = Path(__file__).parent.parent / "AGENTS.md"
    line_count = sum(1 for _ in agents_md.open())
    assert line_count <= 100, (
        f"AGENTS.md is {line_count} lines; budget is 100. Fold detail into skills/docs."
    )


def test_skill_count():
    """Wave 1 added 5 new skills. Expected total = 12 existing + 5 new = 17."""
    from pathlib import Path

    skills_dir = Path(__file__).parent.parent / ".claude" / "skills"
    skill_md_files = list(skills_dir.glob("*/SKILL.md"))
    assert len(skill_md_files) >= 17, f"Expected >=17 skills, found {len(skill_md_files)}"
