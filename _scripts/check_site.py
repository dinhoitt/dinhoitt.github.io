"""Verify a production Jekyll build with only Python's standard library."""
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree as ET

root = Path(sys.argv[1] if len(sys.argv) > 1 else "_site")
host = "https://dinhoitt.github.io"
files = {"/" + f.relative_to(root).as_posix() for f in root.rglob("*") if f.is_file()}


def local(url):
    path = unquote(urlsplit(url).path)
    return path + "index.html" if path.endswith("/") else path


class Page(HTMLParser):
    def __init__(self, url):
        super().__init__()
        self.url = url
        self.canonicals = []
        self.alternates = {}
        self.links = set()
        self.check_pagination = False
        self.lang = None
        self.post = False
        self.feed_url = None
        self.feed((root / local(url)[1:]).read_text(encoding="utf-8"))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "meta" and a.get("property") == "og:type":
            self.post = a.get("content") == "article"
        if tag == "footer":
            self.check_pagination = False
        if tag == "div" and a.get("class") == "pagination":
            self.check_pagination = True
        if tag == "link":
            if a.get("rel") == "canonical":
                self.canonicals.append(a["href"])
            elif "hreflang" in a:
                self.alternates[a["hreflang"]] = a["href"]
            elif a.get("type") == "application/rss+xml":
                self.feed_url = a["href"]
        for key in ("href", "src", "poster"):
            target = a.get(key)
            if not target or target.startswith("#"):
                continue
            url = urljoin(self.url, target)
            if urlsplit(url).netloc != urlsplit(host).netloc:
                continue
            path = local(url)
            assert path in files, (self.url, "broken link", target)
            if self.check_pagination and tag == "a":
                assert path.startswith("/en/") == (self.lang == "en"), (self.url, target)
            if tag == "a" and a.get("class") == "post-link":
                self.links.add(path)


def sitemap(path):
    tree = ET.parse(root / path)
    urls = [node.text for node in tree.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    assert urls and len(urls) == len(set(urls)), path
    return urls


robots = (root / "robots.txt").read_text().splitlines()
for name in ("sitemap", "sitemap-ko", "sitemap-en"):
    assert f"Sitemap: {host}/{name}.xml" in robots
assert set(sitemap("sitemap.xml")) == {f"{host}/sitemap-{lang}.xml" for lang in ("ko", "en")}
pages = {}
for lang in ("ko", "en"):
    urls = sitemap(f"sitemap-{lang}.xml")
    dates = [n.text[:10] for n in ET.parse(root / f"sitemap-{lang}.xml").findall(".//{*}lastmod")]
    index = {n.findtext("{*}loc"): n.findtext("{*}lastmod") for n in ET.parse(root / "sitemap.xml").getroot()}
    assert index[f"{host}/sitemap-{lang}.xml"] == max(dates)
    for url in urls:
        assert url.startswith(host + "/") and " " not in url, url
        assert url.startswith(host + "/en/") == (lang == "en"), url
        assert local(url) not in pages, url
        page = Page(url)
        assert page.lang == lang and page.canonicals == [url], url
        assert page.feed_url == host + ("/en/" if lang == "en" else "/") + "feed.xml", url
        pages[local(url)] = page
    print(f"{lang}: {len(urls)} unique canonical URLs")

for page in pages.values():
    if not page.alternates and page.lang == "ko" and "--allow-untranslated" in sys.argv:
        continue
    assert page.alternates.get(page.lang) == page.url, page.url
    for lang in ("ko", "en"):
        target = pages[local(page.alternates[lang])]
        assert target.lang == lang and target.alternates == page.alternates, page.url
    assert page.alternates["x-default"] == page.alternates["en"], page.url

for prefix, lang in [("/", "ko"), ("/en/", "en")]:
    articles = {key for key, page in pages.items() if page.post and page.lang == lang}
    assert articles == pages[prefix + "posts/index.html"].links, (lang, "archive mismatch")
    listings = [page.links for key, page in pages.items()
                if key == prefix + "index.html" or key.startswith(prefix + "posts/page/")]
    assert set.union(*listings) == articles and sum(map(len, listings)) == len(articles), lang
    rss = ET.parse(root / (prefix[1:] + "feed.xml"))
    assert rss.findtext("channel/language") == lang
    items = [local(item.text) for item in rss.findall("channel/item/link")]
    assert len(set(items)) == min(10, len(articles)) and set(items) <= articles, lang
    print(f"{lang}: {len(articles)} articles, {len(listings)} listing pages, {len(items)} RSS items")
