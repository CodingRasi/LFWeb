---
title: We have no backend, and that is a budget rather than a limitation
description: Our marketing site stores nothing, runs nothing and holds no secret. Every time I have wanted to change that, writing down what it would actually cost has talked me out of it.
author: rasul
date: 2027-01-16
tag: Engineering
---

There is a moment in every side project where you need a server.

Usually it arrives disguised as something small. You want a contact form. You want to count how many people clicked a button. You want a newsletter signup. None of these feel like architecture decisions. Each one is an afternoon.

Then it is eighteen months later and you are patching a dependency in a service that exists to handle four form submissions a week.

Our website has never had a backend, and I have now talked myself out of adding one three separate times. I want to write down the reasoning, because "just use static" is usually presented as a constraint you accept, and it is not. It is a budget you are choosing to spend somewhere else.

## What the site does without one

Two things need a server, in principle: the waitlist and the creator application.

Both are forms, and both live with a third party who does forms properly. The site holds no database, no API key, no session, no admin login. GitHub Pages copies files to a CDN. There is nothing running.

Work out what that removes. No server to patch. No dependency to update at midnight because of a CVE. No database to back up, migrate, or restore at the worst possible time. No secret that can leak, because there is no secret. No rate limiting to write, because there is nothing to rate limit. No bill that scales with traffic.

And, the one people forget: no incident. A static site on a CDN does not have outages in any sense I would need to respond to. I have never once been paged by this website.

## The three times I nearly broke it

**Analytics.** I wanted to know which pages people read. Obvious, cheap, everybody does it.

What stopped me was writing the privacy section first. The moment you add analytics you are processing personal data, which in Germany means a lawful basis, a consent mechanism that actually gates the script, a processor agreement, and a disclosure. We built the consent banner anyway, because it was the right thing to do. But the analytics never went in, and nearly a year later I still cannot name a decision I would have made differently with the data.

**A real newsletter.** Storing email addresses ourselves would have been more elegant than exporting from a form tool. It would also have meant holding personal data, which means securing it, which means being the party responsible when it leaks. Email addresses for a product that has not launched are not worth that. Let the tool that specialises in it hold them.

**Server-rendered content.** When we added the blog, the obvious move was a framework with a server. What we actually needed was an index page, a feed and a sitemap that stay in sync. That turned out to be one Python script run at deploy time. Zero servers, same result.

Every one of those was a case where the feature was small and the obligation attached to it was not.

## The thing I was wrong about

I expected static to mean worse, and to accept that.

What I did not predict is how much it improves things that have nothing to do with hosting. The homepage animation is CSS scroll timelines rather than a JavaScript library, partly because there was no build step to put a library in. The forms do not load until you press a button, partly because there was no backend to proxy them through. Several decisions I am happy with came from not having the easy option available.

Constraints did the design work. I would not have arrived at the same answers with a server sitting there.

## When this advice stops applying

I am not claiming static is right in general. It is right for a particular shape of problem, and the shape is narrower than enthusiasts admit.

You need a backend when you have genuine per-user state, when something must be computed privately, when you need an audit trail, or when a third party cannot be trusted with the data. Our app has all of those. The app is a real product with real infrastructure, and nothing in this article applies to it.

The distinction is that a marketing site is a document. It tells people what the product is and gives them one action to take. Documents do not need to run.

The failure I see most often is a company whose marketing site has inherited the architecture of the product, because the same team built both and reached for the same tools. Then the page that exists to load fast for a stranger on a phone is a server-rendered application with a database connection, and nobody can say why.

## The question I ask now

Before adding anything to this site: **what does this oblige me to do forever?**

Not what does it cost to build. Building is the cheap part and it is the part everyone estimates. The real cost is the permanent obligation — the patching, the backup, the legal basis, the thing that breaks while you are on holiday.

Most small features have a small obligation and are worth it. Some have a tiny build cost and an obligation that never ends. Those are the expensive ones, and they never look expensive on the day you add them.

A static site is not me being disciplined. It is me being realistic about how much maintenance I will actually do when the product itself needs the attention.
