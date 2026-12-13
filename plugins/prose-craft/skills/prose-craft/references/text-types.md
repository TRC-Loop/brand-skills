# Text types

What each kind of user-facing text is for, how it is built, and where generated versions go wrong. Commit and PR messages have their own file, `commits-and-prs.md`.

Pass the type to the linter, for example `python3 scripts/lint.py file.md --type docs`. The types for this file are `docs`, `marketing`, `blog`, `email` and `reply`.

Flagged phrases are in code style so the linter skips this file.

## Contents

1. Documentation and READMEs
2. Product and marketing copy
3. Blog posts and essays
4. Emails
5. Replies: chat, support, issues, forums
6. Changelogs and release notes
7. UI text and error messages

## 1. Documentation and READMEs

**The reader** has a task and no patience. They scan for a command, a parameter, an answer to "why does this fail".

**README order:**

1. Name and one sentence saying what it is and for whom. A plain description, not a slogan.
2. A screenshot or a ten-line example, if the thing can be shown.
3. Install.
4. The smallest working use.
5. Configuration and further use, or a link to docs.
6. Requirements and limits: versions, platforms, what it does not do.
7. How to get help, contribute, license.

**Rules:**

- Commands that run exactly as written. Test them.
- Imperative for steps (`Run the migration`), present tense for behavior (`The server listens on 8080`).
- Say what happens, including on failure: the error text the reader will see.
- State limits and known problems. A README that admits nothing has not been used by anyone.
- One term per thing, the same as in the code and the UI.
- Version numbers, dates and defaults as facts, not `the latest version`.

**Where generated docs go wrong:**

- A feature list with an emoji per line and adjectives where facts belong: `Blazing fast`, `Fully customizable`, `Robust error handling`. Say what it does and give the number if speed is the point.
- Sections that exist because READMEs have them: `Why X?`, `Philosophy`, `Roadmap` with nothing in it, `Acknowledgments` to nobody.
- An introduction that explains the general problem area to someone who came for this tool.
- Promises (`seamlessly integrates with your workflow`) in place of the integration steps.
- Options and flags that do not exist. Check against the code.
- `Note:` and `Important:` on every other paragraph.
- A closing `Happy coding!`.

Bold-label lists are normal in reference documentation as definition lists (`--port: the port to listen on`). The linter reports them as a note for this type, not a warning.

## 2. Product and marketing copy

**The reader** is deciding in seconds whether this concerns them.

**Build:**

- **Headline:** what it is or what it does for the reader, in their words. Test: would a competitor's product fit under the same headline? Then it says nothing.
- **Subhead:** for whom, and the main difference from what they use now.
- **Proof:** a number with its source, a named customer with a real quote, a screenshot of the real product, a comparison that names the alternative.
- **One call to action** that says what happens next (`Start a 14-day trial, no card`).

**Rules:**

- Benefits as outcomes with figures: `Deploys in 40 seconds` beats `lightning-fast deploys`.
- Name the tradeoff or the limit. `Self-hosted only` is a selling point to the right reader and saves the wrong one time.
- The customer's vocabulary, not the company's.
- No claim you could not defend to a skeptical engineer. No invented testimonial, user count or logo wall, ever.

**Where generated copy goes wrong:**

- The headline pair: a three-word slogan and a subhead in two parallel fragments (`Ship faster. Sleep better.`).
- One word of the headline in italics or a gradient. Do not do this.
- A small all-caps label above every heading.
- Three feature cards with an icon, a two-word title and a sentence of adjectives. Then three more.
- `Whether you're a startup or an enterprise`, `Take your X to the next level`, `Unlock the power of`, `Say goodbye to`, `seamless`, `effortless`, `all-in-one`.
- `Trusted by thousands of teams` without a number or a name.
- Every section ends in an exclamation or a rhetorical question.

The linter is stricter for this type: two watch words in a short text already count.

## 3. Blog posts and essays

**The reader** chose to read and can leave at any sentence. They stay for something they did not know or had not thought.

**Build:**

- A title that states the claim or the finding, not the topic. `We cut build time from 14 to 3 minutes by removing one Docker layer` over `Optimizing build times`.
- An opening that starts in the matter: the event, the number, the claim.
- A body in the order of the argument. Sections only where the reader needs to navigate.
- Evidence the reader can check: code, data, links, names, dates.
- The parts that did not work, and what you still do not know.
- An ending at the last real point.

**Rules:**

