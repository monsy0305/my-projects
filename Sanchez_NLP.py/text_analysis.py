"""Clean text and calculate word and rhyme statistics."""

import re
import unicodedata
from collections import Counter

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# Words removed before counting vocabulary and creating word charts.
STOP_WORDS = set("""
    a an the and or but if then so of to in on at for from with as is am are
    was were be been being have has had do does did doing can could should
    would will gonna bout i im youre dont cant aint get got like know
    ako ikaw siya tayo kami kayo sila atin amin namin ninyo kanila ko mo niya
    kong mong ninyong namin nating natin ka kang akong kang kang ita itong
    wag kang
    ito iyan iyon yong yung yon yan dito diyan doon dun dito rito roon
    ang mga ng sa at na may wala walang isang lang lamang ba pa rin din daw raw
    naman kasi kung kapag kaya pero dahil dahil si upang para ni nina kay kayang
    kina kay hindi di wala pala talaga nga sana kahit lagi ngayon
    tapos saka o eh ah ay ha hmm oh oo opo yep no mag pang
    ano bakit ba ba ba din pa pa naman muna meron meron pa nang nang rin
    yo hoy kin nag
    nito nyo niyo n iyo nito niya yan ganon ganoon ganyan ganito ganun ganuon
    mismo baka siguro yata pag pagka pagkatapos una dalawa tatlo
    isang taon araw gabi umaga tanghali ha haah haaah ahh hmm oh ohh
    this that these those here there and or the a an of to from in on at
    with for you your yours youre yourself we our ours us they their theirs
    them themselves he him his she her hers it its myself mine ourself
""".split())


def normalize(text):
    """Clean text by changing to lowercase and removing links, punctuation, and digits."""
    text = unicodedata.normalize("NFKC", text.lower())
    text = re.sub(
        r"https?://\S+|www\.\S+|[^\w\s'-]|\b\w*\d\w*\b",
        " ",
        text,
    )
    return re.sub(r"\s+", " ", text).strip()


def words(text):
    """Convert text into meaningful words using the stop-word list."""
    result = []

    # ============================================================
    # TOKENIZATION
    # Split normalized text into separate word tokens.
    # ============================================================
    for word in re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ]+", normalize(text)):
        if word.startswith("nag") and len(word) > 3:
            word = word[3:]

        # ========================================================
        # STOP-WORD REMOVAL
        # Remove common words and words with one letter.
        # ========================================================
        if word not in STOP_WORDS and len(word) > 1:
            result.append(word)

    return result


def parse_rounds(text):
    """Separate the transcript into rounds and remove timestamps/speaker labels."""
    rounds = {}
    current_round = "1"

    for raw_line in text.replace("\r", "\n").split("\n"):
        line = raw_line.strip()
        if not line:
            continue

        round_match = re.search(
            r"\b(?:round|set|match)\b\s*[-:#–—]*\s*([0-9ivxlcdm]+)\b",
            line,
            re.I,
        )
        if round_match:
            current_round = round_match.group(1).upper()
            rounds.setdefault(current_round, [])
            continue

        line = re.sub(
            r"^\s*(?:manda(?:\s+baliw)?|jonas)\s*[-:]\s*",
            "",
            line,
            flags=re.I,
        ).strip()
        line = re.sub(
            r"\s*\(?\d{1,2}:\d{2}(?:\.\d+)?\)?\s*$",
            "",
            line,
        ).strip()

        if line and not re.match(r"\[.*\]", line):
            rounds.setdefault(current_round, []).append(line)

    return rounds


def make_bars(rounds):
    """Convert each round's lines into bar dictionaries for analysis."""
    return [
        {
            "round": round_name,
            "bar": bar,
            "norm": normalize(bar),
            "words": words(bar),
        }
        for round_name, bars in rounds.items()
        for bar in bars
    ]


def rhyme_key(word):
    """Create a simple vowel-based key used to group possible rhymes."""
    word = re.sub(r"[^a-z]", "", normalize(word))
    vowels = [i for i, letter in enumerate(word) if letter in "aeiou"]
    return word[vowels[-1]:] if vowels else word[-2:]


def ending_word(bar):
    """Get the last word in a bar for end-rhyme detection."""
    found = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ]+", normalize(bar))
    return found[-1] if found else ""


def analyze_rhymes(bars):
    """Assign rhyme letters and calculate density and four-bar schemes."""
    keys = {}
    labels = []

    for bar in bars:
        key = rhyme_key(ending_word(bar["bar"]))
        label = "?" if not key else keys.setdefault(
            key, chr(65 + len(keys))
        )
        bar["label"] = label
        labels.append(label)

    counts = Counter(labels)
    rhyming_bars = sum(
        count for label, count in counts.items()
        if label != "?" and count > 1
    )
    density = rhyming_bars / len(bars) * 100 if bars else 0

    scheme_counts = {
        "A-A-A-A": 0,
        "A-A-B-B": 0,
        "A-B-B-A": 0,
        "A-B-A-B": 0,
    }
    for round_name in dict.fromkeys(bar["round"] for bar in bars):
        round_labels = [
            bar["label"] for bar in bars
            if bar["round"] == round_name
        ]
        for index in range(len(round_labels) - 3):
            a, b, c, d = round_labels[index:index + 4]
            if "?" in (a, b, c, d):
                continue
            if a == b == c == d:
                scheme_counts["A-A-A-A"] += 1
            if a == b and c == d and a != c:
                scheme_counts["A-A-B-B"] += 1
            if a == d and b == c and a != b:
                scheme_counts["A-B-B-A"] += 1
            if a == c and b == d and a != b:
                scheme_counts["A-B-A-B"] += 1

    return density, scheme_counts


def ngrams(tokens, size):
    """Count repeated pairs or triples of neighboring words."""
    return Counter(
        tuple(tokens[index:index + size])
        for index in range(len(tokens) - size + 1)
    )


def find_rebuttal_matches(source_bars, target_bars, source_name, target_name):
    """Find likely rebuttals by comparing bars with TF-IDF cosine similarity."""
    source_text = [bar["norm"] for bar in source_bars]
    target_text = [bar["norm"] for bar in target_bars]
    if not source_text or not target_text:
        return []

    matrix = TfidfVectorizer(
        stop_words=list(STOP_WORDS),
        ngram_range=(1, 2),
        sublinear_tf=True,
    ).fit_transform(source_text + target_text)
    similarities = cosine_similarity(
        matrix[:len(source_text)],
        matrix[len(source_text):],
    )

    matches = []
    for i, source in enumerate(source_bars):
        for j, target in enumerate(target_bars):
            score = similarities[i, j]
            if score > 0:
                matches.append((score, source, target))
    matches.sort(key=lambda match: match[0], reverse=True)
    return matches[:10]
