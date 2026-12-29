# Lingofisy website

Static frontend for [lingofisy.com](https://lingofisy.com), published to GitHub Pages.

```
index.html, styles.css, script.js   the site
affiliate/                          Creator Program page and its application form
team/                               the founders
content/tech/*.md                   Lingofisy Tech articles (the source)
tools/build_tech.py                 renders them into tech/
tech/                               generated, gitignored, built in CI
legal/                              imprint, terms, privacy
404.html, robots.txt, sitemap.xml, llms.txt
```

There is no backend. GitHub Pages can only serve files, so the two things that need a
server, the waitlist and the Creator Program application, are both Tally forms. The
site holds no secret and stores nothing itself.

## Local preview

```bash
python3 tools/build_tech.py     # only needed if /tech/ changed
python3 -m http.server 4173
```

Open http://localhost:4173.

## Lingofisy Tech

Everything else here is hand-written HTML, deliberately. The blog is the exception,
because the index, the RSS feed and the sitemap all have to stay in step with every
article and doing that by hand goes stale within a month.

Write an article as a Markdown file in `content/tech/`. The file name becomes the URL,
so `content/tech/why-we-did-x.md` publishes at `/tech/why-we-did-x/`.

```markdown
---
title: Why we did the thing
description: One sentence. It is the meta description and the card text.
author: rasul          # or fizza, see AUTHORS in tools/build_tech.py
date: 2026-12-28       # YYYY-MM-DD, newest sorts first and leads the index
tag: Engineering       # the pill on the card
---

## A heading

A paragraph.
```

**The date is the publishing calendar.** An article dated in the future is
committed but held out of the build until its day arrives, so you can write and
review a month ahead. The deploy workflow runs on a cron at 07:00 UTC every
Wednesday and Saturday to pick up whatever has come due. Fizza publishes
Wednesday, Rasul publishes Saturday. `python3 tools/build_tech.py --drafts`
previews scheduled articles locally without publishing them.

A `.md` file with no front matter is treated as a note and skipped, which is how
`STYLE.md` sits beside the articles. **Read it before writing one.** It is the
voice guide, and it lists what gets an article killed.

Then run `python3 tools/build_tech.py`. It renders each article, rebuilds
`tech/index.html` and `tech/feed.xml`, and rewrites the block between the
`<!-- tech:start -->` and `<!-- tech:end -->` markers in `sitemap.xml`. The deploy
workflow runs the same command, so pushing the Markdown is enough, because the generated
HTML is gitignored on purpose and never committed.

The supported Markdown subset is listed at the top of the script: headings, lists,
links, bold, italic, inline code, fenced code blocks, blockquotes, images and rules.
There are no tables and no nested lists. Adding an author means adding an entry to
`AUTHORS` with a portrait in `assets/team/`.

Bylines are not decorative: under section 13 UrhG an author keeps the right to be
named, and `legal/imprint.html` carries the responsible person for editorial content
required by section 18(2) MStV. Both need to stay accurate.

## Forms

Both forms live in Tally and are loaded only when a visitor asks for them, so a page
view never contacts tally.so on its own.

| Form | Where | Tally |
| - | - | - |
| Waitlist | hero button on `/`, plus the CTAs in the closing strip | [`M1RAlE`](https://tally.so/r/M1RAlE) |
| Creator Program | `/affiliate/`, behind a "load the form" button | embedded iframe |

The waitlist form asks for an email address and nothing else, plus one optional,
unticked box for occasional updates. It accepts one submission per address and carries
Tally's reCAPTCHA bot check.

`script.js` shares one `loadTally()` loader between the two: it injects
`https://tally.so/widgets/embed.js` at most once, on demand. The waitlist triggers are
real links to the hosted form, so they still work if the widget is blocked or fails.

To point the waitlist at a different form, change `WAITLIST_FORM` in `script.js` and
the three `href`s in `index.html` that carry `data-waitlist-open`.

## Before launch

- Replace the app-store placeholder buttons in `index.html` when the listings are live.
- Update `legal/imprint.html` and `legal/privacy.html` when the UG is registered.
- Review the legal pages with a qualified adviser. Section 20 of the Privacy Policy
  describes the waitlist as it actually works, including that joining does **not**
  send a verification link.
- Set up the mail tool that sends the launch email. Tally holds the addresses and
  exporting them is a manual step. The tool must carry an unsubscribe link, and it
  **must run its own double opt-in over the addresses that ticked "occasional
  updates"** before any update goes out: the Privacy Policy and the form both promise
  that confirmation, and Tally cannot do it on the free plan (email verification is a
  Tally Business feature). Buttondown and MailerLite do double opt-in on free tiers.
  The single launch email itself does not need this, because it is the step people asked for.
