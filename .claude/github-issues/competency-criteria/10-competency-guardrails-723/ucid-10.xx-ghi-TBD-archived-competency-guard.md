# [BE - Follow-up] Do not tag content with an archived tag

GitHub: not filed yet (follow-up to https://github.com/openedx/openedx-core/issues/895)
Drafted: 2026-12-18

> [!NOTE]
> This ticket was drafted by an AI (Claude Fable 5.2). Mary Gwozdz reviewed and approved it.

This is a low-priority follow-up found in code review. Studio already hides archived tags and archived taxonomies, so an author cannot pick one. The paths below do not go through that screen.

## Problem

Nothing on the backend stops content from being tagged with a tag that is archived, or with a tag whose taxonomy is archived. "Tagging content" here means creating a tag association (an ObjectTag), or reviving an archived one.

The case that brought this up is competency rules. A rule (competency criterion) can be created through the API for a competency whose tag or taxonomy is archived. The request succeeds, tags the subsection with the archived competency, creates live rules and groups for it, and reactivates its archived root group.

The same gap is open on every other path that tags content. These are the paths found by searching openedx-core (at 075ef8de) and openedx-platform (at 21d2b867). The list may not be complete, and the implementer should confirm it.

| Path | Kind |
| --- | --- |
| Tagging one piece of content through the tagging REST API (what the Studio tag drawer calls) | Single request |
| Creating a competency rule through the CBE REST API | Single request |
| Course import, which applies the tags in the course's tags file | Bulk |
| Duplicating or copying and pasting content in Studio, which copies its tags | Bulk |
| Syncing a course block or container from its library original, which copies its tags | Bulk |

## Acceptance criteria

```gherkin
Scenario Outline: Tagging content with an archived tag is rejected
    Given a tag T whose <archived thing> is archived
    And a subsection S that is not tagged with T
    When S is tagged with T through the tagging API
    Then the request is rejected with a 400 response
    And the message says the tag is archived and cannot be applied
    And S's tags are unchanged

    Examples:
      | archived thing |
      | tag            |
      | taxonomy       |

Scenario Outline: Creating a rule for an archived competency is rejected
    Given a competency whose <archived thing> is archived
    And its root group is archived
    And a subsection S that is not tagged with that competency
    When a rule is created through the API that associates S with that competency
    Then the request is rejected with a 400 response
    And the message says the tag is archived and cannot be applied
    And no rule or group is created
    And the root group stays archived
    And S's tags are unchanged

    Examples:
      | archived thing |
      | tag            |
      | taxonomy       |

Scenario Outline: A bulk operation skips an archived tag and applies the rest
    Given a tag T that is archived, and a tag U that is not
    And <source> that carries both T and U
    When <operation>
    Then the operation succeeds
    And the resulting content is tagged with U
    And the resulting content is not tagged with T
    And the application log records a warning that names the content and the skipped tag

    Examples:
      | source                                      | operation                              |
      | a course export whose subsection S          | the course is imported                 |
      | a unit                                      | the unit is duplicated in Studio       |
      | a library block that a course block copies  | the course block is synced             |
```

## What must not change

- A tag association that already exists when its tag is archived is not removed or changed by this ticket. What happens to those on archive is already decided elsewhere.
- Tagging content with a tag that is not archived works as it does today on every path.
- For a competency that is not archived, creating a rule in a new course run still reactivates an archived root group, and creating a rule in a course run whose course-level group is archived is still rejected.
- The tagging app still knows nothing about competencies.

## Out of scope

- Any frontend change. Archived tags and taxonomies are already hidden there.
- Free-text tags, which have no tag row that could be archived.
- Cleaning up content that was tagged with an archived tag before this change.