- Have a position. Say `I think` where it is an opinion, and argue for it.
- Write from experience you have. If you are drafting for someone, get their experience from them (step 2 of the workflow); do not make up an anecdote.
- One idea per post. If the outline has five equal sections, it may be five posts or none.
- Keep the author's digressions, jokes and strong words if the samples show them.

**Where generated posts go wrong:**

- The opening about the modern world, the middle in five evenly sized sections with title-case headings, the `Conclusion` that repeats the introduction, the closing question to the audience.
- One thesis restated in each section in different words.
- Counted titles: `7 Lessons`, `5 Things Nobody Tells You`.
- A coined term for an ordinary observation, in bold, as if it were a known concept.
- Quotable one-line paragraphs.
- Historical name-dropping in a row (`Apple did not invent ... Netflix did not ...`).
- Balance without a verdict.

## 4. Emails

**The reader** has forty more. They want to know in two lines what you need from them and by when.

**Build:**

1. Subject: the matter and the ask. `Approval needed by Fri: Q3 hosting contract`.
2. First sentence: the request or the news.
3. The minimum context to act on it.
4. Specifics: dates, amounts, names, the attachment.
5. What happens next and who does it.
6. Sign-off in the sender's usual form.

**Rules:**

- As short as the matter allows. Three sentences is a fine email.
- One email, one topic, when replies will differ.
- Plain text habits: no Markdown, no headings, at most a short plain list.
- The sender's own greeting and sign-off. Take them from samples; do not upgrade `Hi Tom,` to `Dear Tom, I hope this message finds you well`.
- Match the relationship. To a colleague of ten years you do not write `I wanted to reach out regarding`.
- Bad news first and plainly, then what you are doing about it.
- In German decide du or Sie from the earlier correspondence, never from the default.

**Where generated emails go wrong:**

- `I hope this email finds you well.` Cut unless the sender really writes that.
- A paragraph of appreciation before the point and a paragraph of availability after it.
- `I wanted to reach out`, `I am writing to`, `Please do not hesitate to contact me`, `Thank you for your time and consideration`, `Looking forward to hearing from you` on a note to a teammate.
- Every sentence softened: `I was wondering if it might be possible`.
- Bullets with bold labels in a two-line matter.
- Too long. If the draft is over 150 words, ask what can go.

For this type the linter does not report service phrases such as `let me know if you have questions`, which are normal in mail, and downgrades assistant-sounding phrases to warnings.

## 5. Replies: chat, support, issues, forums

**The reader** asked something. Answer it.

**Build:**

1. The answer, in the first sentence. Yes, no, the command, the cause.
2. What they need to act: the steps, the link, the one caveat.
3. A question back, only if you cannot answer without it.

**Rules:**

- Match the question's length and register. A one-line question gets a short reply.
- Do not restate the question, praise it, or apologize for the inconvenience unless there is a real fault to own.
- If you do not know, say so and say what you would check.
- In support: what happened, what you did, what they should do, when it will be fixed if it is not yet. No scripts.
- In code review and issues: the observation, the reason, the suggestion. `This breaks when the list is empty (line 40); guard with a length check?`
- Disagree plainly and politely. `I don't think that works because` beats three sentences of cushioning.

**Where generated replies go wrong:**

- `Great question!`, `You're absolutely right!`, `Thanks for reaching out!`, `I completely understand your frustration`.
- A structured essay with headings and a summary in answer to a yes-or-no question.
- Answering a nearby, easier question.
- Offering three options with pros and cons when asked which one.
- Ending with `Let me know if you need anything else!` every time.
- In a chat between people: perfect punctuation and paragraphing where the other side writes fragments. Match the medium.

## 6. Changelogs and release notes

- Group by kind (added, changed, fixed, removed, security) or by area, newest version first, with dates.
- Each entry says what changed from the user's side and what they must do. `Fixed: uploads over 2 GB no longer time out (#812)`.
- Breaking changes first, with the migration step.
- No `various improvements and bug fixes`, no `enhanced performance`, no adjectives. Name the thing.
- Link the issue or PR.
- Release announcements are marketing copy with a changelog attached: lead with the one change most users will feel.

## 7. UI text and error messages

- Buttons say what happens: `Delete project`, not `Confirm`.
- Errors say what went wrong, why if known, and what to do: `Could not save: the disk is full. Free some space and try again.` Not `Oops! Something went wrong.`
- No blame, no jokes in errors, no exclamation marks.
- Consistent terms and consistent capitalization (sentence case unless the platform says otherwise).
- Empty states say what will appear here and how to make it appear.
- Generated UI copy over-explains and over-cheers (`Awesome! You're all set!`). Say `Saved`.
