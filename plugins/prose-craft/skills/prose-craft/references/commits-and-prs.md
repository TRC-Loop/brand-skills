# Commit messages and PR descriptions

A commit message is read later, by someone running `git log` or `git blame` to find out why a line is the way it is. A PR description is read now, by a reviewer deciding what to look at. Both readers have the diff. Tell them what the diff cannot: the reason.

Check a message with:

```bash
python3 scripts/lint.py .git/COMMIT_EDITMSG
python3 scripts/lint.py message.txt --type commit
git log -1 --format=%B | python3 scripts/lint.py - --type commit
python3 scripts/lint.py pr.md --type pr
```

Flagged phrases are in code style so the linter skips this file.

## Contents

1. Commit message structure
2. The subject line
3. The body
4. Trailers and conventions
5. What generated commit messages look like
6. PR description structure
7. What generated PR descriptions look like
8. Review comments
9. Examples

## 1. Commit message structure

```
Subject: what the commit does, 50 characters as a target, 72 at most

Body: why the change was needed and anything about the approach
that the diff does not show. Wrapped at 72 characters.

Trailer: value
```

One blank line after the subject. A body is optional: a typo fix does not need one. One logical change per commit, so that one subject can describe it.

## 2. The subject line

- **Imperative mood:** `Fix crash on empty upload`, as if completing "this commit will ...". Not `Fixed`, `Fixes`, `Fixing`, and not `This commit fixes`.
- **Specific:** name the thing and the effect. `Fix crash on empty upload`, not `Fix bug`. `Raise upload limit to 5 GB`, not `Update config`.
- **Short:** aim for 50 characters, never over 72; tools truncate.
- **No period at the end.**
- **Capitalize the first word** unless the project uses a prefix convention.
- **Follow the project.** If the log uses Conventional Commits (`fix(upload): handle empty file`), ticket prefixes (`PROJ-123 Fix ...`) or gitmoji, do the same. Read `git log --oneline -20` first.

## 3. The body

Answer the questions the diff leaves open:

- **Why** was the change needed? What was wrong, who hit it, how it showed.
- **Why this way**, if another way was obvious. What you rejected and why.
- **What else changes** as a result: behavior, performance, a migration, a known gap.
- **How it was checked**, when that is not obvious from the tests in the diff.

Do not narrate the diff. `Changed the timeout from 30 to 60` is in the diff. `Raise the timeout because the EU region needs 45 s for cold starts` is not.

Plain text. No Markdown headings or bold; hyphen bullets are fine for a real list. Wrap at 72. Put references at the end.

## 4. Trailers and conventions

Trailers go after a blank line at the end, one per line: `Fixes: #812`, `Refs: #790`, `Co-authored-by: Name <mail>`, `Signed-off-by: Name <mail>`, `BREAKING CHANGE: description`.

If the project or the tool adds an attribution trailer for generated or assisted changes, leave it where the project's rules call for it. Do not strip it to hide how the change was made.

## 5. What generated commit messages look like

- **A summary of the diff in bullets**, one per file touched: `- Updated utils.py to add helper`, `- Modified tests`. The reader can see that.
- **Past tense or third person:** `Added`, `Updated`, `This commit introduces`.
- **Upgrade vocabulary** for ordinary changes: `enhance`, `streamline`, `improve`, `refine`, `optimize`, `robust`, `comprehensive`, `seamless`, `ensure`, `leverage`. A renamed variable becomes `Refactor for improved readability and maintainability`.
- **Vague scope:** `various improvements`, `minor fixes`, `update code`, `misc changes`, `for better performance` with no figure.
- **Reassurance about what was not changed:** `while preserving existing functionality`, `without breaking changes`, `ensuring backward compatibility`. Say it only when a reviewer would otherwise worry, and then say how you know.
- **Lists of three:** `improve clarity, consistency, and maintainability`.
- **A subject of 90 characters** with two clauses and an `and`.
- **Markdown in the body:** headings such as `## Changes` and `## Testing`, bold labels.
- **Emoji** at the start of the subject in a project that does not use them.
- **`load-bearing`**, `the heavy lifting`, and other metaphors in a technical message.
- **A body for a trivial change**, explaining that a typo was a typo.

