# Walkthrough preferences (defaults)

These defaults are a starting point. To change one for yourself, copy the line into
`~/.claude/interactive-code-review-preferences.md` with your own value; that file wins over this
one.

## How an explanation is written

- Short, plain sentences that read well aloud. The text is spoken, so avoid anything that sounds
  bad read out: long paths, symbols, nested brackets.
- Go line by line, in the code's own order, so the reviewer can read each line while it is
  explained. Start each bullet with its line number ("Line 142: ..."). Do not also put a line range
  on a heading above the bullets.
- An explanation longer than the code it explains is too long. Do not restate docstrings, repeat a
  pattern already explained, or add side notes.
- When the code uses a language or framework mechanism the reviewer may not know, explain that one
  mechanism in a sentence or two, the first time it appears.
- Do not say the file name or line range when moving to the next change in the same file. Name the
  file when switching to a new one.
- Do not read import changes aloud. Their blocks are still marked once the turn is acknowledged.
- When a dense expression is hard to follow (a comprehension, a one-line conditional, stacked
  decorators), write it out as plain steps with descriptive names.
- When a check has several cases, a small table of the cases explains it better than prose.
- In a file of user-facing messages, give both the message text and its translator description for
  every entry.
- Draw a small sketch when the code depends on a layout the reviewer cannot see: the page a
  component sits on, a tree of records.

## Tests

- One test per turn, like source blocks. No grouped summary of many tests. The reviewer speeds up
  on their own by saying "next" or reading ahead once they see the pattern.
- For each test: the starting data, the steps in order, and what is asserted. Do not explain which
  code the test protects.
- When a test builds a hierarchy of records, show it as a small tree, with the item the test acts
  on marked. Show it for every such test, even when the tree was shown before.
- When a test relies on data from a fixture or a setup method that the diff does not show, say
  where that data comes from.
- When a test fakes a sequence of events (a concurrent write, a retry), give the sequence as
  numbered steps and say it was read, not run.
- When a test builds a state the real system cannot produce, say so.

## Pace and order

- One block per turn, one whole file at a time, top to bottom.
- Rule-defining files first, tests last.
- Ask the reviewer a question only at a risky spot. Questions slow the review.

## The editor

- Open each file as a before/after diff, not as the plain file.
- Split layout: the diff on the right, `review-progress.md` and `review-notes.md` on the left
  (editor group 2 for the diff; pass `--editor-group 0` to `setup_review.py` for a single group).
- The progress file is a checklist of files with the PR's title under its heading. Blocks are
  tracked behind it and not shown.
- Never read the progress file aloud.

## Reviews by AI

- The AI review runs after the walkthrough, when the reviewer asks, not in the background during
  it.
- The reviewer's notes and the AI review's report stay in separate files.

## Suggestions

- When the reviewer finds a name vague, offer a concrete longer name in the code's own terms.
- When the reviewer asks whether a comment or a test is necessary, answer with the result of a run
  where one is possible, then a two or three row table of options with one pick.
