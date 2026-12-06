#!/usr/bin/env python3
"""Build the Hugo content tree (topic -> page bundle -> images) from the old site.

For every page of https://museumhousesofgoa.com this script:
  1. fetches the old HTML (cached in .cache/old-site/),
  2. finds the images that page uses, in order of appearance,
  3. downloads each image, unmodified and under its old file name, into the
     page's bundle folder; images used on more than one page go to assets/images/,
  4. writes index.md / _index.md with front matter (title, floor, weight, aliases)
     if the file does not exist yet, so hand edits are never overwritten,
  5. writes docs/image-map.csv: old image URL -> new path.

It is safe to re-run: existing images and Markdown files are left alone.
Usage:  python3 scripts/build_tree.py
"""
import csv
import collections
import os
import re
import sys
import time
import urllib.request

SITE = "https://museumhousesofgoa.com/"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, ".cache", "old-site")
CONTENT = os.path.join(ROOT, "content")
SHARED = os.path.join(ROOT, "assets", "images")
UA = "Mozilla/5.0 (site-migration script)"

# Topic sections: folder -> (title, weight)
TOPICS = {
    "houses": ("Houses", 10),
    "history": ("History", 20),
    "architecture-patterns": ("Architecture Patterns", 30),
    "visit": ("Visit", 40),
}

# Floor taxonomy terms: term -> (title, weight, old URL that used to 404)
FLOORS = {
    "first": ("First Floor", 10, "/first-floor-level.html"),
    "second": ("Second Floor", 20, "/second-floor-level.html"),
    "attic": ("Attic Floor", 30, "/attic-floor-level.html"),
}

# Old page -> (topic, new slug, floor, title). Order = order in the old menu,
# which becomes the page weight. topic None = the home page.
PAGES = [
    ("index", None, "", None, "Houses of Goa Museum"),
    # First floor
    ("chronology-of-world-architecture", "history", "chronology-of-world-architecture", "first", "Chronology of World Architecture"),
    ("encounter-with-the-outside-world", "history", "encounter-with-the-outside-world", "first", "Encounter with the Outside World"),
    ("historic-pictorial-records-of-goa", "history", "historic-pictorial-records", "first", "Historic Pictorial Records of Goa"),
    ("glimpses-of-goa", "history", "glimpses-of-goa", "first", "Glimpses of Goa"),
    ("the-deshprabhu-house", "houses", "deshprabhu", "first", "The Deshprabhu House"),
    ("the-godinho-jacques-house", "houses", "godinho-jacques", "first", "The Godinho-Jacques House"),
    ("the-loyola-furtado-house", "houses", "loyola-furtado", "first", "The Loyola-Furtado House"),
    ("the-miranda-house", "houses", "miranda", "first", "The Miranda House"),
    ("the-silva-house", "houses", "silva", "first", "The Silva House"),
    ("the-costa-house", "houses", "costa", "first", "The Costa House"),
    ("the-kelekar-house", "houses", "kelekar", "first", "The Kelekar House"),
    # Second floor
    ("climate-and-architecture", "architecture-patterns", "climate-and-architecture", "second", "Climate and Architecture"),
    ("material-and-construction", "architecture-patterns", "material-and-construction", "second", "Material and Construction"),
    ("china-mosaic-flooring", "architecture-patterns", "china-mosaic-flooring", "second", "China Mosaic Flooring"),
    ("frescoes-and-wall-paintings", "architecture-patterns", "frescoes-and-wall-paintings", "second", "Frescoes and Wall Paintings"),
    ("the-interior", "architecture-patterns", "interior", "second", "The Interior"),
    ("oyster-shell", "architecture-patterns", "oyster-shell", "second", "Oyster Shell Windows"),
    ("railings", "architecture-patterns", "railings", "second", "Railings"),
    ("false-ceiling", "architecture-patterns", "false-ceiling", "second", "False Ceiling"),
    ("columns", "architecture-patterns", "columns", "second", "Columns"),
    ("indo-portuguese-furniture", "architecture-patterns", "indo-portuguese-furniture", "second", "Indo-Portuguese Furniture"),
    ("eaves-board", "architecture-patterns", "eaves-board", "second", "Eaves Board"),
    # Attic floor
    ("goan-houses-early-views", "history", "goan-houses-early-views", "attic", "Goan Houses: Early Views"),
    ("helder-carita", "history", "helder-carita", "attic", "Helder Carita"),
    ("casa-de-sobrado", "architecture-patterns", "casa-de-sobrado", "attic", "Casa de Sobrado"),
    ("the-balcao", "architecture-patterns", "balcao", "attic", "The Balcão"),
    ("houses-and-their-setting", "architecture-patterns", "houses-and-their-setting", "attic", "Houses and Their Setting"),
    ("tulsi-vrindavan-and-crosses", "architecture-patterns", "tulsi-vrindavan-and-crosses", "attic", "Tulsi Vrindavan and Crosses"),
    ("raj-angan", "architecture-patterns", "raj-angan", "attic", "Raj Angan"),
    ("machila", "architecture-patterns", "machila", "attic", "The Machila"),
    # Visit
    ("about", "visit", "about", None, "About the Museum"),
    ("getting-there", "visit", "location", None, "Location"),
    ("comments", "visit", "comments", None, "Visitors' Comments"),
    ("contact", "visit", "contact", None, "Contact"),
]

