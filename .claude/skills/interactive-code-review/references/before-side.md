# Choosing and building the "before" side

The walkthrough shows each file as a diff between a "before" commit and the PR's head. The goal is
that the diff shows the author's changes under review and nothing else. `setup_review.py` takes any
commit as `--base`, so the work is in picking or building the right one.

After building, check that the file count and changed-line count look like the PR's own numbers. A
count far above them means the base is wrong.

## Whole PR, first review

Use the merge base of the head and the PR's target branch, not the tip of the target branch:

```
git merge-base <head> <target branch tip>
```

The target branch usually moved after the PR branched. A diff against its tip shows other people's
merged work as if the PR removed it.

## Stacked PR

When the PR is stacked on another open PR, the base is the commit of the lower PR that this branch
actually contains (the merge base with the lower PR's branch), not the lower PR's current tip. If
the reviewer already reviewed the lower PR, leave its commits out. First check which commits belong
to which PR; a size estimate that counts the lower PR's commits as new work is wrong.

## The branch merged the main branch in

A merge of the main branch into the PR branch is usually harmless: use the merge base, which is
then the main-branch commit that was merged. If the merge had conflicts in the PR's own files,
compare the PR's changed lines before and after the merge (added and removed lines only) before
trusting it.

## Second round, no rebase

When the author added commits on top of the commit the reviewer last reviewed, the diff is simply

```
--base <last reviewed commit> --head <new head>
```

## Second round after a rebase or squash

After a rebase, the last reviewed commit is no longer an ancestor of the head, and a plain diff
mixes the author's fixes with everything that changed on the main branch in between. Build a
"before" tree that is the reviewed work replayed on the new base:

```
git merge-tree --write-tree -X ours --merge-base=<old base tip> <last reviewed commit> <new base>
git commit-tree <tree printed above> -p <new base> -m "before side"
git update-ref refs/review/<name>-before <commit printed above>
```

Then pass that ref as `--base`. Two things to check afterwards:

- If the result is an empty diff against the new head, the rebase changed nothing and the round is
  only the commits added after it.
- In a hunk where the PR and the main branch both changed the same lines, `-X ours` keeps the old
  text, and lines from the main branch can end up stranded without their surroundings. Check that
  each "before" file still parses, and tell the reviewer up front which blocks are such leftovers
  and not the author's changes.

## Second round after the author merged the base branch in

When the author merged the target branch, or the lower PR's branch, into the PR branch, the last
reviewed commit is still an ancestor of the head, but a plain diff from it shows everything the
merge brought in. Build the "before" tree as for a rebase above, with the merged-in commit as the
new base.

Where the merge had conflicts, the diff then mixes the author's fixes with text from the other
branch. To find those lines, compare the lines the diff adds with the lines the author's own
commits add (`git diff <last reviewed commit> <last commit before the merge>`). A line that only
the first diff adds came in with the merge. Check that it is identical on the merged-in branch,
and tell the reviewer up front which lines these are, so they can leave them to that branch's own
review.

## Small traps

- `git fetch <remote> main pull/N/head` leaves main first in `FETCH_HEAD`. Fetch the PR ref on its
  own and compare the commit with the head the PR page shows.
- Keep local refs for the base and head (`refs/review/<name>-base`, `-head`) so they survive a
  later force-push.
- Do not use `git stash` inside a temporary worktree; the stash list is shared with the main
  checkout.
- In zsh, do not name a shell variable `path`. It is tied to `PATH`.
