"""Offline push/queue decisions and the matching workflow contract."""

import json
import runpy
import subprocess
from pathlib import Path

import pytest
import yaml

HELPER = Path(__file__).resolve().parents[1] / "scripts/reuse_merge_group.py"
REPO = "CultureBotAI/AntibioticMech"
HEAD, BASE, OTHER = "1" * 40, "2" * 40, "3" * 40
BRANCH = f"gh-readonly-queue/main/pr-1256-{BASE}"
RUN = {
    "id": 42, "run_attempt": 1, "event": "merge_group", "path": ".github/workflows/main.yaml",
    "repository": {"full_name": REPO}, "head_repository": {"full_name": REPO},
    "head_sha": HEAD, "head_branch": BRANCH, "status": "completed", "conclusion": "success",
}


@pytest.fixture
def push(monkeypatch, tmp_path):
    env = {
        "GITHUB_EVENT_NAME": "push", "GITHUB_REF": "refs/heads/main", "GITHUB_RUN_ATTEMPT": "1",
        "GITHUB_REPOSITORY": REPO, "GITHUB_SHA": HEAD, "GITHUB_EVENT_PATH": str(tmp_path / "push.json"),
        "GITHUB_STEP_SUMMARY": str(tmp_path / "summary"), "GITHUB_OUTPUT": str(tmp_path / "output"),
    }
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    calls = []

    def run(*, runs=(RUN,), response=None, git=(HEAD, BASE), **changes):
        event = {"before": BASE, "after": HEAD, "ref": "refs/heads/main", "forced": False, **changes}
        (tmp_path / "push.json").write_text(json.dumps(event))

        def offline(command, **kwargs):
            if command[0] == "git":
                assert command == ["git", "rev-parse", "HEAD", "HEAD^1"]
                return "\n".join(git) + "\n"
            calls.append(command)
            assert command[:2] == ["gh", "api"] and 0 < kwargs["timeout"] <= 20
            if isinstance(response, Exception):
                raise response
            return json.dumps({"workflow_runs": runs}) if response is None else response

        monkeypatch.setattr(subprocess, "check_output", offline)
        runpy.run_path(str(HELPER), run_name="__main__")
        return (tmp_path / "output").exists()

    return run, calls


def test_only_verified_run_is_linked(push, tmp_path):
    run, calls = push
    assert run(runs=[dict(RUN, id=41, conclusion="failure"), RUN])
    endpoint = f"repos/{REPO}/actions/workflows/main.yaml/runs"
    endpoint += f"?event=merge_group&status=success&head_sha={HEAD}"
    assert calls == [["gh", "api", endpoint]]
    assert (tmp_path / "output").read_text() == "reused=true\n"
    summary = (tmp_path / "summary").read_text()
    assert f"https://github.com/{REPO}/actions/runs/42" in summary
    assert HEAD in summary and BASE in summary


@pytest.mark.parametrize("change", [
    {"event": "push"}, {"event": "pull_request"}, {"event": "workflow_dispatch"}, {"event": "schedule"},
    {"head_sha": OTHER}, {"status": "in_progress"}, {"conclusion": "failure"},
    {"conclusion": "cancelled"}, {"run_attempt": 2}, {"run_attempt": True}, {"run_attempt": 1.0},
    {"id": "42\nreused=true"}, {"id": 0},
    {"path": ".github/workflows/other.yaml", "name": "Build and test"},
    {"repository": {"full_name": "other/repo"}}, {"head_repository": {"full_name": "other/repo"}},
    {"head_branch": BRANCH.replace(BASE, OTHER)}, {"head_branch": BRANCH.replace("main/", "other/")},
    {"head_branch": BRANCH + "-extra"}, {"head_branch": "main"}, {"head_branch": None},
    {"head_branch": BRANCH.replace("1256", "bogus")}, {"head_branch": BRANCH[:-1]},
])
def test_nonmatching_run_builds(push, change):
    run, _ = push
    assert not run(runs=[dict(RUN, **change)])


@pytest.mark.parametrize("options", [
    {"runs": []}, {"runs": [None]}, {"runs": [{}]}, {"runs": None},
    {"response": "invalid JSON"}, {"response": '{"message":"forbidden"}'},
    {"response": subprocess.CalledProcessError(1, "gh")}, {"response": FileNotFoundError()},
    {"response": subprocess.TimeoutExpired("gh", 15)},
])
def test_missing_or_invalid_evidence_builds(push, options, tmp_path):
    run, calls = push
    assert not run(**options)
    assert len(calls) == 1
    assert not (tmp_path / "summary").exists()


