"""Fetch a trusted model revision and print its cached snapshot path."""
import argparse
import re
from pathlib import Path

from huggingface_hub import snapshot_download

from model import MODEL_FILES


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("revision", help="Full commit SHA from the private model repository")
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9a-f]{40}", args.revision):
        parser.error("revision must be a full lowercase commit SHA")

    try:
        snapshot = snapshot_download(
            "Dhanesha/mindful-mentalbert",
            revision=args.revision,
            allow_patterns=list(MODEL_FILES),
            token=True,
        )
    except Exception:
        parser.exit(1, "Model fetch failed. Check Hugging Face login, repository access, revision, and network.\n")

    if any(not (Path(snapshot) / filename).is_file() for filename in MODEL_FILES):
        parser.exit(1, "The pinned snapshot is missing required files.\n")
    print(snapshot)


if __name__ == "__main__":
    main()
