---
title: This blog has no CMS, and the build is 450 lines of Python
description: We publish twice a week from a static site with no database, no npm and no admin panel. The whole publishing system is one script in the standard library, and I want to show you why that was the right size.
author: rasul
date: 2027-01-09
tag: Engineering
---

Every time somebody decides to add a blog to a product site, the same conversation happens in the same order. WordPress is too heavy. Ghost costs money every month. Contentful means another vendor. Astro or Next is probably the sensible answer, so you install four hundred megabytes of dependencies on a Tuesday, and three weeks later you're reading a stack trace from a package you've never heard of that something you do use depends on.

We needed somewhere to publish two articles a week. I want to show you what we actually built, because the answer turned out to be much smaller than I expected, and the reasoning transfers.

## What the site already was

Everything on `lingofisy.com` is hand-written HTML. One stylesheet, one script, no build step at all. You can open the repository, read `index.html`, and that is precisely what the browser receives. GitHub Pages serves it from a workflow that copies files with `rsync`.

I like this considerably more than I expected to when we started. There's no point anywhere in the process where the thing I wrote and the thing that ships are different artefacts, which means that when something looks wrong in the browser, the element I'm inspecting in devtools is literally the element I go and edit.

So the question was not "which blog framework". It was "what is the smallest change to this that survives a hundred articles".

## Where hand-writing actually breaks

Not where people usually say.

Writing an article as HTML is mildly annoying and entirely survivable. I could do that for a year without complaining.

What doesn't survive is everything *around* the article: the index listing every post newest-first, the RSS feed, the sitemap entries, the reading time, the byline, the related links at the bottom. Every one of those has to be updated by hand on every publish, every one is a small step that's easy to skip when you're in a hurry, and the failure mode is completely silent, nobody has ever noticed a missing sitemap entry, you just quietly get less traffic than you should have, forever.

That is the entire justification for a build step. Not the article. The bookkeeping around the article.

## The whole thing

```
content/tech/*.md      the articles, committed
tools/build_tech.py    the generator, standard library only
tech/                  output, gitignored, built in CI
```

The script reads Markdown files with front matter, renders them, and writes out the article pages along with the index, the feed and the sitemap block. It has no dependencies. Not "few dependencies". None at all: the entire import list is `html`, `re`, `sys`, `datetime` and `pathlib`, every one of which has shipped with Python since before I started using it.

That was a deliberate choice and the one I was least sure about, because it meant writing a small Markdown renderer instead of installing one. Here is the inline formatter, which is the fiddliest part:

```python
def inline(text: str) -> str:
    spans: list[str] = []

    def stash(m):
        spans.append(html.escape(m.group(1)))
        return f"\x00{len(spans) - 1}\x00"

    text = INLINE_CODE.sub(stash, text)
    text = html.escape(text, quote=False)
    text = LINK.sub(_link, text)
    text = BOLD.sub(r"<strong>\1</strong>", text)
    ...
```

Code spans are lifted out and replaced with placeholders before anything else runs, so an asterisk inside backticks is never read as italics. That bug is the reason naive Markdown renderers mangle code, and it costs four lines to avoid.

The supported subset covers headings, paragraphs, bold and italic, inline code, links, images, fenced code blocks, lists, blockquotes and rules. No tables. No nested lists. I wrote the limitations down in the script itself rather than in a wiki nobody opens, specifically so that future me discovers them by reading rather than by debugging.

## "Just install a Markdown library"

I thought about it for a while, so here is the honest comparison rather than a slogan.

A real Markdown library is better than mine at Markdown. It handles edge cases I have not thought of, it is tested by thousands of people, and it would have saved me an evening.

What it costs is a package manager in the deploy path. Our workflow currently runs `python3 tools/build_tech.py` and that is the entire build step. Adding a single dependency means adding `pip install`, which means pinning a version, which means having something to keep updated, which means that the day this blog eventually fails to deploy will be a day spent on packaging rather than a day spent writing.

For a project with a team and a real content pipeline, take the library. For two people publishing twice a week from a repository that has survived two years with zero dependencies, the trade goes the other way. The thing I am optimising is not rendering quality. It is the number of ways this can break while I am busy with the actual product.

## The part I am pleased with

The date in the front matter is the publishing schedule.

```python
drafts = "--drafts" in sys.argv
today = datetime.now(timezone.utc).date()
posts = everything if drafts else [p for p in everything if p["date"].date() <= today]
```

An article dated in the future gets written, reviewed, committed and pushed to the public repository like anything else, and then simply doesn't appear on the site until its day arrives. Then the deploy workflow runs on a cron twice a week:

```yaml
schedule:
  - cron: '0 7 * * 3'
  - cron: '0 7 * * 6'
```

Wednesday and Saturday at 07:00 UTC, the site rebuilds and whatever has come due appears on its own. Nobody has to push on publication day. I can write four articles on a Sunday, date them across the month, and forget about them.

That is a content calendar, a scheduling system and a draft workflow, and it is nine lines of Python and five lines of YAML. There is a version of this problem where you buy a product to do that.

## What I would not do again

Two things.

The generated HTML is gitignored, which means a fresh clone has no `/tech/` until you run the script. That is correct in principle and mildly annoying in practice, because it is one more thing to explain to anyone who touches this repository. I still think it beats committing build output and reviewing diffs of generated files.

And I wrote the whole script before the first article existed, which is the usual mistake. Two of the features I built carefully have not been used once. The table-of-contents generator only triggers above three headings, and I have no idea whether that threshold is right, because I chose it before I had written anything to test it against.

Build the smallest thing that publishes one article. The rest will tell you what it wants to be.
