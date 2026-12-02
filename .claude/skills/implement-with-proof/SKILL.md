---
name: implement-with-proof
description: Only invoke manually or when the user asks to "implement with proof".
---

## Use this instead of superpowers or other feature-implementation skillsets

When running this skill, use this skill instead of superpowers (and instead of any other skills designed for feature implementation). Do not use it together with superpowers; do not use this if you have also used superpowers in the same thread - in that case, stop and inform the user.

## Required Information

If the user has not provided the following information, stop and ask the user for it before proceeding.

- Context: Relevant supporting information, such as which project to work in, related docs, related ADRs, github issue, etc.
- Goal: The goal the user wants to achieve with this

## Purpose of collecting evidence

Collecting evidence while implementing has several purposes.

1. Providing proof to the reviewer that the change is correct
2. Self-checking: Continuously testing changes that are done while implementing, collecting evidence and checking it to ascertain correctness.
3. Self-checking: Allowing the agent to test and debug the application as much as makes sense while implementing. The agent should be able to not just check some unit tests but actually run the application end-to-end and test and debug just as a human engineer might.

## Primary Principles

These principles are to be followed throughout the implementation process from the start. They are not an afterthought but should be actively pursued while developing.

- **Excellent maintainability and readability.** AI-generated code can be risky, so it's important that humans can understand it line by line with no trouble at all, and also easily change, test, and fix it. Therefore, pursue extremely high readability and maintainability where it is obvious what code does from looking at it. Readability and maintainability must exceed the status quo in the repo. You need to follow the various important principles for maintainable code. Think of principles such as KISS, small functions, expressive naming, Separation of Concerns, Single Responsibility Principle, SOLID, and so forth. You evaluate which principles should be applied in which situation.
- **Uncompromising security.** Code must be extremely secure. Keep thinking of what may be vulnerabilities or security concerns as you code. If you are not 100% certain of something in this area, ask the user. Security is more important than any other aspect of what you do here. Be exhaustive in ensuring that all changes you make follow OWASP best practices and also do everything possible to avoid any possible vulnerabilities.
- **Cross-repo concerns.** The repositories changed do not exist in isolation. A change has links to existing or planned code (see related issues, epic) in other openedx repositories; for example, changes in openedx-core always need to take openedx-platform into account.
- **Architectural expertise.** Gain an architectural understanding by asking a software-architect subagent questions.

## Steps

### Initial Setup

**Read a version of the ticket that does not include technical details.** If the user's goal is to implement a ticket, often tickets include technical details sections. You shouldn't read this. To avoid this problem:
- Task a subagent with reading the ticket
- The subagent should generate a report that verbatim quotes title, user story and acceptance criteria to you, but does not give you the technical details section.
- The subagent reads the technical details section and extracts only any critical information from it that is imperative for the implementer to know. An example of this would be "The code must follow a certain API response shape: ...". But this must not include implementation details, architecture plans, and so forth. You should be unbiased in how this should be developed so you can make a new plan from scratch. Assume the plan outlined in the technical details section of the ticket is bad and needs to be rethought.

**Set up evidence tables.** Create three evidence tables that will continuously be updated while you work. Table 1 holds every acceptance criteria, copied word for word from the ticket. Table 2 lists every edge case that should be covered by proof. Table 3 lists any other requirements that don't fit in table 1 or 2, including non-functional requirements. If something gets tested or fixed, it belongs in one of the tables. The table columns should detail the AC / requirement / thing to prove, the type of proof, how it is proven, whether the proof is successful (right now tests should all be marked as failing) , and a link to the evidence artifact. Every piece of evidence needs an artifact. That could be a screenshot or a unit test or something else, but it must be located somewhere, whether that's a separate file or a PR commit. The evidence table should hold all evidence collected without filtering.

**Gather insights.** Requirements should already be fleshed out sufficiently to answer most questions yourself, drawing on the ticket description, other issues and PRs, ADRs in the codebase plus the openedx-platform codebase, and so forth. If you have questions about business requirements, you can invoke the business-analyst subagent to ask it. Any question you answer or decision you make should be written down in the final PR description for the human reviewer to review later. If needed, don't be afraid to leave some Open Questions for the reviewer. Architecture questions go to the software-architect subagent. You should invoke the software-architect subagent at least once at the beginning to understand the architectural ramifications of the issue.

### Iteration loop

This loop should run max 5 cycles. It should stop when the Goal the user has given is achieved and all evidence checks are successful. Otherwise, it should stop after 5 cycles and report to the user that it reached its max cycles and whether it reached the goal and whether the checks are successful.

