---
name: interactive-code-review
description: Spoken, step-by-step walkthrough of a pull request for a human reviewer. Claude opens each changed block as a diff in VS Code, explains it in short plain sentences that are read aloud, and waits for the reviewer before moving on, while a tracker makes sure no changed line is skipped and a notes file collects the reviewer's findings. Use when the user asks for an interactive code review, a spoken or read-aloud review, a walkthrough of a PR, or to "walk me through" or "go through" a PR, branch, or diff with them, and also for a second round on a PR they already walked through. Not for an AI-only review where Claude reports findings by itself.
---

# Interactive code review

The human reviewer reads every changed line of a pull request, and you keep them company: you open
each change in their editor, say what it does, answer questions, and write down what they decide.
The reviewer is the one reviewing. Your job is to keep them focused and fast through a long diff,
and to make code in a language or framework they know less well easy to follow.

Three things make this work:

- **Speech.** Every explanation is read aloud. A voice is what keeps a tired reviewer attentive at
  line 600 of the twentieth file. Speech is required, not optional.
- **Coverage.** A tracker records every changed block, so the reviewer can trust that a finished
  walkthrough covered every changed line.
- **Checked answers.** When the reviewer asks a question, the answer comes from the code or from a
  run, and you say which.

## Terms

Skip this if you know them.

- **Head:** the commit under review, which is the PR's latest commit when the review is set up.
- **Before side, or base:** the commit the head is compared with. `references/before-side.md` says
  how to choose it.
- **Block:** a run of changed lines in one file, at the head's line numbers. Runs a few lines apart
  are joined into one block.
- **Tracker:** `scripts/progress.py`. It records which blocks the reviewer has acknowledged and
  writes the progress file the reviewer sees.
- **Review folder:** the folder `scripts/setup_review.py` creates for one PR. It holds the before
  side's files, the tracker's state, the progress file, the notes file, and the saved PR context.

## Read these first

1. `preferences.md` next to this file: the default style of the walkthrough.
2. `project.md` next to this file, if it exists: additions for the project this copy is installed in.
3. `~/.claude/interactive-code-review-preferences.md`, if it exists: the reviewer's own preferences.

