"""Copy a finished guide into the site, or refresh one that is already here.

Usage, from the project's folder: python tools/add_guide.py kr-part2 path/to/the/finished/index.html
The guide needs an entry in tools/guides.json first. Its img/ and media/ folders are copied from beside the finished page, or
from another folder when you add its path at the end.
What changes on the way in: link preview tags, fonts served from this site, a link back to the front page, and links
between guides. Style comments and leftovers of the place the page was made in are taken out. Nothing on the site is
replaced until the new version is complete. Never edit the copy by hand, because the next run replaces it.
"""
import html
import json
import re
import shutil
import sys
import tempfile
import urllib.request
from pathlib import Path

import preview

SITE = preview.SITE
OLD_LINKS = preview.PROJECT / "docs" / "old-links.json"  # not in the repository: {"address": "where the guide used to be"}
OWN_FOLDERS = {"assets", "fonts", "img"}
LIVE = "https://shotgun175.github.io/LostArk-Recaps/"
BROWSER = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"}
FONT_LINK = re.compile(r'<link rel="stylesheet" href="(https://fonts\.googleapis\.com/[^"]+)">')
EDGE = "16px,50% - 544px"  # where the text starts in a guide with the usual 1120px layout
HOME = """<style>.home{display:flex;align-items:center;gap:10px;min-height:44px;padding:0 max(EDGE,env(safe-area-inset-left,0px));background:#17153a;color:#fff;font-size:15px;font-weight:600;text-decoration:none}
.home:hover{text-decoration:underline}.home:focus-visible{outline:3px solid #ffd27a;outline-offset:-3px}.home img{width:20px;height:20px;margin-left:-4px}</style>
<a class="home" href="../"><img src="../assets/icon.svg" width="20" height="20" alt="">All Lost Ark Recaps</a>
"""

