---
title: Your typeface is probably the heaviest thing on the page
description: A landing page with no images and no framework can still take three seconds to show a word, because the fonts arrive last and the text waits for them. Here is what I do instead.
author: rasul
date: 2026-12-26
tag: Engineering
---

Open a site on a bad connection. A train, a lift, a hotel with ambitious marketing and no bandwidth.

The layout appears. The boxes are in the right places, the colours are right, everything is positioned correctly.

And every piece of text is missing.

You are looking at a page that has fully loaded except for the part you came for. Then, after a second or two, the words appear all at once and the layout jumps slightly as they do.

That is a font problem, and it is almost always self-inflicted.

## Why is the text invisible?

Because by default a browser asked to use a web font will wait for it.

The specification calls this the block period. The browser knows the text should be set in your typeface, that typeface is still downloading, so rather than show the wrong thing it shows nothing. Chrome blocks for about three seconds. Then it gives up and uses a fallback.

So the worse someone's connection is, the longer your page shows them nothing at all. The failure is concentrated entirely on the people least able to absorb it.

## Four weights is four files

Here is the arithmetic most pages get wrong.

A typeface is not one download. If your design uses regular, medium, semibold and bold, that is four files. Add italics and it is eight. Each one is a separate request, and together they frequently outweigh every image on the page.

Which means a landing page with no photography, no video and no framework can still be dominated, in bytes and in waiting, by the letters.

## What I actually do

Four things, in order of how much they matter.

**One variable font instead of several static ones.** A variable font carries a weight axis, so a single file covers everything from light to black:

```css
@font-face {
  font-family: Figtree;
  src: url('./assets/fonts/Figtree-Variable.woff2') format('woff2');
  font-style: normal;
  font-weight: 300 900;
  font-display: swap;
}
```

That `font-weight: 300 900` is the whole trick. One file, every weight from 300 to 900, and the design can use as many as it likes for no additional cost.

**`font-display: swap`.** This single declaration removes the invisible-text period. The browser renders immediately in a fallback and swaps when the real font arrives. The text reflows, which is slightly ugly, and I will take slightly ugly over blank every time.

**Self-host it.** Fonts from a third party cost you a DNS lookup, a TLS handshake and a connection to a host you do not control, before a byte of font arrives. Shared caching across sites has not worked for years because browsers partition their caches. You are paying the privacy and latency cost of a CDN for a benefit that no longer exists.

**Preload the one that matters.**

```html
<link rel="preload" href="assets/fonts/Figtree-Variable.woff2"
      as="font" type="font/woff2" crossorigin>
```

Without this the browser does not discover the font until it has parsed the CSS that mentions it, which is late. Preload moves it to the front of the queue.

The `crossorigin` attribute is not optional, even for a file on your own domain. Fonts are fetched in anonymous mode, and without it the browser downloads the file twice. I have watched people spend an afternoon on that one.

## The rule I would give someone

Preload exactly one font file. The one that sets the first thing a visitor reads.

Preloading everything is the same as preloading nothing, because you have told the browser that four things are equally urgent and it has only so much bandwidth to allocate. The second and third weights can arrive normally. Nobody is reading your bold text first.

## What about not using a web font at all?

It is a real option and I want to be fair to it.

The system font stack costs zero bytes, renders instantly, has no flash and no reflow, and on modern operating systems looks genuinely good. For a documentation site or an internal tool it is often the correct answer, and choosing it is not a compromise.

I did not choose it here, because the typeface is doing identity work on a page whose job is to make an unlaunched product feel like a real one. That is a deliberate trade with a cost attached, and the cost is one file, preloaded, with `swap`.

What I would not accept is paying that cost by accident. Four static weights from a third-party CDN with no preload and no `font-display` is the default configuration of a great many sites, and nobody chose it.

## How to check yours in a minute

Open your site in a browser, throttle the network to something slow, and reload.

Watch what happens to the text. If it is missing for a beat and then appears, you are blocking. If the layout jumps hard when it arrives, your fallback metrics are far from your real font. If you see several font files in the waterfall, you are paying for weights nobody looks at.

It is five minutes of work and it disproportionately helps whoever is reading you from a train.
