# Additions for the Open edX workspace

These apply on top of `SKILL.md` and `preferences.md` when the skill runs from this team's
workspace folder.

## Where things are

- Review folders go in `pr-reviews/` in the workspace folder, one per PR (`pr-reviews/pr-<number>/`
  for an upstream PR, `pr-reviews/<fork owner>-pr<number>/` for a PR on a fork). The code review
  skills write their files to `pr-reviews/` too, so a PR's walkthrough and its AI review end up
  side by side.
- Pass `--window` to `setup_review.py` as the name of the workspace folder, since that is the
  folder open in VS Code.
- The ticket is a GitHub issue, linked from the PR. Tickets for platform and frontend work are also
  filed in `openedx/openedx-core`. Save the ticket's acceptance criteria in the review folder as
  `ticket-<number>-extract.md`.
- The related repositories (`openedx-core`, `openedx-platform`, `frontend-app-authoring`, and
  others) are checked out side by side in the workspace folder. Check a claim about another
  repository in its code there.

## How this fits the team's review process

The team requires a human review that reads every changed line, and an AI review besides. This
skill is a way to do the human review. It does not replace the AI review.

- When the PR has the author's AI review and fix report attached, save them in the review folder
  and treat their statements about the code as claims to check at the head.
- After the walkthrough, when the reviewer asks for the AI review, run `backend-code-review` or
  `frontend-code-review` on the walked commit, then compare its findings with the notes as
  `SKILL.md` describes.
- For a second round, `re-review-pr-fixes` is the matching check after the round 2 walkthrough.
- `pr-reading-order` is optional here. The walkthrough goes file by file, so only the map's file
  order is used; skip the map unless the reviewer wants the overview.
- A review comment is the reviewer's own communication. In a draft, mark what you wrote so the
  reviewer can put it in quotes or reword it.
