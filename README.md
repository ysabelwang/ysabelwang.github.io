# ysabelwang.com

The source for my personal academic website, live at [ysabelwang.com](https://ysabelwang.com).

I'm Ysabel Wang, a fourth-year PhD candidate in Physical Oceanography in the MIT-WHOI Joint Program. The site covers my research, publications, datasets and conference presentations.

## What's where

| Path | Contents |
| --- | --- |
| `index.html` | Home page: About, News, Research, Publications, Presentations, Contact |
| `research/` | One page per research project |
| `conferences/` | One page per conference |
| `pages/` | Other standalone pages (About me) |
| `redirects/` | Old addresses that now forward to a section of the home page |
| `files/` | CV and poster PDFs, plus the background-graphic script and the page that shows it |
| `images/` | Photos, logos, figures and the background graphic |
| `assets/` | Stylesheet and icon font |
| `_includes/`, `_layouts/` | Page templates: head, menu, footer, scripts |
| `_config.yml` | Site title, contact links and menu |
| `CNAME` | Custom domain; don't delete |

Each page sets its own web address with `permalink` at the top of the file, so moving a page to another folder doesn't change its link.

## Adding a conference

1. Copy a file in `conferences/` and name it `<code><year>.md`, for example `osm2026.md`.
2. Update the `permalink`, `title` and `subtitle` at the top, then the content below.
3. Put the poster PDF in `files/`.
4. Add a card to the Presentations section of `index.html`.

## Previewing locally

```sh
gem install github-pages kramdown-math-katex webrick
jekyll serve
```

Then open http://localhost:4000. This needs [Ruby](https://www.ruby-lang.org/) installed.

Pushing to `main` publishes the site through GitHub Pages.

## Credits

This website was originally cloned from [Xuankai Wang](https://starryious.github.io/KamdenWang2003.github.io/), and then modified with [Claude](https://claude.ai).

Original template © 2023 Xuankai Wang, published with [GitHub Pages](https://pages.github.com/), powered by [Jekyll](https://jekyllrb.com/), and based on the [Minimal Mistakes](https://mademistakes.com/) theme (MIT License, see [`LICENSE`](LICENSE)).