# Site-wide images referenced only from CSS that should be kept as shared assets.
CSS_IMAGES = []
# Not migrated: leftovers from another site by the same web designer, and the
# CSS-only images sidebar.jpg and logo-light.png, which 404 on the live site.
SKIP = {"images/bling-and-bloom-logo.png", "images/wedding-decor-front.webp",
        "images/sidebar.jpg", "images/logo-light.png"}

IMG_RE = re.compile(
    r'(?:src|href|content)="(?:https?://(?:www\.)?museumhousesofgoa\.com/)?/?(images/[^"?#]+)"')


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def old_html(slug):
    path = os.path.join(CACHE, slug + ".html")
    if not os.path.exists(path):
        os.makedirs(CACHE, exist_ok=True)
        with open(path, "wb") as f:
            f.write(fetch(SITE + slug + ".html"))
        time.sleep(0.2)
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read()


def bundle_dir(topic, slug):
    return CONTENT if topic is None else os.path.join(CONTENT, topic, slug)


def write_once(path, text):
    if os.path.exists(path):
        return False
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return True


def front_matter(**kv):
    lines = ["---"]
    for k, v in kv.items():
        if v is None:
            continue
        if isinstance(v, list):
            v = "[" + ", ".join(f'"{x}"' for x in v) + "]"
        elif isinstance(v, str):
            v = '"' + v.replace('"', '\\"') + '"'
        lines.append(f"{k}: {v}")
    return "\n".join(lines) + "\n---\n"


def main():
    # 1-2. Images per page, in order of appearance.
    used = collections.OrderedDict()
    for old, *_ in PAGES:
        imgs = []
        for m in IMG_RE.finditer(old_html(old)):
            p = m.group(1)
            if p not in imgs and p not in SKIP:
                imgs.append(p)
        used[old] = imgs
    pages_of = collections.defaultdict(list)
    for old, imgs in used.items():
        for p in imgs:
            pages_of[p].append(old)
    shared = {p for p, ps in pages_of.items() if len(ps) > 1} | set(CSS_IMAGES)

    # 3. Download images.
    rows, failed = [], []
    targets = [(p, os.path.join(SHARED, os.path.basename(p)), "(shared)") for p in sorted(shared)]
    for old, topic, slug, floor, title in PAGES:
        for p in used[old]:
            if p not in shared:
                targets.append((p, os.path.join(bundle_dir(topic, slug), os.path.basename(p)), old + ".html"))
    for p, dest, page in targets:
        status = "exists"
        if not os.path.exists(dest):
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            try:
                data = fetch(SITE + p)
                with open(dest, "wb") as f:
                    f.write(data)
                status = "downloaded"
                time.sleep(0.05)
            except Exception as e:  # keep going; report at the end
                status = f"failed: {e}"
                failed.append((p, status))
        rows.append(["/" + p, page, os.path.relpath(dest, ROOT), status])

    # 4. Markdown files.
    for name, (title, weight) in TOPICS.items():
        write_once(os.path.join(CONTENT, name, "_index.md"), front_matter(title=title, weight=weight))
    for term, (title, weight, alias) in FLOORS.items():
        write_once(os.path.join(CONTENT, "floor", term, "_index.md"),
                   front_matter(title=title, weight=weight, aliases=[alias]))
    write_once(os.path.join(CONTENT, "floor", "_index.md"), front_matter(title="By Floor"))
    for i, (old, topic, slug, floor, title) in enumerate(PAGES):
        if topic is None:
            write_once(os.path.join(CONTENT, "_index.md"), front_matter(title=title))
            continue
        write_once(os.path.join(bundle_dir(topic, slug), "index.md"),
                   front_matter(title=title, floor=[floor] if floor else None,
                                weight=i * 10, aliases=[f"/{old}.html"]))

    # 5. Mapping file.
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    with open(os.path.join(ROOT, "docs", "image-map.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["old_url", "old_page", "new_path", "status"])
        w.writerows(sorted(rows, key=lambda r: r[2]))

    n = collections.Counter(r[3].split(":")[0] for r in rows)
    print(f"{len(PAGES)} pages, {len(rows)} images ({len(shared)} shared): {dict(n)}")
    for p, s in failed:
        print("  FAILED", p, s, file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
