"""Save a new AntibioticMech review through the shared CLAW contract."""

import argparse
import json
import re
import shlex
from pathlib import Path

import record_review

# Do not mistake a public URL containing a "home" segment for a local path.
HOME = re.compile(r"""(?<![\w./])/(?:Users|home)/[^/\s'"]+""")
RUNNER = "/.venv/bin/kg-microbe-sources"


def portable_command(command: str) -> str:
    if not HOME.search(command):
        return command
    # Locate the checkout without rewriting quoting, flags or query text.
    words = shlex.split(command)
    for index, word in enumerate(words):
        if not HOME.match(word):
            continue
        if word.endswith(RUNNER):
            command = command.replace(word, "$CLAW_ROOT" + RUNNER)
        elif index and words[index - 1] == "--project" and "kg-microbe-sources" in words:
            command = command.replace(word, "$CLAW_ROOT")
    return HOME.sub("$HOME", command)


def prepare_review(review: dict) -> None:
    record_review.validate_review(review)
    for check in review["checks"]:
        if check.get("command"):
            check["command"] = portable_command(check["command"])
    # The shared renderer embeds the exact authoritative YAML in the Markdown.
    if HOME.search(record_review.render_markdown(review)):
        raise record_review.ReviewError("Personal home directory in review output.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("content", type=Path)
    args = parser.parse_args()
    try:
        review = record_review.load_document(args.content.read_bytes())
        prepare_review(review)
        path = record_review.save_review(Path.cwd(), review)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps({"review": str(path), "markdown": str(path.with_name("review.md"))}))


if __name__ == "__main__":
    main()
