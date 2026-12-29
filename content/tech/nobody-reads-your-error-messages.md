---
title: Nobody reads your error messages, including you
description: Something went wrong. Please try again. That sentence has probably shipped in more products than any other string in software, and it is a small act of contempt.
author: rasul
date: 2026-12-19
tag: Engineering
---

You are trying to pay for something. You have entered your card, checked the number twice, and pressed the button.

A grey box appears.

> Something went wrong. Please try again.

So you try again. The same box appears. You try a different browser. The same box.

What are you supposed to do now? Was it your card? Their server? The expiry date? Did the payment go through and only the confirmation fail, which means pressing the button again might charge you twice?

The box does not know, or it knows and will not say.

## The most shipped sentence in software

I would guess "something went wrong" has appeared in more products than any other string ever written. It is in banking apps, airline checkouts, hospital portals and government forms.

It survives because it is safe. It cannot be wrong, it cannot leak anything, and it passes review in half a second because nobody argues with it.

It is also, if you look at it honestly, a small act of contempt. It says: *an error occurred, we logged it somewhere you cannot see, and we are not going to tell you which one.* The user is left holding a problem with no handle on it.

## What an error message is actually for

Not to describe the failure. To tell someone what to do next.

That reframing kills most bad error messages on contact, because you can test any message against one question: **after reading this, does the person know what to try?**

"Something went wrong" fails. So does "Error 500". So does "Invalid input", which is particularly cruel on a form with eleven fields.

Three things earn their place:

**What happened, in the user's terms.** Not the exception. The consequence. "We could not reach your bank" rather than "Upstream timeout".

**Whether it is their problem or yours.** This matters more than anything else and is almost always omitted. If it is your fault, say so plainly, because the alternative is somebody checking their card details for ten minutes.

**What to do.** Try again, wait, use a different card, contact us. If the answer is genuinely "nothing, this is broken and we know", that is still better than silence.

## The state question nobody answers

Back to the payment box. The thing I actually needed to know was whether the charge went through.

That is the single most important fact in the entire interaction, and it was not in the message. It usually is not. An error tells you an operation failed and says nothing about what state you are now in, which is the only thing you need in order to decide what to do.

A message that says "your card was not charged" is worth more than three paragraphs of explanation, because it tells you that pressing the button again is safe. Without it, the user has to guess, and the guess has money attached.

Whenever you write an error, ask what changed before it failed. If anything did, say so.

## Why this keeps happening

Not laziness. Three real pressures.

**Security.** You genuinely cannot say "that password is wrong but the email exists", so people over-correct into vagueness everywhere, including places with nothing to protect.

**The error is written by the wrong person at the wrong time.** It is written by whoever is implementing the failure path, at the end of the day, when the feature already works. It is the last thing built and the first thing cut.

**Nobody sees it.** The happy path gets used in every demo. The error path is seen by users at their most frustrated and by almost nobody internally. Nothing in a normal process surfaces it.

I would add a fourth, which is that error messages are embarrassing. A clear one is an admission that your software failed, in your own words, in a sentence somebody can screenshot. Vagueness protects the author's feelings more than the user's data.

## A test worth running

Take your product's five most common errors out of the code and read them as a list, with no context.

Most of them will be unreadable. Some will be exception text that escaped into the interface. At least one will be a string somebody wrote as a placeholder in an afternoon and never revisited, which is now the sentence a user sees on the worst day they have with your product.

Then rewrite them with the question in mind: after reading this, does the person know what to try?

## The one that is always worth the work

The failure that costs the user money, time, or data.

A broken avatar upload can say "that did not work" and nobody is harmed. A failed payment, a lost draft, a form that discarded eleven fields of typing — those deserve a real sentence, written carefully, by somebody who thought about what the person is feeling at that moment.

You will write it once and it will be read by people at the worst point in their relationship with your product. That is a high-leverage sentence and it almost never gets the attention it deserves.

"Something went wrong" is what you ship when nobody has decided whose job it is to care.
