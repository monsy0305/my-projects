"""Load rap-battle transcript text files."""

from pathlib import Path


def load_transcript(filename, aliases=()):
    """Find a transcript beside this script or in the current project folder."""
    project_folder = Path(__file__).resolve().parent

    for name in (filename, *aliases):
        for base in (project_folder, Path.cwd()):
            path = base / name
            if path.exists():
                return path.read_text(encoding="utf-8", errors="replace")

    raise FileNotFoundError(f"Missing {filename}; place it beside this script.")
