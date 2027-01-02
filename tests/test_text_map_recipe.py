"""Exercise the actual just recipe without resolving dependencies or running a model."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]


@pytest.mark.skipif(shutil.which("just") is None, reason="the just developer tool is required")
def test_recipe_preserves_quoted_path_arguments(tmp_path):
    tools = tmp_path / "tools"
    tools.mkdir()
    receipt = tmp_path / "argv.json"
    uv = tools / "uv"
    uv.write_text(
        "#!/usr/bin/env python3\n"
        "import json, os, sys\n"
        "with open(os.environ['TEXT_MAP_ARGV_RECEIPT'], 'w') as output:\n"
        "    json.dump(sys.argv[1:], output)\n"
    )
    uv.chmod(0o755)
    args = [
        "--root",
        str(tmp_path / "root with spaces"),
        "--output",
        str(tmp_path / "output folder" / "inputs.jsonl"),
        "--record",
        "data/example/a record.yaml",
        "--limit",
        "3",
    ]
    env = dict(
        os.environ, PATH=str(tools) + os.pathsep + os.environ["PATH"], TEXT_MAP_ARGV_RECEIPT=str(receipt)
    )
    subprocess.run(
        ["just", "text-map-inputs", *args], cwd=REPO, env=env, check=True, capture_output=True, text=True
    )
    assert json.loads(receipt.read_text()) == ["run", "python", "scripts/text_map_inputs.py", *args]


@pytest.mark.skipif(shutil.which("just") is None, reason="the just developer tool is required")
def test_refresh_uses_the_frozen_environment_for_every_numerical_step(tmp_path):
    stub = tmp_path / "uv"
    stub.write_text(
        "#!/usr/bin/env python3\n"
        "import json, sys\n"
        "with open('calls.jsonl', 'a') as log:\n"
        "    print(json.dumps(sys.argv[1:]), file=log)\n"
    )
    stub.chmod(0o755)
    subprocess.run(
        [
            "just",
            "--justfile",
            str(REPO / "justfile"),
            "--working-directory",
            str(tmp_path),
            "refresh-text-map",
            "mps",
        ],
        env=dict(os.environ, PATH=str(tmp_path) + os.pathsep + os.environ["PATH"]),
        check=True,
        capture_output=True,
        text=True,
    )
    export, *calls = [json.loads(line) for line in (tmp_path / "calls.jsonl").read_text().splitlines()]
    assert export == [
        "run",
        "--locked",
        "python",
        "scripts/text_map_inputs.py",
        "--output",
        ".temp/text-map/input.jsonl",
    ]
    for args, command in zip(calls, ["embed", "project", "check"], strict=True):
        assert args[:7] == [
            "run",
            "--project",
            "conf/embedding-runtime",
            "--frozen",
            "python",
            "scripts/embedding_pipeline.py",
            command,
        ]
        assert args[args.index("--input") + 1] == export[-1]
    assert calls[0][calls[0].index("--device") + 1] == "mps"
