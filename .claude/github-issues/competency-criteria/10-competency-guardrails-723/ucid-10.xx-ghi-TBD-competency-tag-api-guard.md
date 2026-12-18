# [BE - Follow-up] Block competency tag associations that have no rule

GitHub: not filed yet (follow-up to https://github.com/openedx/openedx-core/issues/784)
Drafted: 2026-12-18

> [!NOTE]
> This ticket was drafted by an AI (Claude Fable 5.2). Mary Gwozdz reviewed and approved it.

This is a low-priority follow-up. Studio hides the controls for adding and removing competency tags (#784), so an author cannot do this in the tag drawer. A direct API call still can, and so can a course import.

## Problem

For MVP, a competency tag is meant to be on a piece of content only because a competency rule (competency criterion) puts it there. Creating a rule on the Competency Management page tags the gradeable subsection, and removing the rule also removes the tag association (ObjectTag). A competency tag is not meant to work as a plain tag.

The tagging REST API does not know this. It is the API the Studio tag drawer calls to set the tags of one piece of content, and it accepts a tag from a competency taxonomy like any other tag. No check on the backend refuses it.

Through that API, a caller with permission to tag content can today:

- Tag a subsection with a competency when no rule exists for it.
- Tag content that can never have a rule, such as a unit, a component, or an item in a content library. Libraries are not supported for competencies in the MVP.
- Remove a competency tag that a rule depends on.

A competency tag on a library item would also be copied, as a read-only tag with no rule behind it, into every course run that uses that item.

Course import has the same gap. A course export lists the tags on each piece of content in its tags file, competency tags included, and the import applies them. This ticket assumes #695 and #696 are done, so an export also carries the course's competency rules and an import recreates them. Even then, an export can list a competency tag with no rule for it: an export made before #695, a file edited by hand, or a rule that #696 skips. Importing it leaves the subsection tagged with the competency and no rule behind the tag.

## Acceptance criteria

```gherkin
Scenario Outline: Adding a competency tag through the tagging API is rejected
    Given a tag C in a competency taxonomy
    And <content> that is not tagged with C
    When a request to the tagging API tags that content with C
    Then the request is rejected with a 400 response
    And the message says competency tags are managed through competency rules
    And the content's tags are unchanged

    Examples:
      | content                        |
      | a gradeable course subsection  |
      | a course unit                  |
      | a content library item         |

Scenario: Removing a competency tag through the tagging API is rejected
    Given a subsection S that a competency rule tags with competency C
    When a request to the tagging API removes C from S
    Then the request is rejected with a 400 response
    And S is still tagged with C
    And the rule is unchanged

Scenario: An ordinary tag can still be added to content that has a competency tag
    Given a subsection S that already has competency tag C, put there by a competency rule
    And a tag P in a taxonomy that is not a competency taxonomy
    When a request to the tagging API adds P to S, and the request does not mention C
    Then the request succeeds
    And S now has P
    And S still has C

Scenario: A course import does not leave a competency tag with no rule behind it
    Given a course export whose tags file tags subsection S with competency C and with a tag P that is not a competency
    And the export carries no competency rule for S and C
    And the course being imported into has no rule for S and C
    When the course is imported
    Then the import succeeds
    And S is tagged with P
    And S is not tagged with C
    And the application log records a warning that names S and C

Scenario: Re-importing a course whose export carries both the competency tag and its rule changes nothing
    Given a course in which a competency rule tags subsection S with competency C
    And an export of that course
    And the export's tags file lists C on S
    And the export carries the competency rule for S and C
    When the export is imported back into that same course
    Then S still has C
    And the rule is unchanged
```

## What must not change

- Creating a competency rule still tags its subsection, and removing or archiving a rule still handles the tag as it does today.
- Copying a course into a new course run (#694) and duplicating content (#808) are not affected.
- Course import still applies every tag that is not a competency tag.
- A competency tag whose rule the import recreates (#696) is still applied.
- Reading the tags of a piece of content still returns its competency tags.
- The tagging app in openedx-core still knows nothing about competencies.

## Dependencies

This ticket is written as if these tickets are done. They are prerequisites.

- #784: hides the controls for adding and removing competency tags in Studio.
- #695 and #696: a course export carries competency rules, and a course import recreates them.
- #694: copying a course into a new course run carries its competency rules and tags.
- #808: duplicated content starts with no competency tags.

## Out of scope

- Any frontend change. The controls are already hidden by #784.
- Filtering competency tags out when a library item's tags are copied into a course. Library items should never have competency tags on them in the first place, so this shouldn't be needed.
- Finding or cleaning up competency tags that were already added this way.
