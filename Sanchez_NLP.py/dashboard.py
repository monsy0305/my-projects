"""Build the rap-battle HTML dashboard."""

import html
import webbrowser
from pathlib import Path


CSS = """
<style>
*{box-sizing:border-box}
:root{--ink:#f8fafc;--muted:#94a3b8;--line:#263244;--manda:#22c55e;--jonas:#f59e0b}
body{margin:0;color:#cbd5e1;font:15px/1.5 Arial,sans-serif;background:#0b1120}
.wrap{max-width:1300px;margin:auto;padding:32px}
.hero{display:flex;justify-content:space-between;align-items:end;gap:16px;margin-bottom:16px;padding:20px;border:1px solid var(--line);border-radius:16px;background:#111827}
.hero h1{margin:4px 0 0;color:var(--ink);font-size:38px}.summary{color:var(--muted);font-size:16px}
.summary b{color:var(--manda);margin-right:4px}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.card{background:#111827;border:1px solid var(--line);border-radius:16px;padding:24px}
.card h2{color:var(--ink)}
.manda-card{border-top:4px solid var(--manda)}
.manda-card h2,.manda-card .stats b{color:#4ade80}
.manda-card .bar{background:linear-gradient(90deg,#22c55e,#06b6d4)}
.jonas-card{border-top:4px solid var(--jonas)}
.jonas-card h2,.jonas-card .stats b{color:#fbbf24}
.stats{display:grid;grid-template-columns:repeat(4,1fr);gap:7px}
.stats span{background:#182236;border:1px solid var(--line);border-radius:10px;padding:12px;text-align:center;color:var(--muted);font-size:14px}
.stats b{display:block;color:var(--ink);font-size:22px}
.barrow{display:grid;grid-template-columns:110px 1fr 36px;align-items:center;gap:10px;margin:10px 0;font-size:16px}
.word{overflow:hidden;text-overflow:ellipsis}.track{height:10px;background:#263244;border-radius:99px}
.bar{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#22c55e,#06b6d4)}
.jonas-card .bar{background:linear-gradient(90deg,#f59e0b,#fb7185)}
.barrow b{color:var(--ink);text-align:right}
@media(max-width:800px){.hero,.grid{display:block}.stats{grid-template-columns:repeat(2,1fr)}.summary{margin-top:12px}}
</style>
"""


def render_word_report(name, frequency, rhyme_stats, accent):
    """Build one rapper card with totals and a top-word bar graph."""
    common = frequency.most_common(15)
    total = sum(frequency.values())
    unique = len(frequency)
    ttr = unique / total * 100 if total else 0

    report = [
        f"<article class='card {accent}-card'>",
        f"  <h2>{name}</h2>",
        "  <div class='stats'>",
        f"    <span><b>{total}</b>Total words</span>",
        f"    <span><b>{unique}</b>Unique words</span>",
        f"    <span><b>{ttr:.2f}%</b>TTR</span>",
        f"    <span><b>{rhyme_stats[0]:.2f}%</b>Rhyme density</span>",
        f"    <span><b>{rhyme_stats[1]['A-A-A-A']}</b>A-A-A-A</span>",
        f"    <span><b>{rhyme_stats[1]['A-A-B-B']}</b>A-A-B-B</span>",
        f"    <span><b>{rhyme_stats[1]['A-B-B-A']}</b>A-B-B-A</span>",
        f"    <span><b>{rhyme_stats[1]['A-B-A-B']}</b>A-B-A-B</span>",
        "  </div>",
        "  <h3>Top Words</h3>",
    ]

    if common:
        maximum = common[0][1]
        for word, count in common:
            width = count / maximum * 100
            report.extend([
                '  <div class="barrow">',
                f'    <span class="word">{html.escape(word)}</span>',
                '    <span class="track">',
                f'      <span class="bar" style="width:{width}%"></span>',
                "    </span>",
                f"    <b>{count}</b>",
                "  </div>",
            ])

    report.append("</article>")
    return "\n".join(report)


def create_dashboard(manda_bars, jonas_bars, manda_words,
                     jonas_words, manda_rhymes, jonas_rhymes,
                     output_name="rap_analysis.html", open_browser=True):
    """Save and open the complete HTML dashboard."""
    manda_vocabulary = set(manda_words)
    jonas_vocabulary = set(jonas_words)
    d = sorted(manda_vocabulary & jonas_vocabulary)

    document = "\n".join([
        "<html>",
        "<head>",
        "<meta charset='utf-8'>",
        "<title>Rap Battle NLP</title>",
        CSS,
        "</head>",
        "<body>",
        "<main class='wrap'>",
        "  <header class='hero'>",
        "    <div>",
        "      <span class='eyebrow'>BATTLE ANALYSIS</span>",
        "      <h1>Rap Battle NLP Dashboard</h1>",
        "    </div>",
        "    <div class='summary'>",
        f"      <span><b>{len(manda_bars)}</b> Manda bars</span>",
        f"      <span><b>{len(jonas_bars)}</b> Jonas bars</span>",
        f"      <span><b>{len(d)}</b> d words</span>",
        "    </div>",
        "  </header>",
        "  <div class='grid'>",
        render_word_report(
            "MANDABALIW", manda_words, manda_rhymes, "manda"
        ).replace("\n", "\n    "),
        render_word_report(
            "Jonas", jonas_words, jonas_rhymes, "jonas"
        ).replace("\n", "\n    "),
        "  </div>",
        "</main>",
        "</body>",
        "</html>",
    ])

    output_path = Path(__file__).resolve().with_name(output_name)
    output_path.write_text(document, encoding="utf-8")
    if open_browser:
        webbrowser.open(output_path.resolve().as_uri())
    return output_path
