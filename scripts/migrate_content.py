#!/usr/bin/env python3
"""Convert the text of each old page into Markdown, in its page bundle's index.md.

Reads the old HTML cached by scripts/build_tree.py (.cache/old-site/) and the
PAGES table from that script. For each page it takes the content area (from
the page-content-scroll div up to the "(c) ... All rights reserved" footer),
drops site chrome (logo, page <h1>, lightboxes), and writes Markdown:

  paragraphs, ## headings, **bold**, *italic*, hard line breaks (\\)
  images        ![alt](file.webp "title"); a row of images = one paragraph
  slideshows    {{< slideshow >}} ... {{< /slideshow >}}
  YouTube       {{< youtube ID >}}   (built into Hugo)
  Google Maps   {{< map src="..." >}}

The text is kept exactly as on the old site: nothing is corrected or reworded.
A page whose body already has content is skipped, so hand edits are safe;
pass --force to overwrite every body. Front matter is never touched.
Usage:  python3 scripts/migrate_content.py [--force]
"""
import html.parser
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_tree import PAGES, CACHE, bundle_dir, CONTENT  # noqa: E402

SKIP_IMAGES = {"house-of-goa-logo-main.png"}  # the logo on top of every page
MD_SPECIAL = re.compile(r"([\\`*_\[\]<>])")


def esc(text):
    return MD_SPECIAL.sub(r"\\\1", text)


def region(h):
    start = h.find("page-content-scroll")
    end = h.rfind("All rights reserved")
    end = h.rfind("&#169;", start, end)  # start of the (c) paragraph
    end = h.rfind("<p", start, end)
    return h[h.find(">", start) + 1:end]