@pytest.mark.parametrize("env,options", [
    ({"GITHUB_EVENT_NAME": "pull_request"}, {}), ({"GITHUB_EVENT_NAME": "merge_group"}, {}),
    ({"GITHUB_EVENT_NAME": "workflow_dispatch"}, {}), ({"GITHUB_RUN_ATTEMPT": "2"}, {}),
    ({"GITHUB_RUN_ATTEMPT": ""}, {}), ({"GITHUB_REF": "refs/heads/other"}, {}),
    ({}, {"forced": True}), ({}, {"ref": "refs/tags/main"}), ({}, {"after": OTHER}),
    ({}, {"before": "0" * 40}), ({}, {"before": ""}), ({}, {"before": "invalid"}),
    ({}, {"git": (HEAD, OTHER)}), ({}, {"git": (OTHER, BASE)}),
    ({"GITHUB_SHA": "invalid"}, {"after": "invalid"}),
])
def test_ineligible_context_never_calls_api(push, monkeypatch, env, options):
    run, calls = push
    for key, value in env.items():
        monkeypatch.setenv(key, value)
    assert not run(**options)
    assert not calls


def test_no_summary_no_skip(push, monkeypatch, tmp_path):
    run, _ = push
    monkeypatch.setenv("GITHUB_STEP_SUMMARY", str(tmp_path))
    assert not run()


def test_unwritable_output_does_not_claim_reuse(push, monkeypatch, tmp_path):
    run, _ = push
    monkeypatch.setenv("GITHUB_OUTPUT", str(tmp_path))
    assert not run()
    assert not (tmp_path / "summary").read_text()


def test_workflow_preserves_contract_and_defaults_to_build():
    workflow = yaml.safe_load((Path(__file__).parents[1] / RUN["path"]).read_text())
    assert workflow["name"] == "Build and test"
    assert workflow.get("on", workflow.get(True)) == {
        "push": {"branches": ["main"]}, "pull_request": None, "merge_group": {"types": ["checks_requested"]},
    }
    assert workflow["permissions"] == {"contents": "read", "actions": "read"}
    assert list(workflow["jobs"]) == ["qc"]
    job = workflow["jobs"]["qc"]
    assert "name" not in job and "if" not in job
    checkout, probe, setup, sync, reviews, gate, failure = job["steps"]
    # Reviewed Node 24 releases. Recheck the runtimes when updating the pins.
    assert checkout["uses"] == "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1"
    assert setup["uses"] == "astral-sh/setup-uv@36300bab3f61b84e19f32b6bd26b7897f3c7e951"
    assert failure["uses"] == "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9"
    assert checkout["with"]["fetch-depth"] == 0
    assert "if" not in checkout
    assert checkout["with"]["persist-credentials"] is False
    assert probe["if"] == (
        "github.event_name == 'push' && github.ref == 'refs/heads/main' && github.run_attempt == '1'"
    )
    assert probe["id"] == "reuse" and probe["continue-on-error"] is True
    assert probe["run"] == "python3 -I scripts/reuse_merge_group.py"
    assert probe["env"] == {"GH_TOKEN": "${{ github.token }}"}
    # A verified repeat still populates the main-branch dependency cache.
    assert "if" not in setup and "if" not in sync
    assert setup["with"]["enable-cache"] is True
    assert sync["run"] == "uv sync --extra dev --extra chemical-map"
    assert "github.event.merge_group.base_sha" in job["env"]["RECORD_REVIEW_BASE"]
    assert "github.event.before" in job["env"]["RECORD_REVIEW_BASE"]
    assert "uv run pytest -q tests/test_record_review_contract.py" in reviews["run"]
    assert gate["run"] == "uv run --extra chemical-map python scripts/run_qc.py"
    for step in (reviews, gate):
        assert step["if"] == "steps.reuse.outcome != 'success' || steps.reuse.outputs.reused != 'true'"
        assert not step.get("continue-on-error")
    assert failure["if"] == "failure()"
    assert failure["with"] == {
        "name": "validation-failures", "path": "reports/", "if-no-files-found": "ignore",
    }
