# kennethmensah.com

My personal site. Plain HTML and CSS, built by one Python script and served by
GitHub Pages from the root of `main`.

## Build it

```sh
pip install -r requirements.txt
python build.py                  # writes the pages into this folder
python -m http.server            # then open http://localhost:8000
```

Commit the generated files along with your changes. GitHub Pages serves them as
they are and runs nothing. `python build.py --check` fails if they are out of date.

## Add a post

1. Run `python build.py new "My title"`. This creates one Markdown file in
   `content/posts/`, named with today's date.
2. Fill in the header and write the post below it.

   ```
   ---
   title: My title
   topic: ai-infra
   summary: One sentence, shown in lists, link previews and the feed.
   draft: true
   ---
   ```

   `topic` is one of `ai-infra`, `applied-ai`, `craft` or `how-ai-works`.
3. Delete the `draft` line when it is ready, and run `python build.py`.
4. If the title was on the plan, delete it from `planned` in `src/site.toml`.
5. Commit and push.

The build makes the post's page, and adds it to the writing page, the home page,
the RSS feed and the sitemap. Code blocks are highlighted when you name the
language after the three backticks. Put images in `assets/img/` and link to them
as `/assets/img/name.png`.

For something published elsewhere, add an `external:` line with its full address
and leave the body empty. The existing LinkedIn post is an example.

## Add a photo

Save a portrait as `assets/img/kenneth.jpg` (4:5, about 960 by 1200 pixels) and
run `python build.py`. It appears on the About page. The home page
uses a square one, `assets/img/kenneth-home.jpg`.

## Add a stop to the route on the About page

Stops are listed in `src/pages/about.html`. Each one names a drawing from
`src/diagrams/scenes.html`. The map itself, with one position per stop for wide
and narrow screens, is in `src/diagrams/route.html`.

## Change a project's animated diagram

The captions and the description for screen readers are `steps` and `picture` in
`src/site.toml`. The drawings are in `src/diagrams/explainers.html`, and their
timing is in `assets/explainers.css`.

## Change something else

| What | Where |
|---|---|
| Page text | `src/pages/` |
| Project status, topics, planned posts, contact links | `src/site.toml` |
| Diagrams | `src/diagrams/` |
| Look and feel | `assets/site.css`, then run `python build.py` |
| Adinkra symbols | `src/templates/symbols.html` |
| Kente strip | `tools/art.py` |

Edit those, not the HTML files in the root, which the build overwrites. When a
docflow-rs stage ships, set `done = true` in `src/site.toml`: the status list
updates and the box in the diagram turns from dashed to solid. Then update the
`status` line there, and the sentences in `src/pages/projects/docflow-rs.html` that
describe that stage as a plan.

After changing the CV, or a project's name or description, remake the PDF and
the social preview images:

```sh
pip install playwright pypdf && playwright install chromium
python tools/render.py
```

## Fonts

Instrument Serif and Inter are served from `assets/fonts/` under the SIL Open
Font License. The licence texts are alongside them.
