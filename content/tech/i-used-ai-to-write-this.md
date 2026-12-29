---
title: I used AI to write this article. Here is what it could not do.
description: Starting this week we publish twice a week, and most drafts will begin with a model. That changes what a byline means, so I would rather tell you myself than have you work it out.
author: rasul
date: 2027-01-02
tag: Opinion
---

You open an article about some technical subject. It is well organised. The headings are sensible. Every paragraph is the same comfortable length. You reach the end in four minutes and you have learned nothing you could not have guessed from the title.

You have read a few hundred of these by now. So have I.

Starting this week, Lingofisy Tech publishes twice a week. Fizza writes on Wednesday, I write on Saturday. Neither of us has time to produce two thousand words from a blank page twice a week while also building the app. So most of what you read here will begin as an AI draft.

I could have said nothing about that. Plenty of people do not. I would rather explain how it works, because there is one part of this that genuinely cannot be automated, and it is the part you are actually here for.

## What happened when I tried it on this site

Take the article I published about the scroll animation on our homepage.

A model can tell you what CSS scroll-driven animations are. It'll produce a correct explanation of `view-timeline-name`, a tidy worked example and a closing paragraph about progressive enhancement, and every word of it will be accurate and also already present in the specification and in roughly forty other blog posts written since the feature shipped.

What it cannot tell you is that our first version shipped with `scroll-behavior: smooth` and looked broken within a day. That the stage is six viewports tall, so clicking "FAQ" animated the page through the whole distance at a fixed rate and fired every keyframe on the way past. That the camera strobed through the entire sequence in about a second, and we had to take scrolling away from the browser and hand it to twelve lines of JavaScript instead.

Nobody outside this repository knew any of that, because it isn't in a specification anywhere and never will be. It lives in our git history and in my own memory of a genuinely bad afternoon spent watching a page strobe at me.

That is the whole division of labour. I supply the afternoon. The model supplies the paragraphs.

## Why this is not the same as "AI wrote it"

Think about what a byline has actually meant for the last hundred years, because I don't think it's the thing people assume when they get annoyed about this.

When a chief executive publishes an opinion piece in a newspaper, there is a reasonable chance a speechwriter produced the sentences. Nobody considers this a scandal. The byline was never a claim about who typed. It is a claim about who stands behind the content, who checked the facts, and who answers for it when something in it is wrong.

That is the standard I am holding here. Fizza and I read every line of every article before it goes out. The name at the top is not decoration; it is the person who is accountable for every claim in the piece. Our imprint names the responsible person for editorial content, which is a legal requirement in Germany under the Medienstaatsvertrag, and it points at a real human being with an address.

If an article here contains a wrong statement about CEFR levels, that is Fizza's mistake. If a code example does not compile, that is mine. "The model wrote it" is not available to us as an excuse, and I do not want it to be.

## The failure mode I am worried about

I will tell you the honest risk, because pretending it does not exist would undermine the point of this article.

Reviewing a technical article properly is more than half the work of writing one from scratch, and that ratio is the whole problem: you have to check every factual claim against the actual thing rather than against your memory of it, run the code rather than reading it approvingly, and catch the confident, well-formed sentence that sounds exactly right and happens to be false.

A model will write "the placement test uses an adaptive algorithm that adjusts difficulty after each question" without hesitating, because that sentence is the shape of a true sentence. Whether it describes our placement test is a separate question, and only one of us can answer it.

So the obvious danger, and I'd rather name it now than have somebody else name it in six months, is that "we review everything" quietly degrades into "we skim everything" somewhere around week six, nobody announces the change because nobody notices it happening, and this blog becomes precisely the thing I complained about in the first paragraph.

My defence against that is small and boring. Two articles a week, not seven. One named person per article rather than both of us nodding at it, because two reviewers is how a mistake ends up belonging to nobody. And if neither of us genuinely shaped a piece, it goes out under the company name instead of a personal one.

If you catch us slipping, the address is on the imprint page. I would rather hear it from you than not hear it.

## One thing developers should know about this

Here is a detail that surprised me while we were setting this up, and it matters to anyone publishing machine-drafted work.

Under German copyright law, protection requires a *persönliche geistige Schöpfung*, a personal intellectual creation by a human being. Text generated by a model is not that. It has no author, so it has no copyright.

Think about what that means in practice. If I publish a thousand AI articles to fill a content calendar, I cannot stop a competitor from copying every one of them word for word. There is nothing to enforce. The protection only extends as far as the human contribution, which for a lightly edited draft is close to nothing.

So the economics are the opposite of what the content-farm strategy assumes. The more of yourself you put into a piece, the more of it is actually yours. The parts I rewrite are the parts I own.

## What you should expect from this blog

Specific things, from inside a product that hasn't launched yet and may well be wrong about several of its own assumptions.

Decisions we reversed. Code that is in the repository you can read. Numbers we actually measured rather than numbers that sound plausible. And when we write about something broader, an AI or an education argument, an opinion that is ours, with the reasoning attached so you can disagree with it properly.

You should not expect a roundup of this week's framework releases. You can get that anywhere, and a model can write it better than I can be bothered to.

See you Saturday. Fizza is on Wednesday, and I think her half is going to be the more interesting one.