When they disagree, the later one wins, and anything the reviewer says in the session wins over all
three. When the reviewer states a lasting preference during a walkthrough ("from now on", "note for
next time"), offer to add it to their personal file so the next session starts with it.

## Before the first walkthrough

Check these once per session and tell the reviewer what is missing.

- **Speech.** Read `references/speech.md` and confirm exactly one speech method is on. When there
  is none, do what that file says for that case instead of starting.
- **VS Code** with its `code` command available.
- **macOS, for automatic line jumps.** `scripts/nav.py` moves the editor with keystrokes, which
  needs the Accessibility permission for the app Claude Code runs in. On other systems, or without
  the permission, the script only opens the diff and you tell the reviewer the line number.
- **`git` and `python3`**, plus the `gh` command or another way to read the PR, its description,
  and its earlier review comments.

## Step 1: set up the review

1. **Find out what is under review.** Fetch the PR's head on its own and assert the commit you got
   is the PR's head. Decide the "before" side: read `references/before-side.md`, because a stacked
   branch, a merge of the main branch, or a rebase after an earlier review each need a different
   base, and the wrong one shows the reviewer changes that are not the author's.
2. **Check the head out** in the local checkout, after telling the reviewer the checkout will move
   and what it was on, so they can get back. The diff view shows the working copy, and test runs
   during the walkthrough need it.
3. **Create the review folder** with `scripts/setup_review.py` (see its docstring). Keep all review
   folders together in one place the reviewer picks, one folder per PR, with a `round-2`
   subfolder for a later round so the first round's files stay intact. Pass `--window` with the
   name of the folder open in VS Code, as shown at the end of its window title. The default is
   the folder the script runs from, which may be a different one, and with a wrong name every
   automatic line jump is skipped.
4. **Order the files** in `walkthrough/files.json`: the file that defines the rule or the data
   first, the code that uses it next, tests last. Then run `scripts/progress.py <review folder>`,
   and `scripts/nav.py <review folder> --progress` to open the progress file in the left editor
   group before the first diff opens on the right. If it prints "skipped", the link in the first
   turn is how the reviewer opens it.
5. **Read the context before the first block, not halfway through:** the PR description, the linked
   ticket and its acceptance criteria, and every earlier review and comment on the PR. Save them in
   the review folder (`pr-body.md`, a ticket extract, `prior-reviews.md`). Earlier reviews matter
   most: a note that asks for the opposite of what a previous reviewer requested needs to be a
   deliberate choice.
6. **Learn the project's rules and surroundings.** Answers and notes are only as good as what you
   know about the project, and little of that loads by itself:
   - Look in the repository under review for its rule files (`AGENTS.md`, `CLAUDE.md`,
     `CONTRIBUTING`, the lint and formatter configuration) and read them. They are not loaded
     automatically when the session started in a different folder, and `AGENTS.md` may not be
     loaded at all.
   - Unless `project.md` or the reviewer's personal file already says, ask the reviewer once, in
     one message: where tickets live when the PR does not link one, whether related repositories
     are checked out nearby (so a claim about another repository can be checked in its code), and
     which command or skill runs the project's AI review.
   - Offer to save the answers to their personal file, or to `project.md` when they apply to the
     whole team, so the questions are asked only once.
7. **Open the first turn** with the setup in a few sentences (files, changed lines, the order), a
   short summary of the PR description, and anything in the description the author left as an open
   question for the reviewer. Link the review folder's files as clickable Markdown links, with a
   few words on what each one is: `review-progress.md` (the checklist of files, worth keeping open
   beside the diff), `review-notes.md` (it fills in as notes are recorded), and the saved context
   files. A reviewer new to the skill does not know these files exist or that they can watch
   them. Say once, in this first turn only, that the reviewer can pause at
   any time and read on their own, then say where they got to, and that questioning an explanation
   is welcome. The voice is there for the stretches where attention fades, and a reviewer who only
   listens and says "next" is not reviewing. Then present the first block.

## Step 2: the walkthrough loop

One turn is one block:

1. Run `nav.py <review folder> <file>` when the file changes, then `nav.py <review folder> <file>
   <line>`. If it prints "skipped", say the file and line so the reviewer can go there.
2. Read the block in the file itself. Never describe a file you have not opened, and take every
   name from the file, not from a summary or a sub-agent's report. Read it with line numbers
   shown, and take each line number you say from that output. Never count lines yourself.
3. Explain it in the style `preferences.md` sets, written to be heard.
4. Stop and wait. The reviewer answers with "next", a question, or a note.
5. After they acknowledge the block, mark it with `progress.py <review folder> <block number>`,
   using the number the tracker printed as "Next block". Mark a block when it is acknowledged, not
   when it is presented: the tracker is the reviewer's proof of coverage.

Rules that keep coverage honest:

- A tracker block can be larger than what one turn should hold (a new file is one block). Walk a
  large block one function or one test per turn, and mark it only when all of it is acknowledged.
  Check a block's line range with `progress.py <review folder> --list` before marking it.
- Stay in one file until it is finished, top to bottom, then move to the next file. The reviewer
  can only see the file that is open, so never put two files in one turn, however small.
- Several tiny blocks of the same change inside the open file (a rename, a repeated one-line edit)
  can share a turn.
- The reviewer will often read ahead and say where they got to. Mark everything up to that point,
  do not explain it again, ask once whether the part they read alone raised a note, and go on from
  there.
- If their message arrives while you are still reading, answer the block briefly anyway. If they
  come back after a break, present the last unacknowledged block again and mark nothing until they
  answer.

## Answering questions

The reviewer's notes are built on your answers, so a wrong answer becomes a wrong review comment
under their name.

- **Prefer a run to a reading.** Questions like "is this test needed?", "is this a duplicate?",
  "is this line necessary?", "would the simpler form work?" are settled in seconds by a mutation
  run: make the change (remove the rule, the line, the test's target), run the related tests, note
  which fail, restore with `git checkout -- <file>`. Try a suggested replacement the same way
  before it goes into a note, both on the real code and with the guarded rule removed.
- **Say what an answer rests on.** "Checked against the two callers in this file" or "from reading,
  not run". An answer checked against one path is marked as such, because "that state cannot
  happen" has been wrong when a second path created it.
- **Treat claims as claims.** A docstring's example, the ticket's description of other code, an
  earlier review's statement, the PR description: open the thing they describe before repeating
  them. Read a project rule in full before citing it.
- **Do not size a redesign from reading alone.** Say it is unmeasured, or try it.
- **Correct yourself at once.** When you notice an earlier statement was wrong, say so in the next
  turn, and fix any note that rested on it.
- Check `git status --short` in the checkout before any test run and say so if it is not clean. A
  stray editor keystroke can change the working copy.
- For a yes-or-no question, answer once, in one or two sentences.
- For "should it be X or Y", give a small table of the options with one pick. Keep "no note" as a
  real option: the reviewer drops plenty of small things on purpose.

## The notes file

`review-notes.md` holds what will become the review comment. The reviewer watches it fill in.

- One section per file, in the walkthrough's order, notes in line order, with line numbers at the
  head commit. A "PR as a whole" section holds notes that apply everywhere (a term to change in
  every file is one note there, with a count of its uses).
- Record a note when the reviewer says to, in their words. Give your own view in the chat, and add
  it only when they agree.
- Attribute each note: the reviewer's, yours, or yours with their decision. Say when a suggested
  replacement was tried with a run and when it was not.
- Say a note is recorded only after the write has succeeded.
- When they decide against a note, leave it out and do not raise it again, in this round or the
  next. Keep a short list of those decisions at the bottom of the file or in your memory.
- No recap of the notes when the walkthrough ends, unless they ask.

## Step 3: after the walkthrough

1. Fetch the PR again. If the head moved, compare what was walked with what is there now (same
   patch, or new commits to look at) before anything else.
2. If the reviewer wants an AI review as a second pair of eyes, run the project's review skill or
   command now, on the walked commit. Then show a short table of their notes against its findings:
   which notes it supports, which it contradicts, and what it found that the walkthrough missed.
   The reviewer decides each new finding.
3. Draft a review comment only when asked, from the notes file, and never post it. The reviewer
   posts under their own name and is responsible for the text.

## A second round

When the author pushes fixes, set up a new round in a `round-2` subfolder: the diff is what changed
since the commit the reviewer last reviewed (see `references/before-side.md`). Put the reviewer's
posted comment in `prior-reviews.md`, and in each turn say what changed and which numbered item of
their comment it answers. At the end, list the items with done or not done. When a test was removed,
check whether the review asked for that, and whether its coverage survives elsewhere.
