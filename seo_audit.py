"""Simple on-page SEO audit. Usage: python seo_audit.py <URL or HTML file>"""
import sys
import urllib.request
from html.parser import HTMLParser


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ""
        self.description = ""
        self.viewport = False
        self.lang = ""
        self.h1_count = 0
        self.images = 0
        self.missing_alt = 0
        self._in_title = False
        self._svg_depth = 0

    def handle_starttag(self, tag, attrs):
        a = {k: (v or "") for k, v in attrs}
        if tag == "svg":
            self._svg_depth += 1
        elif tag == "html":
            self.lang = a.get("lang", "")
        elif tag == "title" and not self._svg_depth:
            self._in_title = True
        elif tag == "h1":
            self.h1_count += 1
        elif tag == "img":
            self.images += 1
            # alt="" is valid for decorative images, so only a missing alt counts
            if "alt" not in a:
                self.missing_alt += 1
        elif tag == "meta":
            name = a.get("name", "").lower()
            if name == "description":
                self.description = a.get("content", "").strip()
            elif name == "viewport":
                self.viewport = True

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        elif tag == "svg" and self._svg_depth:
            self._svg_depth -= 1

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def audit(html):
    p = PageParser()
    p.feed(html)
    title = " ".join(p.title.split())
    # Length ranges are common guidelines, not Google rules
    return [
        ("Title length (30-60)", 30 <= len(title) <= 60, f"{len(title)} characters"),
        ("Meta description (70-160)", 70 <= len(p.description) <= 160,
         f"{len(p.description)} characters"),
        ("Exactly one H1", p.h1_count == 1, f"{p.h1_count} found"),
        ("Images have alt text", p.missing_alt == 0,
         f"{p.missing_alt} of {p.images} missing"),
        ("Mobile viewport tag", p.viewport, "found" if p.viewport else "missing"),
        ("Page language set", bool(p.lang), p.lang or "missing"),
    ]


def load(source):
    if source.startswith(("http://", "https://")):
        request = urllib.request.Request(source, headers={"User-Agent": "Mozilla/5.0 SEOAudit"})
        with urllib.request.urlopen(request, timeout=20) as response:
            charset = response.headers.get_content_charset() or "utf-8"
            return response.read().decode(charset, errors="replace")
    with open(source, encoding="utf-8", errors="replace") as file:
        return file.read()


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    try:
        html = load(sys.argv[1])
    except (OSError, ValueError, LookupError) as error:
        sys.exit(f"Could not open page: {error}")
    results = audit(html)
    for name, passed, detail in results:
        print(f"{'PASS' if passed else 'FIX '}  {name}: {detail}")
    print(f"\nPassed {sum(r[1] for r in results)} of {len(results)} checks")


if __name__ == "__main__":
    main()