class ToMarkdown(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks = []        # finished Markdown blocks
        self.cur = None         # inline tokens of the open paragraph/heading
        self.prefix = ""        # "## " for headings
        self.skip = 0           # >0 while inside an element whose text is dropped
        self.marks = []         # (token index, marker) for ** * and links
        self.divs = []          # stack of div kinds: "row" or ""
        self.group = None       # images collected for a row
        self.carousel = None    # images collected for a slideshow

    # -- helpers -------------------------------------------------------------
    def open_block(self, prefix=""):
        self.close_block()
        self.cur, self.prefix, self.marks = [], prefix, []

    def close_block(self):
        if self.cur is None:
            return
        text = "".join(self.cur)
        text = re.sub(r"[ \t]+", " ", text)
        text = re.sub(r" *\\\n *", "\\\n", text)       # tidy hard breaks
        text = re.sub(r"(\\\n)+", "\\\n", text)
        text = re.sub(r"^(\\\n|\s)+|(\\\n|\s)+$", "", text)
        if text:
            # Text that looks like a list or heading marker at the start of any
            # line (also after a hard break) must stay text.
            text = re.sub(r"(?m)^(\d+)([.)]) ", r"\1\\\2 ", text)
            text = re.sub(r"(?m)^([#>+=-]) ", r"\\\1 ", text) if not self.prefix else text
            self.blocks.append(self.prefix + text)
        self.cur = None

    def image(self, attrs):
        a = dict(attrs)
        src = os.path.basename(a.get("src", ""))
        if not src or src in SKIP_IMAGES:
            return
        alt = (a.get("alt") or "").strip()
        title = (a.get("title") or "").strip()
        t = f' "{title.replace(chr(34), chr(39))}"' if title else ""
        md = f"![{esc(alt)}]({src}{t})"
        if self.carousel is not None:
            self.carousel.append(md)
        elif self.group is not None:
            self.group.append(md)
        else:
            had = self.cur is not None and "".join(self.cur).strip()
            prefix = self.prefix
            self.close_block()
            self.blocks.append(md)
            if had is not None:
                self.open_block(prefix)   # keep collecting the paragraph's text

    # -- parser callbacks ----------------------------------------------------
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "div":
            kind = "row" if re.search(r"\brow\b", a.get("class") or "") else ""
            self.divs.append(kind)
            if kind == "row" and self.group is None:
                self.close_block()
                self.group = []
        elif tag in ("p",):
            self.open_block()
        elif re.fullmatch(r"h[1-6]", tag):
            if tag == "h1":          # the page title lives in front matter
                self.close_block()
                self.skip += 1
            else:
                self.open_block("#" * int(tag[1]) + " ")
        elif tag == "br":
            if self.cur is not None:
                self.cur.append("\\\n")
        elif tag in ("strong", "b", "em", "i"):
            if self.cur is not None:
                self.marks.append((len(self.cur), "**" if tag in ("strong", "b") else "*"))
        elif tag == "a":
            if self.cur is not None:
                self.marks.append((len(self.cur), "a:" + (a.get("href") or "")))
        elif tag in ("amp-img", "img"):
            self.image(attrs)
        elif tag == "amp-carousel":
            self.close_block()
            self.carousel = []
        elif tag == "amp-youtube":
            self.close_block()
            self.blocks.append("{{< youtube %s >}}" % a.get("data-videoid", ""))
        elif tag == "iframe":
            self.close_block()
            self.blocks.append('{{< map src="%s" >}}' % a.get("src", ""))
        elif tag in ("amp-image-lightbox", "script", "style"):
            self.skip += 1

    def handle_endtag(self, tag):
        if tag == "div":
            kind = self.divs.pop() if self.divs else ""
            if kind == "row" and "row" not in self.divs and self.group is not None:
                if self.group:
                    self.blocks.append("\n".join(self.group))
                self.group = None
        elif tag == "p" or re.fullmatch(r"h[2-6]", tag):
            self.close_block()
        elif tag == "h1" or tag in ("amp-image-lightbox", "script", "style"):
            self.skip = max(0, self.skip - 1)
        elif tag in ("strong", "b", "em", "i", "a") and self.cur is not None and self.marks:
            i, mark = self.marks.pop()
            inner = "".join(self.cur[i:])
            core = inner.strip()
            lead = inner[:len(inner) - len(inner.lstrip())]
            trail = inner[len(inner.rstrip()):]
            if not core:
                wrapped = inner
            elif mark.startswith("a:"):
                wrapped = f"{lead}[{core}]({mark[2:]}){trail}"
            else:
                wrapped = f"{lead}{mark}{core}{mark}{trail}"
            self.cur[i:] = [wrapped]
        elif tag == "amp-carousel" and self.carousel is not None:
            self.blocks.append("{{< slideshow >}}\n" + "\n".join(self.carousel) + "\n{{< /slideshow >}}")
            self.carousel = None

    def handle_data(self, data):
        if self.skip or self.carousel is not None:
            return
        if self.cur is None:
            if not data.strip():
                return
            self.open_block()      # bare text outside a <p>
        self.cur.append(esc(re.sub(r"\s+", " ", data)))

    def markdown(self):
        self.close_block()
        return "\n\n".join(self.blocks) + "\n"


def split_front_matter(text):
    m = re.match(r"(---\n.*?\n---\n)(.*)", text, re.S)
    return (m.group(1), m.group(2)) if m else ("", text)


def main():
    force = "--force" in sys.argv
    written = skipped = 0
    for old, topic, slug, floor, title in PAGES:
        with open(os.path.join(CACHE, old + ".html"), encoding="utf-8") as f:
            h = f.read()
        p = ToMarkdown()
        p.feed(region(h))
        body = p.markdown()
        path = os.path.join(CONTENT, "_index.md") if topic is None else os.path.join(bundle_dir(topic, slug), "index.md")
        with open(path, encoding="utf-8") as f:
            fm, existing = split_front_matter(f.read())
        if existing.strip() and not force:
            skipped += 1
            continue
        with open(path, "w", encoding="utf-8") as f:
            f.write(fm + "\n" + body)
        written += 1
    print(f"{written} pages written, {skipped} skipped (body already present)")


if __name__ == "__main__":
    main()
