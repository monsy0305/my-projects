"""Run the rap-battle NLP analysis and generate the HTML dashboard."""

import time
from collections import Counter
from pathlib import Path

from input_data import load_transcript
from text_analysis import analyze_rhymes, make_bars, parse_rounds
from dashboard import create_dashboard


PROJECT_FOLDER = Path(__file__).resolve().parent
HTML_OUTPUT = PROJECT_FOLDER / "rap_analysis.html"
if HTML_OUTPUT.exists():
    HTML_OUTPUT.unlink()

MANDA_ALIASES = (
    "MANDABALIW.txt",
    "MAGDABALIW.txt",
    "MandaBaliw.txt",
    "MagdaBaliw.txt",
)


def find_manda_file():
    """Locate the Manda transcript by checking project filenames."""
    for name in MANDA_ALIASES:
        path = PROJECT_FOLDER / name
        if path.exists():
            return path
    return None


def generate_report(open_browser=True):
    """Load transcripts, analyze them, and regenerate the HTML report."""
    manda_text = load_transcript(
        "MANDABALIW.txt",
        MANDA_ALIASES[1:],
    )
    jonas_text = load_transcript("Jonas.txt")

    manda_bars = make_bars(parse_rounds(manda_text))
    jonas_bars = make_bars(parse_rounds(jonas_text))

    # ============================================================
    # WORD COUNTING
    # Count every token returned by text_analysis.words().
    # ============================================================
    manda_words = Counter(word for bar in manda_bars for word in bar["words"])
    jonas_words = Counter(word for bar in jonas_bars for word in bar["words"])
    manda_rhymes = analyze_rhymes(manda_bars)
    jonas_rhymes = analyze_rhymes(jonas_bars)

    output_path = create_dashboard(
        manda_bars,
        jonas_bars,
        manda_words,
        jonas_words,
        manda_rhymes,
        jonas_rhymes,
        open_browser=open_browser,
    )
    print(
        f"Saved {output_path.name}: "
        f"{len(manda_bars)} Manda bars, "
        f"{len(jonas_bars)} Jonas bars."
    )
    print("MANDABALIW top words:", manda_words.most_common(15))
    print("Jonas top words:", jonas_words.most_common(15))


generate_report(open_browser=True)

# Keep running so transcript saves automatically regenerate the HTML.
watched_files = [
    find_manda_file(),
    PROJECT_FOLDER / "Jonas.txt",
]
watched_files = [path for path in watched_files if path and path.exists()]
last_modified = {
    path: path.stat().st_mtime_ns
    for path in watched_files
}

print("Watching transcripts for changes. Press Ctrl+C to stop.")
try:
    while True:
        time.sleep(1)
        changed = []
        for path in watched_files:
            modified = path.stat().st_mtime_ns
            if modified != last_modified[path]:
                last_modified[path] = modified
                changed.append(path.name)

        if changed:
            print("Text changed:", ", ".join(changed))
            generate_report(open_browser=False)
except KeyboardInterrupt:
    print("Stopped watching transcripts.")
