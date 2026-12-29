---
title: Nobody reads your error messages, including you
description: Something went wrong. Please try again. That sentence has shipped in more products than almost any other string in software, and most of the time it is hiding something the user genuinely needed to know.
author: rasul
date: 2026-12-19
tag: Engineering
---

Last winter I tried to pay for a train ticket on my phone, standing on the platform at Berlin Hauptbahnhof with about four minutes before departure, and the app gave me a grey box that said *Something went wrong. Please try again.*

So I tried again. Same box.

I switched to the browser version, re-entered the card, pressed pay, and got the same six words in a slightly different font.

Here's what I actually needed to know in that moment, and none of it was on the screen: had the first attempt charged me? Because if it had, pressing the button twice more had just bought me three tickets to Hamburg. Was the problem my card, their payment provider, or the fact that German train station wifi is what it is? Should I wait ten seconds or give up and buy from the machine?

The box didn't know. Or it knew and wasn't saying.

## The most shipped string in software

I'd bet "something went wrong" has appeared in more products than any other sentence ever written in English. Banking apps, airline checkouts, hospital portals, tax websites, the thing your council uses for parking permits.

It survives because it's safe. It can't be factually wrong, it can't leak anything, and it sails through code review in about half a second because there is nothing in it to argue with.

It's also a small act of contempt, if you look at it honestly for a moment. What it says is: an error happened, we recorded it somewhere you'll never see, and we've decided you don't need to know which one. You're holding a problem with no handle on it.

## What is the message actually for?

Not to describe the failure. To tell somebody what to do next.

That one reframe kills most bad error messages on contact, because now you can test any string against a single question: after reading this, does the person know what to try?

"Something went wrong" fails. "Error 500" fails. "Invalid input" fails especially badly on a form with eleven fields, because it has managed to tell you that you made a mistake while actively withholding which one, which is somehow worse than saying nothing.

A message that earns its place usually carries three things, though not always in the same proportions and not always all three. It says what happened in terms the person can act on: "we couldn't reach your bank" rather than "upstream timeout". It says whose problem this is, which is the part almost everyone omits and the part that stops somebody checking their card details for ten minutes over a fault that was never theirs. And it says what to do, even when the honest answer is *nothing, this is broken, we know, come back in an hour*.

## The question nobody answers

Back to the platform.

The single most important fact in that entire interaction was whether my card had been charged, and it was not in the message, and it almost never is in anybody's message.

An error tells you an operation failed. It says nothing about what state you are now in, which is the only thing you actually need in order to decide what to do next, and those two things feel like the same thing when you're writing the code, because from inside the function the operation failing *is* the state, but from outside it absolutely is not.

"Your card has not been charged." Seven words. Worth more than three paragraphs of explanation, because it tells me pressing the button again is safe.

Whenever you write an error, ask what changed before it failed. If anything did, say so.

## Why this keeps happening

Three reasons, and none of them is laziness.

Security is the real one. You genuinely cannot say "that password is wrong but the email exists", so teams learn vagueness as a discipline and then apply it everywhere, including the eleven-field form where there's nothing whatsoever to protect.

The second is timing. Error strings get written by whoever is implementing the failure path, at the end of the day, after the feature already works and everybody has mentally moved on. It's the last thing built and the first thing cut.

Third, nobody internally ever sees them. The happy path gets exercised in every demo, every standup, every screenshot in the pitch deck. The error path gets seen by users at their most frustrated and by roughly nobody else, so there is no natural moment where someone looks at the string and winces.

I'd add a fourth that I've never seen written down. Clear error messages are embarrassing. A good one is an admission that your software failed, in your own words, in a sentence somebody can screenshot and post. Vagueness protects the author's feelings considerably more than it protects the user's data.

## Try this

Pull your five most common errors out of the code and read them as a list, stripped of context.

Most will be unreadable. One or two will be exception text that escaped into the interface. And at least one will be a placeholder somebody typed in an afternoon eighteen months ago, never revisited, now the sentence a user reads on the worst day they've ever had with your product.

The ones worth real effort are the failures that cost somebody money, time, or work. A broken avatar upload can say "that didn't work" and nobody is harmed. A failed payment, a lost draft, a form that silently discarded eleven fields of typing: those deserve a sentence written carefully by somebody who thought about how the person on the other end is feeling.

You write it once. It gets read by people at the lowest point in their relationship with the thing you made.

"Something went wrong" is what ships when nobody has decided whose job it is to care about that moment.
