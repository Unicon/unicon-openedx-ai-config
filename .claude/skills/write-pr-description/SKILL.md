---
name: write-pr-description
description: Use when asked to write, draft, regenerate, or redo the description of a pull request, or for an HTML or visual PR description, in an Open edX repository (openedx-core, openedx-platform, frontend-app-authoring), or when the user runs /write-pr-description with a PR URL.
argument-hint: <PR URL>
---

# Write a PR description

The PR is `$ARGUMENTS`. If no PR URL was given, ask for it.

The deliverable is three things: one HTML page built from the template, its markdown twin, and the short text for the GitHub PR body. The page is written for a reviewer with little time. It says what the PR adds, asks the one question the reviewer must answer, shows the change running, and proves each acceptance criterion with one real test.

Never post to GitHub, edit the PR, commit, or push unless the person asks.

## Files

| File | Use |
| --- | --- |
| `${CLAUDE_PROJECT_DIR}/.claude/pr-description-template.html` | The page. Copy it and fill it. Keep its styles, section ids, classes and scripts exactly; replace every `{{PLACEHOLDER}}` and `TEMPLATE:` comment. |
| `${CLAUDE_PROJECT_DIR}/.claude/evidence-table-template.md` | The rules for the Evidence tables. Read it before building them. |
| `${CLAUDE_PROJECT_DIR}/pr-descriptions/<repo>-<n>/<repo>-<n>-pr-description.html` and `.md` | Where the page and its twin go. When a version already exists, add the next number after the highest existing suffix (`-2`, `-3`, and so on), so earlier versions stay. |

## Gather the facts

1. Read the PR, its linked issues and any parent issue with `gh`, always with the full URL: body, head SHA, head repository (often a fork), diff, and the Gherkin acceptance criteria. Find the sibling PRs in other repositories that implement the same ticket.
2. **REQUIRED SUB-SKILL:** run `manual-testing` on the PR. Its showboat demo becomes the Manual testing section. If `manual-testing` cannot run, for example because the devstack is down or the repository is not mounted, stop and ask the person how to proceed. Never write a demo by hand.
3. Run the tests the Evidence rows cite, with pytest and no coverage, limited to those test files. Run a sibling repository's tests where that repository runs (for openedx-platform, the Tutor LMS container). A row says Pass only after a run in this session, or when the person says to reuse results already recorded for this PR.
4. Note the supporting docs that already exist for the PR, such as an AI review or a fix report from `fix-up-pr`. They are linked from the GitHub body, not copied into the page.

## What each section holds

| Section | Holds |
| --- | --- |
| Title | `<repo> PR <n>: <short title>` |
| Overview | One line naming the ticket and every sibling PR by full URL. One sentence on the user need. One paragraph on what the PR adds and what a caller sees (the endpoint or UI, what it returns, what it leaves out). Then at most two small SVG diagrams, only where one explains the overall logic, such as the request flow or the data shape. Diagrams go here, never in Evidence. |
| Concern for the reviewer | The single riskiest decision, where it comes from, its alternative and what that would change, and one explicit "Question for you:". Delete the section and its top-bar link when there is no such decision. |
| Manual testing | The showboat demo converted to HTML, with its text, commands and captured output unchanged. |
| Evidence | The acceptance-criteria table, the edge-case table and Known gaps, as `evidence-table-template.md` describes. |
| Decisions made during implementation | Every decision made on the person's behalf, one or two sentences each: what was decided and why. Grouped under headings that name the topic and its importance, such as "Response contract: what clients depend on (high importance)", most important group first. |
| Follow-ups (not in this PR) | Work found on the way that this PR leaves out, and why. Say which parts are inferred from the code and which were reproduced. |
| Footer | The review loops that ran (for example the sol-loop rounds and verdict), the models used, and the attribution line. |

## How to write it

- When the PR already has a description the person has approved, keep its wording and change only the layout. Write new text only where none exists.
- Copy values verbatim: Gherkin, test names, docstrings, code and command output come from their source, never from a summary of what a test claims to do. `evidence-table-template.md` sets the rest of the Evidence rules, including one evidence item per row.
- Write the current state. History such as "This PR replaces...", "based on upstream main", or an earlier draft's wording stays out.
- Keep the page to the template's sections. A fact a reviewer needs goes into the Overview or a decision. Leave out what GitHub or the demo already shows: a file list, a diff tour, a reading order, a CI check list, coverage numbers, an intro paragraph above the tables, a legend of file abbreviations, and a table of manual testing outcomes.
- Follow the writing style in `CLAUDE.md`. Once the page is settled, run `clean-up-text` over the prose you wrote. That excludes Gherkin, docstrings, code and demo output.

## The markdown twin and the GitHub body

The markdown twin follows rule 10 of `html-artifacts`: the same content as the page, saved beside it, and embedded in the page's `markdown-source` script for the download button. Set the button's download name to the twin's file name. The `html-artifacts` "PR writeup" layout does not apply: the template sets the layout.

Give the person this GitHub body text, filled in, and leave any bot-generated block in the existing body, such as the CodeRabbit summary, as it is:

```markdown
## PR Description

This is one of <N> PRs that implement <ticket URL> - there is also <sibling PR URL>.

Please review this by reading the HTML PR Description. You can find supporting docs like the AI review right here, look below.

[HTML PR Description](<attachment URL>)

## Supporting Docs

### AI Review

[Review HTML](<URL>)

[Fix Report](<URL>)
```

GitHub does not render an HTML file, so the person uploads the page as an attachment by dragging it into the PR body editor. Ask them for the attachment URL. Drop the Supporting Docs entries that do not exist.

## Check before delivering

- No `{{` placeholder and no `TEMPLATE:` comment is left. A `{{` that remains must be real content, such as a Django template tag or a `docker ps --format` string.
- Apply the checks at the end of `evidence-table-template.md`.
- Render the page headless as `html-artifacts` describes, at 1280px in light mode and 390px in dark mode: no console errors and no sideways scroll. Every section starts folded. A top-bar link opens only its own section. A "Show code" button opens the modal, and Esc, the close button and a backdrop click each close it.
- Run the `html-artifacts` fidelity check between the page and the twin.

Hand back the paths of the page and the twin, the GitHub body text, and a list of anything not proven or not run.

## Common mistakes

| Mistake | Instead |
| --- | --- |
| Several reviewer concerns as a bullet list | One concern with one question. The other points are decisions. |
| A "met / partly met" status judged by the writer | A Pass, warn or Fail badge from a real test run. |
| Two or more proofs per criterion | The one most direct test. What it leaves uncovered goes under Known gaps. |
| A criterion skipped because the sibling PR proves it | Cite the sibling repository's test, with its test type. |
| A hand-written expected and observed table for manual testing | The showboat demo from `manual-testing`. |
