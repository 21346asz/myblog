"""Optional refresh after building Hugo. Requires fonttools and brotli."""
from pathlib import Path
from io import BytesIO
import html, re, sys
from fontTools import subset
from fontTools.merge import Merger
from fontTools.ttLib import TTFont

site = Path(sys.argv[1])
base = Path("static/fonts/wenkai")
css = Path("assets/css/wenkai.css").read_text("utf8")


def visible(path):
    s = re.sub(r"<(script|style)\b.*?</\1>", "", path.read_text("utf8"), flags=re.S)
    return set(map(ord, html.unescape(re.sub("<[^>]+>", "", s))))


home = visible(site / "index.html")
pages = set().union(*(visible(p) for p in site.rglob("*.html")))
assert len(pages) > len(home) > 50
sources = {}
for name, ranges in re.findall(r"url\('([^']+)'\).*?unicode-range:([^;}]+)", css):
    path = base / "files" / Path(name).name
    with TTFont(path) as font:
        cmap = font.getBestCmap()
        for a, b in re.findall(r"U\+([0-9A-F]+)(?:-([0-9A-F]+))?", ranges, re.I):
            for cp in range(int(a, 16), int(b or a, 16) + 1):
                if cp in pages and cp in cmap:
                    sources[cp] = path


def build(name, chars):
    parts = []
    for path in sorted({sources[c] for c in chars}):
        font = TTFont(path)
        font.flavor = None
        sub = subset.Subsetter()
        sub.populate(unicodes={c for c in chars if sources[c] == path})
        sub.subset(font)
        stream = BytesIO()
        font.save(stream)
        stream.seek(0)
        parts.append(stream)
    result = Merger().merge(parts)
    assert set(result.getBestCmap()) == chars
    result.flavor = "woff2"
    result.save(Path("assets/fonts/wenkai") / (name + ".woff2"))
    print(name, len(chars))
    return ("@font-face{font-family:'WenKai CJK';font-display:swap;font-weight:400;"
            "src:url('../fonts/wenkai/" + name + ".woff2') format('woff2');unicode-range:"
            + ",".join(f"U+{x:X}" for x in sorted(chars)) + "}")


rules = [build("home", home & sources.keys()), build("posts", sources.keys() - home)]
Path("assets/css/wenkai-core.css").write_text("\n".join(rules) + "\n", encoding="utf8")
