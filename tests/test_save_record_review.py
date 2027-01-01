"""The native saver publishes portable commands and leaves the private input intact."""

import subprocess
import sys

import pytest
import yaml
from test_record_review_contract import reviews, sample  # noqa: F401


def run_saver(repo_root, root, content):
    return subprocess.run(
        [sys.executable, str(repo_root / "scripts/save_record_review.py"), str(content)],
        cwd=root, capture_output=True, text=True,
    )


@pytest.mark.parametrize("home", ["/Users/example", "/home/example"])
def test_adapter_receipt_is_private_in_both_outputs(repo_root, sample, reviews, home):  # noqa: F811
    root, review = sample
    checkout = f"{home}/private-work/claw"
    args = "imodulondb --timeout 15 search --organism demo --dataset example --query 'two words'"
    command = f"env PYTHONDONTWRITEBYTECODE=1 {checkout}/.venv/bin/kg-microbe-sources {args}"
    review["checks"][0].update(command=command, exit_code=0)
    content = root.parent / "private receipt.yaml"
    raw = yaml.safe_dump(review).encode()
    content.write_bytes(raw)

    result = run_saver(repo_root, root, content)
    assert result.returncode == 0, result.stderr
    assert content.read_bytes() == raw
    path = next(root.glob("reviews/structured/*/review.yaml"))
    for output in (path, path.with_name("review.md")):
        text = output.read_text()
        assert home not in text and "private-work" not in text
    review["checks"][0]["command"] = command.replace(checkout, "$CLAW_ROOT")
    assert reviews.read_review(root, path.relative_to(root).as_posix()) == review


def test_project_argument_and_failed_check_keep_their_meaning(repo_root, sample, reviews):  # noqa: F811
    root, review = sample
    checkout = "/home/example/private work/claw"
    command = f'uv run --project "{checkout}" kg-microbe-sources imodulondb datasets'
    review["checks"][0].update(command=command, required=False, status="failed", exit_code=7)
    review["summary"] = "Public policy at https://example.org/home/about/."
    content = root.parent / "receipt.yaml"
    content.write_text(yaml.safe_dump(review))
    result = run_saver(repo_root, root, content)
    assert result.returncode == 0, result.stderr
    path = next(root.glob("reviews/structured/*/review.yaml"))
    review["checks"][0]["command"] = command.replace(checkout, "$CLAW_ROOT")
    assert reviews.read_review(root, path.relative_to(root).as_posix()) == review


def test_unhandled_personal_path_is_refused_before_publication(repo_root, sample):  # noqa: F811
    root, review = sample
    review["checks"][0]["summary"] = "Output saved in /Users/example/private-work/results"
    content = root.parent / "receipt.yaml"
    content.write_text(yaml.safe_dump(review))
    result = run_saver(repo_root, root, content)
    assert result.returncode != 0
    assert "home directory" in result.stderr and "private-work" not in result.stderr
    assert not (root / "reviews").exists()
