---
title: Your typeface is probably the heaviest thing on the page
description: A landing page with no images and no framework can still sit there showing nothing for three seconds, because the browser is waiting on fonts before it will draw a single word.
author: rasul
date: 2026-12-26
tag: Engineering
---

Open a site on bad wifi. A train, a lift, a hotel whose marketing mentions "high-speed internet".

The layout arrives. Boxes in the right places, colours right, images loading, everything structurally present.

And all the text is gone.

You're looking at a page that has essentially finished loading except for the part you came for. Then a second or two later the words appear in a rush, the layout shifts a few pixels as they land, and you start reading.

That's a font problem. It's almost always self-inflicted, and it's one of the few performance issues where the fix takes an afternoon and the benefit lands squarely on the people having the worst time.

## Why is the text invisible rather than, say, ugly?

Because a browser asked to use a web font will wait for it, and the waiting has a name.

The spec calls it the block period. The browser knows the text is meant to be set in your typeface, your typeface is still coming down the wire, and rather than draw the wrong thing it draws nothing at all. Chrome blocks for roughly three seconds before giving up and falling back.

So the worse somebody's connection is, the longer your page shows them a blank rectangle. That is worth reading twice, because it means the failure is concentrated entirely on the people least equipped to absorb it.

## Four weights is four files

This is the arithmetic that catches people out.

A typeface isn't a download, it's several. If the design uses regular, medium, semibold and bold, that's four files. Add italics and you're at eight. Each is a separate request, and collectively they routinely outweigh every image on the page put together.

Which produces the slightly absurd situation where a landing page with no photography, no video, no framework and no analytics is still dominated, in bytes and more importantly in waiting, by the letters.

## What I do instead

Four things. The first one does most of the work.

A variable font replaces the whole family. One file carries a weight axis, so everything from light to black comes out of a single request:

```css
@font-face {
  font-family: Figtree;
  src: url('./assets/fonts/Figtree-Variable.woff2') format('woff2');
  font-style: normal;
  font-weight: 300 900;
  font-display: swap;
}
```

`font-weight: 300 900` is the whole trick. One file, every weight in that range, and the design can use as many of them as it likes at no additional cost. Which, incidentally, changes how you design, because once weights are free you stop rationing them.

`font-display: swap` is the line that removes the blank rectangle entirely. The browser renders immediately in a fallback and swaps when the real font lands. Yes, the text reflows. Reflow is mildly ugly and I'll take mildly ugly over nothing at all, every single time, without needing to think about it.

Self-host the file. A font from a third-party CDN costs you a DNS lookup, a TLS handshake and a connection to a host you don't control before a single byte of font arrives, and the one thing that used to justify all that, a shared cache across every site using the same font, stopped working years ago when browsers partitioned their caches to close a tracking hole. You're paying the full privacy and latency bill for a benefit that no longer exists.

Then preload the one that matters:

```html
<link rel="preload" href="assets/fonts/Figtree-Variable.woff2"
      as="font" type="font/woff2" crossorigin>
```

Without this the browser doesn't even discover the font until it has downloaded and parsed the CSS that mentions it, which is late. Preload jumps the queue.

And `crossorigin` is not optional, even when the file is on your own domain, because fonts are fetched in anonymous mode and leaving it off makes the browser download the thing twice. I have watched a genuinely good engineer lose most of a Thursday to that.

## One font, not four

Preload exactly one file: the one that sets the first thing somebody reads.

Preloading everything is identical to preloading nothing. You've told the browser that four resources are equally urgent, it has a finite amount of bandwidth to hand out, and now it's allocating that bandwidth across four things instead of putting it behind the one you actually needed first. Nobody reads your bold text before your body text.

## The option I didn't take

System fonts cost nothing at all, render instantly, never flash, never reflow, and on current operating systems they genuinely look good. For documentation, internal tools, anything where the typeface isn't doing identity work, it's often just the right answer and choosing it isn't a compromise.

I didn't choose it here, because this site's job is to make an unlaunched product feel like a real company, and typography does a surprising amount of that work. That's a deliberate trade with a known cost: one file, preloaded, swapped.

What I'd object to is paying that cost without noticing. Four static weights, from a third-party CDN, no preload, no `font-display`. That's the default configuration of an enormous number of sites, and essentially nobody chose it on purpose.

## Five minutes to check your own

Open your site, throttle the network to something slow in devtools, and reload while watching the text.

Missing for a beat and then appearing means you're blocking. A hard layout jump when it lands means your fallback's metrics are a long way from your real font. Several font files in the waterfall means you're paying for weights nobody is looking at.

Whatever you find disproportionately affects whoever's reading you from a train.