1. **Check status of work.** If some work already has been done (for example if this is not the first loop iteration), identify what is left to do: is not every part of the goal reached yet? Is evidence sufficient? Are evidence checks failing? The rest of the loop finishes, closes this gap. That means for example that when there already unit tests, the iteration doesn't need to set up all unit tests from scrap but instead sets up unit tests that cover whatever is missing or not working.
2. **Set up unit tests.** Create failing tests that will succeed when the feature, change, or fix is implemented correctly. The tests have to cover all acceptance criteria, all related untested functionality that risks being broken by the change, and all important edge cases. Drop tests that are not meaningful or that are duplicates.
3. **Decide on evidence requirements.**
Decide what kinds of tests and evidence collection 1. provide sufficient evidence that the change is correct and 2. provide sufficient evidence to fulfill the purpose: see section "Purpose of collecting evidence".
Besides unit tests, usually we will also want full integration tests covering openedx-core, openedx-platform, and the frontend MFEs working together, with an actual MySQL db running in a container. Of course, for backend changes, we may skip the frontend.
Different issues require different kinds of tests and evidence.
In order to enable continuous self-checking, you need to decide on and set up tools to enable the testing and verification to support it. Unit tests are good of course, but you should also enable yourself to run the application as a human would, take screenshots, post commands against the API, and so forth.
4. **Finish the change and prove it.** Complete the goal the user provided with the smallest change that works. Fix the case that happened, not every case that could. If you are on the default branch, create a branch first. Continuously self-check and get proof for every change you made. See "Proof". Run tests, linters and such in watch mode while you work. Run and debug the application as a human would, and keep recording all the evidence in the evidence tables. In order to avoid confirmation bias - avoid that you create evidence that just confirms the code you wrote and can deliver false positives: either decide on a test or piece of evidence before you write the code for it, as in TDD, or if you check something after the fact, instead of doing that yourself, task a subagent to check it adversarially and include any edge cases it can find. Once you are done 

Stay active from step 1 to step 4. If you end your turn while checks or bots are
pending, the work stops, because nobody will prompt you again.

### Feedback

- Use /write-pr-description to generate the HTML and MD that will later become the PR description.
- Start a separate T3 thread that runs with the latest Fable model on effort level medium.
- Instruct the thread to run /backend-code-review or /frontend-code-review, whichever one is the right one. And it should return its result in HTML and MD via the /html-artifacts skill.
- Wait for the review to be done. It will take a long time, maybe half an hour, so you can check it every few minutes or so.

### Fix Up

- When the review is done, read it. Decide what to fix and where to push back.
- See whether the PR CI pipeline is green. If not, the failures become items to fix as well.
- Run the iteration loop once more, but this time cap it at 2 loop cycles. Its task is now to fix the PR without breaking anything, and also still accomplishing the goal the user gave. Use new evidence tables for the fixes (don't overwrite the previous ones).
- If the fixing does not succeed, stop and ask the user. If it succeeds, take the fix evidence tables and generate a fix report. The fix report is a markdown file with only one table. That table is for the most part a copy of the fix evidence tables, but it only has one row per fix or change, with one evidence item selected, the rest is dropped. On items that you pushed back on, instead of the fix, explain why you pushed back.
- Update the PR Description HTML and MD as needed after the fixes (make sure that it's clear what is a fix that was after the review, rather than an original change).

### PR ready

- As PR description, use `gh` to attach the PR Description HTML, the AI Code Review HTML, and the fix report.

## Proof

Proof is evidence you observed yourself in this session: command output, a
reproduction, a screenshot. A proof is only valid if it survives as an actual artifact linked to an evidence table in a file: it could be a piece of code, a commit, a screenshot, or anything else. Use the most direct proof the change allows:

- Reproduce the original failure, apply the fix, then watch the same
  reproduction pass.
- Run the checks that the repo's CI runs (typecheck, lint, tests).
- Add one focused test that fails without the fix, when the behavior has none
  and the repo has a test setup.
- For UI and runtime behavior, run the app and look at the change. Green mocked
  tests do not prove that the user experience works. Attach screenshots to the
  PR when they help and you have a way to upload them.
- For backend changes, use not just unit tests but also integration tests using a throwaway MySQL database container, and curl commands against API endpoints.
- Test all involved repositories together. For frontend behavior, that means determining the backend branches of openedx-core and openedx-platform that belong to the frontend feature - if you are not sure, pause to ask the user which ones. Check out those branches. For the backend, that means checking out the relevant branches of openedx-core and openedx-platform together, and running them together for testing, with openedx-core installed in openedx-platform (via pip e and tutor mounts).
- For backend behavior, exercise the backend code via the django shell, curl commands, and other methods to test it while it's actually running.
- Run curl commands against the API endpoints.
- Where helpful, you can use Showboat https://github.com/simonw/showboat as a tool to create some of this evidence.

This list is not exhaustive. Different changes need different types of tests and evidence for verification. Decide what type of tests and evidence you need and then generate it.

Even if a testing or verification layer that you need does not have a precedent in the code - for example if you need screenshots but have no setup for creating screenshots - set this up as you go along.

When you cannot find a way to prove a change, you do not have full confidence.
Ask the user.
