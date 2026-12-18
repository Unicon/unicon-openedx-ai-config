# [BE - Follow-up] Fix performance of taxonomy and tag archive

GitHub: not filed yet (follow-up to https://github.com/openedx/openedx-core/issues/895)
Drafted: 2026-12-18

> [!NOTE]
> This ticket was drafted by an AI (Claude Fable 5.2). Mary Gwozdz reviewed and approved it.

This is a follow-up found in code review of this PR nattynerdy/openedx-core#4 for #895, not a new feature, so it has no user story and no Gherkin scenarios. It changes nothing an author or learner sees. It is done when the checklist at the bottom is met.

## Problem

Ticket #895 archives every rule (competency criterion) and group of a competency when the competency's tag, or its whole taxonomy, is archived. The implementation under review (currently nattynerdy/openedx-core#4, not merged) does that work inside the request that archives the taxonomy, one competency at a time, and writes each group and each rule one row at a time.

Measured on that branch at commit 075ef8de, on SQLite, by archiving a taxonomy in which every competency has the smallest possible tree (one root group, one course-level group, one bottom-tier group, one rule):

| Competencies with rules | Queries in the one request |
| --- | --- |
| 1 | 39 |
| 10 | 372 |
| 50 | 1,852 |
| 200 | 7,402 |

That is 37 queries for each competency with rules, and the count grows in a straight line. A larger tree costs more: each extra rule in a competency adds 5 queries (measured with 1, 5, and 10 rules per bottom-tier group). Before #895, archiving a taxonomy was a single UPDATE.

Where the 37 queries go, for one competency with the smallest tree:

| Queries | What they do |
| --- | --- |
| 9 | read groups |
| 7 | read tag associations |
| 6 | open and release 3 savepoints |
| 4 | read rules, the rule profile, and the tag |
| 4 | write 3 groups and 1 rule as archived, one row per query |
| 4 | write 1 history row for each of those |
| 2 | lock and archive the tag association |
| 1 | lock the competency's tag row |

All of this runs in one database transaction. That transaction holds a lock on the taxonomy's row from the start, and takes a lock on the tag row of each competency as it goes, and releases none of them until the end. The following is reasoned from the code and was not run, because MySQL was not available: on MySQL, adding any tag from that taxonomy to any content has to wait until the whole archive finishes, and a wait longer than the lock timeout (50 seconds by default) fails.

Archiving a single tag that has sub-tags runs the same per-competency work for the tag and each archived sub-tag. It does not hold the taxonomy's row lock, and a tag's sub-tree is usually far smaller than a taxonomy, so it is the lesser concern. It was not measured separately.

## Why now

Competency taxonomies can be large: the Lightcast taxonomy has 4,269 tags. Only competencies that have rules cost anything, but that number only grows, because rules are copied on every course copy. If half of those tags had rules with the smallest tree, one archive would run about 79,000 queries in a single web request (37 x 2,135, extrapolated from the measurements above).

Archiving a whole taxonomy that has learner progress is a rare administrator action, which is why Mary doesn't think this should block #895.

## What must not change

Everything #895 specifies for these two paths stays as it is:

- Every rule and group of each affected competency ends up archived, and none is deleted.
- Each archived row still gets its history row.
- Learner progress is untouched.
- Tag associations that only the archived rules use are still locked and archived.
- The content objects whose tags were archived are still sent to the search index.

## Keep if possible

#895 has an acceptance criterion for failures: a failure while archiving one competency's tree leaves that tree as it was, logs a warning that names the group the work started from, and does not stop the other competencies or the archive itself. A database error such as a deadlock still fails the archive.

We would rather keep this requirement as it is. But keeping each competency's failure separate is part of what the current cost pays for (the savepoints), so it may be what stands in the way. If the performance problem cannot be fixed without changing it, for example to one failure undoing the whole batch, then it can change. In that case the PR description says what changed and why keeping it was not possible, and #895's failure scenario is updated to match before the PR merges.

## Options to weigh

> [!WARNING]
> **These ideas were written by an AI (Claude Fable 5.2) from reading the code and the measurements above. None has been tried.** They are a starting point, not a design. The implementer should use their own judgment, and may find that a different approach is better.

- Write each competency's groups and rules in bulk: one UPDATE and one bulk history insert per model, in place of one save per row. The history library already has `bulk_update_with_history`.
- Read each competency's tree in fewer queries. Today it takes 9 reads of the group table for a tree of three groups.
- Use one savepoint per competency where there are three today.
- Shorten how long the taxonomy's row lock is held, for example by archiving the trees in a background task after the taxonomy archive commits. This one changes when the rules become archived, so it would need its own answer for what a reader sees in between and for what happens when the task fails.

## Done when

- [ ] For one competency, the number of queries no longer grows with the number of rules and groups in its tree. Today each extra rule adds 5.
- [ ] The number of queries for each competency with rules is lower than today's 37 for the smallest tree, and the PR description states the new number.
- [ ] A test pins that number for a taxonomy archive, and another for the archive of a tag with sub-tags, so a later change cannot raise it unnoticed.
- [ ] The PR description records how long a taxonomy archive takes on MySQL for 200 and for 2,000 competencies with rules, before and after the change.
- [ ] The existing tests for #895's tag and taxonomy archive paths pass with no change to what they assert. The one exception is the failure tests, when the PR has to change that behavior as described above.
- [ ] The change has an Axim architecture review, because it touches the locking that #895 introduced.

## Out of scope

- Any change to what is archived or deleted.
- The cleanup that runs when a single tag association is archived, such as when an author deletes a subsection.
- Rejecting a new rule under a tag or taxonomy that is already archived. That is a separate ticket.

## Dependencies

- Blocked by #895's archive-path PR (currently nattynerdy/openedx-core#4, which is itself waiting on openedx/openedx-core#1000). This ticket changes code that PR adds.
