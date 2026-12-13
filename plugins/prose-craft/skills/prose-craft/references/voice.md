# Matching a person's voice

"Sound human" is not a style. People do not write like people in general; each writes like themselves. The only honest way to make a draft sound like its author is to look at how the author writes.

## Contents

1. Getting samples
2. Building and reading a profile
3. Writing to a profile
4. Comparing a draft
5. What a profile cannot do
6. Without samples

## 1. Getting samples

Ask for writing by the person, of the same kind as the text you are producing, written without a model's help.

- **Same kind:** emails for an email, blog posts for a blog post. People write differently in each.
- **Enough:** 300 words is the minimum the script accepts; 1,500 or more gives a dependable profile. Five to ten emails, or two or three posts.
- **Their own:** text from before they used a chatbot for writing, or text they know they wrote unaided. A profile built on generated text reproduces generated text.
- **Typical:** not the one formal letter they ever wrote.

Put the samples in a folder, one file each, as `.txt` or `.md`.

## 2. Building and reading a profile

```bash
python3 scripts/voice.py build samples/ -o voice.json
python3 scripts/voice.py show voice.json
```

`build` prints a card and writes the profile. The profile stores numbers and short word lists, not the sample texts. A card looks like this:

```
voice profile: en, 6 sample(s), 2140 words
- sentences: about 13.2 words on average, most between 4 and 24; 16% very short, 3% very long
- paragraphs: about 38 words
- addresses the reader: often; says I or we: often
- contractions: yes, freely
- punctuation in use: parenthesis, colon, question; dash style: hyphen, spaced; quotes: straight
- serial comma: no; spelling: british; small numbers as words
- starts sentences with and, but or so (7% of sentences)
- layout: mostly plain paragraphs
- words they reach for: actually, basically, thing, quite, sort, ...
- on the model watch list but their own: straightforward. keep these when they fit
- opens with: Hi all, / Morning,; closes with: Cheers, / Thanks,
```

What to take from it:

- **Sentence length and spread.** Look at the range before the mean: do they write four-word sentences? Forty-word ones?
- **Person.** Do they say I? Do they talk to the reader?
- **Punctuation.** Which marks they use at all, and which dash and quote style.
- **Their words.** The filler and favorite words that make them recognizable.
- **Their own watch-list words.** If they have always written `straightforward`, it stays.
- **Greeting and sign-off**, for mail.
- **Layout.** Headings and lists, or paragraphs.

Then read two or three of the samples themselves. The profile gives rates; the samples give the things no script measures: how they start, what they find funny, how blunt they are, how they disagree.

## 3. Writing to a profile

- Write the content first (workflow step 2). Voice is how it is said, not what.
- Use their sentence range, their person, their punctuation, their greeting and sign-off.
- Use their words where they fit. Do not sprinkle all of the favorites into one paragraph.
- Keep their habits even where a style guide would object: sentences starting with `And`, lowercase starts in chat, a fondness for parentheses.
- Keep their errors of taste, not their typos. Do not plant mistakes.
- Do not exaggerate. A caricature is easier to spot than a neutral text.
- Where the profile is thin, stay plain.

## 4. Comparing a draft

```bash
python3 scripts/voice.py compare voice.json draft.md
```

The script lists where the draft's rates differ from the profile by more than about a third: sentence length and variation, paragraph length, use of I and you, contractions, each punctuation mark, headings and lists, and watch-list words the person never used in the samples.

Treat each line as a question. A draft on a formal subject may rightly be more formal than the samples. Under 100 words the rates mean little, and the script says so.

## 5. What a profile cannot do

- **It does not capture what they think.** Opinions, knowledge and experience come from the person. Ask.
- **It does not make text theirs.** If a text goes out under someone's name, they should read it and agree with it.
- **It is not for imitating someone without their knowledge.** Build profiles from the user's own writing, or from writing whose author has agreed. Do not use one to pass off text as written by a third person.
- **It does not transfer between kinds of text or languages.** Build one per kind and per language.

## 6. Without samples

Do not invent a personality. Write plainly, in the register the text type calls for:

- First person singular if there is one author, and only for things the author did or thinks.
- Contractions in informal English text; none in formal text.
- The reader addressed directly where the text tells them to do something.
- No signature phrases, no humor of your own, no "as someone who".

Then tell the user that the text is in a neutral voice and that samples would let you match theirs.