The linter reports: subject over 72 or over 50 characters, trailing period, non-imperative subject, missing blank line, long body lines, vague change descriptions, emoji in the subject, tool trailers (as a note), and watch words. In a message this short, two watch words already count as a cluster.

## 6. PR description structure

The title follows the subject-line rules; it often becomes the squash commit's subject.

A description that works for most changes:

```
What and why
Two to five sentences. The problem, and what this PR does about it.
Link the issue.

How
Only what a reviewer needs to follow the diff: the approach, the one
non-obvious decision, anything rejected.

Testing
What you ran and what it showed. What you could not test.

Notes for the reviewer
Where to look first, what is out of scope, follow-ups, rollout or
migration steps, risks.
```

- **Scale it.** A one-line fix gets one or two sentences. Do not fill a template with `N/A`.
- **Follow the repository's PR template** if it has one, and delete sections that do not apply instead of filling them with padding.
- **Screenshots or output** for anything visible. Before and after.
- **Say what is risky** and what you are unsure about. Reviewers trust authors who point at their own weak spots.
- **Breaking changes and migrations** at the top.
- **Markdown is fine here**: the platform renders it. Use it for structure the content has.

## 7. What generated PR descriptions look like

- **`## Summary`, `## Changes`, `## Testing`, `## Benefits`** on a ten-line diff, each with three bullets.
- **A `Changes` section that lists files** and restates the diff.
- **A `Benefits` or `Impact` section:** `Improves maintainability`, `Enhances user experience`, `Better performance`. None measured.
- **Check-mark emoji** in front of every line, `All tests pass` without saying which tests.
- **Claims of testing that did not happen.** Write only what was run. `Not tested on Windows` is a useful sentence.
- **The opening `This PR introduces a comprehensive ...`.**
- **A closing invitation:** `Let me know if you'd like any changes!`
- **No mention of anything uncertain.**

## 8. Review comments

- Point at the line, say what happens, suggest a fix: `This returns early when items is empty, so the cleanup on line 58 never runs. Move the cleanup into a finally?`
- Mark the weight: blocking, question, or optional (`nit:`).
- Ask when you do not understand; do not assume a mistake.
- No praise sandwich, no `Great work overall!` before every remark, no essay. If something is good, say what and why in one line.
- When replying to a review: say what you changed, or why not, per point. `Done in 3f2a1c.` is a complete reply.

## 9. Examples

Generated:

```
Enhanced upload functionality and improved error handling

- Updated upload.py to enhance file validation
- Improved error handling for a more robust user experience
- Refactored code for better readability and maintainability
- Added comprehensive tests to ensure reliability
```

Rewritten:

```
Reject empty uploads before they reach storage

A zero-byte file passed validation and crashed the thumbnail worker,
which retried forever and blocked the queue (#812). Check the size in
the upload handler and return 400 with a message instead.

Not covered: empty files inside zip archives still get through; see
#815.

Fixes: #812
```

Generated PR description:

```
## Summary
This PR introduces a comprehensive caching layer to significantly
enhance performance.

## Changes
- Added cache.py
- Updated config
- Added tests

## Benefits
- Improved performance
- Better scalability
- Enhanced user experience
```

Rewritten:

```
Cache rendered product pages for 60 seconds

Product pages hit the database on every request; at the lunchtime
peak that put the primary at 80% CPU (#640). This caches the rendered
HTML per URL and currency in Redis for 60 seconds and drops the entry
when the product is edited.

Logged-in pages are not cached. Stock counts on the page can lag by
up to a minute; checkout still reads stock live.

Testing: unit tests for key building and invalidation. On staging,
median response time went from 410 ms to 95 ms over 10,000 replayed
requests. Not load-tested beyond that.

Look first at cache/keys.py: the currency has to be in the key or
visitors see the wrong prices.
```