# The lines around a page that was saved without them.
OPENING = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<style>:root{color-scheme:light;box-sizing:border-box;padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}html{scroll-padding-top:env(safe-area-inset-top,0px)}body{margin:0;padding:0;font:14px -apple-system,BlinkMacSystemFont,sans-serif;background:#fff;color:#000}img{max-width:100%}[hidden]:not([hidden=until-found i]){display:none!important}</style>
"""


def fetch(url: str) -> bytes:
    """Download a file."""
    return urllib.request.urlopen(urllib.request.Request(url, headers=BROWSER), timeout=30).read()


def in_range(ranges: str, chars: set[int]) -> bool:
    """True if any of the characters is in a CSS unicode-range."""
    for part in ranges.replace("U+", "").split(","):
        low, _, high = part.strip().partition("-")
        if any(int(low, 16) <= c <= int(high or low, 16) for c in chars):
            return True
    return False


def local_fonts(url: str, page: str) -> str:
    """The @font-face rules for a Google Fonts address, with the files this page needs saved in fonts/."""
    chars, rules = set(map(ord, html.unescape(page))), []
    chars |= {int(code, 16) for code in re.findall(r"\\u?([0-9a-fA-F]{4,6})", page)}  # symbols written as codes in styles and scripts
    for subset, rule in re.findall(r"(?:/\* (\S+) \*/\s*)?(@font-face \{.*?\})", fetch(html.unescape(url)).decode(), re.S):
        if not in_range(re.search(r"unicode-range: ([^;]+)", rule)[1], chars):
            continue
        source = re.search(r"url\(([^)]+)\)", rule)[1]
        subset = subset or source.split(".")[-2]  # Korean comes in numbered pieces without a name
        family, style, weight = (re.search(rf"{k}: '?([^;']+)", rule)[1] for k in ("font-family", "font-style", "font-weight"))
        parts = [family.lower().replace(" ", "-"), weight.replace(" ", "-")]
        parts += ["italic"] * (style == "italic") + [subset] * (subset != "latin")
        file = SITE / "fonts" / f"{'-'.join(parts)}.woff2"
        if not file.exists():
            file.write_bytes(fetch(source))
        rules.append(re.sub(r"\s+", " ", rule.replace(source, f"../fonts/{file.name}")))
    return "<style>" + "\n".join(rules) + "</style>"


def head(guide: dict) -> str:
    """The description, address, icon and link preview tags."""
    title, words, url = html.escape(guide["title"]), html.escape(guide["description"]), f"{LIVE}{guide['address']}/"
    return f"""<meta name="description" content="{words}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article">
<meta property="og:site_name" content="Lost Ark Recaps">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{words}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{url}preview.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{title}, over Lost Ark art">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="../assets/icon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="../assets/favicon-32.png">
<link rel="apple-touch-icon" href="../assets/apple-touch-icon.png">
"""


def wrap(page: str) -> str:
    """A complete document from a page that starts at its <title>."""
    page, found = re.subn(r"</style>\s*(?=<(?!style|link|meta))", "</style>\n</head>\n<body>\n", page, count=1)
    if not found:
        sys.exit("The page has no <style> before its content, so there is no telling where its content starts.")
    return f"{OPENING}{page.rstrip()}\n</body></html>\n"


def convert(page: str, guide: dict) -> str:
    """The site's version of a finished guide page."""
    if page.startswith("<title>"):
        page = wrap(page)
    if not page.startswith("<!DOCTYPE html>") or page.count("</title>\n") != 1:
        sys.exit("The page needs to start with <!DOCTYPE html> or <title>, and have one <title> on its own line.")
    page = re.sub(r'<meta name="(?:\w+:(?:search|viewport-fit-sides)|description)"[^>]*>\n?', "", page)
    page = re.sub(r'<script type="module">const h=self\.\w+\?\.hot.*?</script>\n?', "", page, flags=re.S)
    page = re.sub(r"<style>.*?</style>", lambda m: re.sub(r"[ \t]*/\*.*?\*/\n?", "", m[0], flags=re.S), page, flags=re.S)
    page = page.replace("</title>\n", "</title>\n" + head(guide), 1)
    page = re.sub(r'<link rel="preconnect" href="https://fonts\.[^>]*>\n?', "", page)
    page = FONT_LINK.sub(lambda m: local_fonts(m[1], page), page)
    page, bodies = re.subn(r"(<body[^>]*>\n?)", lambda m: m[1] + HOME.replace("EDGE", guide.get("edge", EDGE)), page, count=1)
    if not bodies or "fonts.googleapis.com" in page:
        sys.exit("The page has no <body>, or loads fonts in a way this script does not know.")
    return page


def relink(guides: list[dict]) -> None:
    """Point links to a guide's old address at its folder, on the front page and in every guide."""
    moved = json.loads(OLD_LINKS.read_text(encoding="utf-8")) if OLD_LINKS.exists() else {}
    for file, up in [(SITE / "index.html", ""), *((SITE / g["address"] / "index.html", "../") for g in guides)]:
        if not file.exists():
            continue
        old = new = file.read_text(encoding="utf-8")
        for address, link in moved.items():
            if (SITE / address / "index.html").exists():
                new = new.replace(f'"{link}"', f'"{up}{address}/"')
        if new != old:
            file.write_text(new, encoding="utf-8", newline="\n")
            print("links updated in", file.relative_to(SITE))


def missing(folder: Path) -> list[str]:
    """Pictures and clips the page names that are not in its folder."""
    page = (folder / "index.html").read_text(encoding="utf-8")
    return sorted(f for f in set(re.findall(r"""["'(,\s]((?:img|media)/[\w./-]+\.\w+)""", page)) if not (folder / f).exists())


def main(address: str, source: Path, files: Path) -> None:
    """Copy the guide in, then update links and make its preview picture."""
    guides = json.loads(preview.GUIDES.read_text(encoding="utf-8"))
    guide = next((g for g in guides if g["address"] == address), None)
    if guide is None:
        sys.exit(f"Add {address} to tools/guides.json first.")
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", address) or address in OWN_FOLDERS:
        sys.exit(f"An address is lowercase letters, numbers and hyphens, and not one of: {', '.join(sorted(OWN_FOLDERS))}.")
    if any(p.resolve().is_relative_to(SITE) for p in (source, files)):
        sys.exit("Use the finished page where it was made, not a copy inside the site.")
    page, folder = convert(source.read_text(encoding="utf-8"), guide), SITE / address
    with tempfile.TemporaryDirectory() as tmp:
        new = Path(tmp)
        for name in ("img", "media"):
            if (files / name).is_dir():
                shutil.copytree(files / name, new / name)
        (new / "index.html").write_text(page, encoding="utf-8", newline="\n")
        if lost := missing(new):
            sys.exit(f"Nothing was changed. Missing files: {', '.join(lost)}")
        for name in ("img", "media"):
            if (folder / name).exists():
                shutil.rmtree(folder / name)
        shutil.copytree(new, folder, dirs_exist_ok=True)
    relink(guides)
    preview.make(address)
    print(address, "is in the site:", sum(f.is_file() for f in folder.rglob("*")), "files")


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    main(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]) if len(sys.argv) == 4 else Path(sys.argv[2]).parent)
