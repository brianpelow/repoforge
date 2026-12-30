"""Each template must produce a repository that works as written."""

from __future__ import annotations

import ast
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

from repoforge.core.auditor import RepoAuditor
from repoforge.core.config import ScaffoldConfig
from repoforge.core.generator import RepoGenerator
from repoforge.core.templates import TEMPLATES


def scaffold(tmp_path: Path, template: str) -> Path:
    config = ScaffoldConfig(
        name="demo-repo", template=template, output_dir=tmp_path, description='A "quoted" one'
    )
    generator = RepoGenerator(config)
    generator.create_structure()
    generator.write_configs()
    generator.write_workflows()
    generator.write_readme()
    return config.repo_path


@pytest.mark.parametrize("template", sorted(TEMPLATES))
def test_scaffold_is_coherent(tmp_path: Path, template: str) -> None:
    repo = scaffold(tmp_path, template)
    project = tomllib.loads((repo / "pyproject.toml").read_text())["project"]
    assert project["dependencies"] == TEMPLATES[template]["dependencies"]
    for script in project.get("scripts", {}).values():
        module, _, name = script.partition(":")
        tree = ast.parse((repo / "src" / (module.replace(".", "/") + ".py")).read_text())
        names = {n.name for n in tree.body if isinstance(n, ast.FunctionDef)}
        names |= {t.id for n in tree.body if isinstance(n, ast.Assign) for t in n.targets}
        assert name in names
    lint = subprocess.run(
        [sys.executable, "-m", "ruff", "check", "."], cwd=repo, capture_output=True, text=True
    )
    assert lint.returncode == 0, lint.stdout
    failed = [c["name"] for c in RepoAuditor(repo).run() if not c["passed"]]
    assert failed == ["Dependency lock file present"]


def test_library_test_passes(tmp_path: Path) -> None:
    repo = scaffold(tmp_path, "python-library")
    run = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"],
        cwd=repo,
        env={"PYTHONPATH": str(repo / "src")},
        capture_output=True,
        text=True,
    )
    assert run.returncode == 0, run.stdout


def test_unknown_template_and_existing_folder_are_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="Unknown template"):
        RepoGenerator(ScaffoldConfig(name="x", template="nope", output_dir=tmp_path))
    (tmp_path / "x").mkdir()
    (tmp_path / "x" / "keep.txt").write_text("mine")
    with pytest.raises(ValueError, match="not empty"):
        RepoGenerator(ScaffoldConfig(name="x", output_dir=tmp_path))


def test_secret_scan_reads_env_files_and_skips_references(tmp_path: Path) -> None:
    def clean() -> bool:
        return next(c for c in RepoAuditor(tmp_path).run() if "secrets" in c["name"])["passed"]

    (tmp_path / "ci.yml").write_text('token: "${{ secrets.TOKEN }}"\n')
    assert clean()
    (tmp_path / ".env").write_text("X=" + "ghp_" + "a" * 36 + "\n")
    assert not clean()
