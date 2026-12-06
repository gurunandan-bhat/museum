# Step 5 — Content migration: review list

The text of all 35 pages is now in Markdown (`index.md` in each page bundle), converted by
`scripts/migrate_content.py`. The text is exactly as on the old site. The rendered word count
matches the old page on 34 of 35 pages; the home page differs only because its template adds
the topic list. Every image in every bundle appears in its page's text.

## 1. Captions fused into the text (19 places, all on house pages)

On the old site, a short label ("Bedroom", "Entrance Door") ran straight into the next sentence
with no space, probably a caption whose layout broke: "InteriorSeveral hard looks around…".
The migration keeps this as it is. A suggested fix is to make each label a subheading:

```markdown
### Interior

Several hard looks around…
```

| Page | Line | Fused label | Text continues |
|------|-----:|-------------|----------------|
| [costa](../content/houses/costa/index.md#L18) | 18 | `Falseceiling` | Here… |
| [costa](../content/houses/costa/index.md#L32) | 32 | `Bedroom` | One… |
| [deshprabhu](../content/houses/deshprabhu/index.md#L17) | 17 | `Guest House` | "This… |
| [deshprabhu](../content/houses/deshprabhu/index.md#L27) | 27 | `Telephone` | If… |
| [godinho-jacques](../content/houses/godinho-jacques/index.md#L26) | 26 | `Front Door` | Squashed… |
| [godinho-jacques](../content/houses/godinho-jacques/index.md#L38) | 38 | `Ballroom` | Grand… |
| [godinho-jacques](../content/houses/godinho-jacques/index.md#L42) | 42 | `Mirror holded by hand shaped holders` | Two… |
| [godinho-jacques](../content/houses/godinho-jacques/index.md#L48) | 48 | `Bedroom` | Today… |
| [loyola-furtado](../content/houses/loyola-furtado/index.md#L12) | 12 | `Entrance Porch` | Picture… |
| [loyola-furtado](../content/houses/loyola-furtado/index.md#L16) | 16 | `Reception Room` | You… |
| [loyola-furtado](../content/houses/loyola-furtado/index.md#L27) | 27 | `Ballroom` | The… |
| [miranda](../content/houses/miranda/index.md#L14) | 14 | `Entrance Door` | "Just… |
| [miranda](../content/houses/miranda/index.md#L26) | 26 | `Interior` | "Sometimes… |
| [miranda](../content/houses/miranda/index.md#L39) | 39 | `Courtyard` | "My… |
| [miranda](../content/houses/miranda/index.md#L45) | 45 | `Machila` | "Mario… |
| [silva](../content/houses/silva/index.md#L10) | 10 | `Entrance Door` | "We… |
| [silva](../content/houses/silva/index.md#L24) | 24 | `Interior` | Several… |
| [silva](../content/houses/silva/index.md#L28) | 28 | `Reception Hall` | Why… |
| [silva](../content/houses/silva/index.md#L36) | 36 | `Bedroom` | Does… |

## 2. Other things noticed (not changed)

- **Home page.** The old `<h1>` "Houses of Goa" was dropped, because page titles now come from
  front matter. The `## Museum` that followed it is left as the first heading.
- **Typos and spacing** are kept, for example "is,we", "diatance", "Panjim city.One",
  "Falseceiling" and "holded". Fixing them is a separate, optional editing pass.
- **Image alt text** is often generic (every Silva House image is "Silva House"). It should be
  improved when images get descriptive names.
- **Image captions.** Where the old site gave an image a `title`, it is now a caption
  (`![alt](file "caption")`). This is used heavily on Chronology of World Architecture.
- **Contact details and opening hours** (`visit/contact`) are copied as they are. Check that
  they are still current before launch.
