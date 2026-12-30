# How Lingofisy Tech is written

Not an article. This file is the voice guide, kept next to the articles so it is
hard to ignore. `tools/build_tech.py` only reads `*.md` files with front matter,
so this one is never published.

The test for every paragraph: **would a person who knows this subject actually
say it this way, out loud, to another person?** If it reads like something
assembled rather than said, it goes.

---

## The two voices

### Rasul: engineering, AI, platforms

Derived from [codingrasi.medium.com](https://codingrasi.medium.com). The moves
that make it recognisable:

**Open on a scenario, never a thesis.** The reader is put inside a situation
before being told what the article is about.

> Imagine that a few years from now, your employer tells you that your position
> is no longer needed.

**Headings are questions the reader is already asking.**

> How many times can you start again?
> Why is this different from buying a better vacuum cleaner?
> But we do not have that kind of AI yet, do we?

**Say what you think, including how you feel about it.** No hiding behind
"some would argue".

> That possibility worries me, and it should worry you.
> I do not want to sound like a person who is against technology; in fact, I am
> a tech geek.

**Carry the argument on one everyday analogy** and return to it. The vacuum
cleaner that cannot decide to retrain as a software engineer does more work in
that article than any statistic.

**Short paragraphs. One to three sentences.** Then a hard stop on its own line
when the point needs air.

> Fine.

**Teach by example first, explain second.** Show the dirty code, then the clean
code, then one sentence on why.

**Contractions track the register.** Serious pieces avoid them ("I do not", "it
cannot"). Casual pieces use them freely. Pick one per article and hold it.

**Address the reader as "you" throughout.** This is a conversation, not a paper.

**Cite real sources when making a factual claim**, with a footnote marker.
Never invent one.

### Fizza: learning design, curriculum, language

**Same voice, different vantage point.** Every move above applies: the scenario
opening, the question headings, the stated opinion, the one carrying analogy,
the short paragraphs and the hard stops. This is one house style, not two.

What changes is where the authority comes from. Rasul argues from code he can
link to. Fizza argues from teaching: what learners actually do, what they quit
over, what the research supports.

The scenario she opens on is a learner's, not a developer's. The analogy comes
from ordinary life rather than from software. Her authority is experience of
teaching, not disclosure of what our app does. See the rule above.

---

## Never publish app internals

The website is public. The app is not. An article may use **only** what is already
stated on lingofisy.com, plus general pedagogy and general engineering.

Never publish, in any article: how the tutor is built or what generates its
replies, which features exist in which course, review or scheduling parameters,
streak and notification mechanics, unreleased concepts and their names, internal
terminology, roadmap gaps, or anything read out of the app repository.

Write the argument generically. "The hour you choose is a moral decision" makes
the same point as naming the hour we chose, and tells a competitor nothing.

If an article needs a product fact to work, it needs sign-off from both founders
before it is committed. Default to leaving it out.

## Texture: why detectors flag good writing

Machine prose is statistically *even*. Sentences cluster around the same
length, paragraphs are the same size, every section has the same shape, and
there are no long winding ones. Careful editing produces the same evenness,
which is why AI detectors flag well-edited human writing too.

Run `python3 tools/texture.py content/tech/*.md` before committing. Targets:

- **burstiness above 0.60**: sentence-length variation relative to the mean
- **at least 5% of sentences 35 words or longer**: real writing has long,
  subclause-heavy sentences that go somewhere unexpected before they finish
- **under 55% of sentences in the 12–25 word band**
- **zero bold-lead bullet blocks.** `**Thing.** Explanation.` repeated four
  times is the single loudest structural tell. Write it as prose.
- **vary the heading count per article.** Thirteen articles with six headings
  each is a signature.

Contractions are fine and often better. A tricolon flag on a genuine technical
list ("headings, paragraphs, bold and italic") is a false positive, so ignore it.

None of this is about deceiving anybody. The writing is genuinely ours, and it
should not read as though a template produced it.

## What gets an article killed

These are the tells that make writing read as machine-made. They are not style
preferences; they are the reason a reader stops trusting the page.

**The rule of three.** "Faster, cheaper, and more reliable." "Two co-founders,
eight languages, and a coach who listens." Real speech is lopsided. Use two
items, or four.

**The aphoristic closer.** Every section ending on a quotable little verdict.
Some sections just end.

**"It's not X, it's Y."** And its relatives: "X isn't just Y", "more than just".

**Hedge stacking.** "It's worth noting that this can sometimes be somewhat
useful in certain contexts."

**Invented specifics.** Statistics with no source, studies with no name, quotes
nobody said, user numbers nobody measured. If it is not verifiable, cut it or
attribute it honestly as an impression.

**Even sentence length.** Twelve clean sentences of eighteen words each reads as
generated no matter how good each one is. Vary hard.

**Throat-clearing openers.** "In today's fast-paced world." "When it comes to."
Start at the first real sentence.

**Describing instead of showing.** "We take privacy seriously" is worth nothing.
"The URL sits in a data attribute, so nothing resolves it until you press the
button" is worth something.

---

## Scope

Two articles a week is roughly a hundred a year, so this cannot run on Lingofisy
internals alone, and it was never meant to. Most of it is ordinary technical and
educational writing from two people who happen to be building a language app.

**Rasul** writes engineering. React Native in production, native modules, build
and release pain, iOS and Android platform releases and what they actually change
for people shipping apps, performance, privacy, architecture decisions and the
ones that turned out wrong. A piece about a new iOS version belongs here. So does
a post about a React Native upgrade that broke something.

**Fizza** writes learning design. Curriculum, how people acquire a language, what
the research supports, what courses measure instead of what matters, and the
decisions behind a syllabus.

Either of them may write opinion: AI, education technology, the industry.

Lingofisy itself appears when it is the honest example, and only within the
disclosure rule above. It is one source of material among several, not the
subject of the blog.

The test is whether the piece is worth somebody's ten minutes, not whether it
mentions the product.

---

## Practical rules

- 900 to 1,600 words. Long enough to say something, short enough to finish.
- One article per author per week. Fizza on Wednesday, Rasul on Saturday.
- Write it, date it ahead, commit it. The build holds it until its day.
- The byline is the accountable reviewer. Whoever is named owns every claim.
- Check before publishing: every technical claim traced to real code or a real
  source, every snippet run, no invented numbers, nothing that reads as a claim
  about a competitor, and a similarity check.
- AI drafting is fine and is how most of these start. The named author supplies
  the substance and edits every line. Articles neither of you shaped personally
  go out under the `lingofisy` company byline instead of a personal one.
