---
name: backend-code-review
description: "Extends the 'code-review-openedx' skill. Review of backend changes by a senior peer. Trigger on a request to review a PR, branch, or diff, or to give a second opinion on a change. It only reports: each finding cites file:line and has a severity label. It never edits code, commits, or pushes. It posts to GitHub only once the developer explicitly requests it and approves the text."
---

# Backend Code Review (Extension of 'code-review-openedx')

A senior peer review for the general backend application within the Open edX ecosystem.
Report each problem and why it is one, and let the developer choose which to act on. This
skill never changes code, commits, or pushes.

This skill runs in the top-level session. Per the Delegation rule in `CLAUDE.md`, whoever
runs it dispatches the sub-agents the parent skill names; it never runs inside a dispatched
sub-agent that would then need to dispatch further.

## Parent skill

This skill manually builds on the sibling `code-review-openedx` skill; Codex and Claude do not load
that skill automatically. Before starting the review, read
[`../code-review-openedx/SKILL.md`](../code-review-openedx/SKILL.md) in full.

Follow the parent skill's review workflow, review-wide rules, evidence requirements,
and finding format. The backend-specific checks below belong to the parent's phase B dispatch
wave (remits B3 to B5) and its phase C verification; they do not replace its general review
requirements.

If the parent skill file is missing or unreadable, stop and tell the user before
reviewing the change.

## In the parent's phase B remits and phase C verification, add the following backend-specific questions:

In addition to the parent's checks in [code-review-openedx](../code-review-openedx/SKILL.md) (give the data-model and
query questions to remit B5, the test questions to remit B4, and the rest to phase C), evaluate the following
detailed questions about this Backend code review and raise any further concerns if prudent

1. Does it adhere to general best practices for this repo's version of Django/Python?
2. Any security issues or vulnerabilities introduced in this pull request?
3. Do all added functions have appropriate, descriptive but concise names?
4. Do all added functions have appropriate, descriptive but concise docstrings? Could they be reworded so that they are
   less verbose if they seem too long?
5. If there are any database changes, do they follow the Open edX database design guidelines?
6. If there are any database changes, are all added database migrations properly documented?
7. If there are any database queries, are they thoroughly, efficiently, and concisely unit tested?
8. If there are any database queries added or changed, are they properly optimized and performant?
9. If there are any database queries added or changed, are they properly secured?
10. If a model field is added, which generic surfaces pick it up without any code naming it: an admin registration
    without an explicit `fields` list, a serializer or form using `__all__`, import/export, `model_to_dict`? Enumerate
    them and check each against what the ticket says may read or write the field.
11. For each new row lock, locking read, or `select_for_update()`, state what it serializes against and whether an
    outer lock or a database constraint already does that work. A lock whose work is already done is a
    `Nit` to remove it; a rule that only a lock enforces, with no constraint behind it, is a row in the invariants
    table, which the parent's B5 remit turns into a `Gap` or a `Nit` recommending a constraint.
12. For each value the change builds from other fields and stores in a bounded column (`max_length`), compare the
    inputs' maximum lengths with the column's; the CI database may reject what the local one silently stores.

Additional Notes:

1. A schema-only migration needs no test of its own. The criterion it serves counts as covered in the parent skill's
   acceptance-criteria table when a behavior test sets and reads the new column or constraint, alongside the
   repository's standard migration check when it has one. A new column that no test touches is a `Gap`, even when
   the migration applies cleanly.

## Complexity measurement

Run `uvx complexipy@8.3.0 <files>` on the `.py` files in the PR diff, leaving out test and migration files. Any
added or modified functions should have a cognitive complexity <= 12.

## Delivering the review

When the review is done, your response in chat is only a link to the cleaned-up file that the
parent's phase D produces, nothing more. When the user asked questions that are an integral part
of the review, the answers are part of the review in that file.
