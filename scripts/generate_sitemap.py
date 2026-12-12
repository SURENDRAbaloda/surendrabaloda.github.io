
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import quote
import xml.etree.ElementTree as ET

BASE_URL = "https://surendrabaloda.github.io"
ROOT = Path(__file__).resolve().parent.parent
ARTICLES = ROOT / "articles"

class RobotsParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.noindex = False

    def handle_starttag(self, tag, attrs):
        if tag.lower() != "meta":
            return

        attrs = dict(attrs)
        name = (attrs.get("name") or "").lower()
        content = (attrs.get("content") or "").lower()
        directives = content.replace(",", " ").split()

        if name in ("robots", "googlebot"):
            if "noindex" in directives or "none" in directives:
                self.noindex = True


def is_indexable(file):
    parser = RobotsParser()
    parser.feed(file.read_text(encoding="utf-8-sig"))
    return not parser.noindex


namespace = "http://www.sitemaps.org/schemas/sitemap/0.9"

ET.register_namespace("", namespace)
sitemap = ET.Element(f"{{{namespace}}}urlset")


def add_url(address):
    entry = ET.SubElement(sitemap, f"{{{namespace}}}url")
    ET.SubElement(entry, f"{{{namespace}}}loc").text = address
    print(f"Included: {address}")


homepage = ROOT / "index.html"

if homepage.exists() and is_indexable(homepage):
    add_url(BASE_URL + "/")


for file in sorted(ARTICLES.rglob("*.html")):
    if not is_indexable(file):
        print(f"Skipped draft: {file.name}")
        continue

    relative_path = file.relative_to(ROOT).as_posix()
    add_url(BASE_URL + "/" + quote(relative_path))


ET.indent(sitemap, space="    ")

ET.ElementTree(sitemap).write(
    ROOT / "sitemap.xml",
    encoding="utf-8",
    xml_declaration=True
)

print(f"Sitemap generated successfully: {len(sitemap)} URLs")
