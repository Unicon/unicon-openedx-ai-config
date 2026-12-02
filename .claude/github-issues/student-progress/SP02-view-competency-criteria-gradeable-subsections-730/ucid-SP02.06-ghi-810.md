# [FE] Create the Open edX frontend plugin repository and its package skeleton

GitHub: https://github.com/openedx/openedx-core/issues/810 (#810, OPEN)
Cached: 2026-12-01

## User Story

As the developer of the CBE Student Progress plugin, I want a repository to serve as a starting point for an Open edX frontend plugin package, in order to add plugin widgets to it without first solving repository standards, packaging, and continuous integration.

## Description

This ticket sets up the repository that will hold the frontend package that adds competency progress information to the learner Progress tab in the Learning micro-frontend. The repository now exists as `openedx/frontend-app-competencies`, created from `openedx/frontend-template-application`, so it is a frontend-base application and already has the build, the test setup, and continuous integration. It still carries the template's package name, identifiers, example code, and README. The remaining work is one pull request that gives the package its own name and identifiers, removes the template's examples, and replaces the README. The package registers nothing into any slot at the end of this ticket. The first CBE widgets are a separate ticket, #829, and #828 adds the package to tutor-mfe.

## Acceptance Criteria

- [x] The repository exists in the `openedx` organization as `openedx/frontend-app-competencies`.
- [ ] The package is named `@openedx/frontend-app-competencies`, and the package manifest's repository, homepage, issue tracker, and translations entries point at this repository instead of the template.
- [ ] `catalog-info.yaml` names and describes this repository instead of the template.
- [ ] The application's ID and role name are specific to this package, and no identifier, route, message key, or page title still contains the template's name.
- [ ] The template's example page, example slot, example header widget, and the documentation that only describes how to use the template are removed.
- [ ] The README states what the package is for and how to build and test it locally.
- [ ] Lint, tests, and the build pass in continuous integration on the pull request.

<details>
<summary>Context</summary>

- `openedx/frontend-template-application`: its README's "Getting Started" section lists the steps expected after creating a repository from it, which are the rename and the new application ID and role name in `src/constants.ts`.
- #829 adds the first CBE widgets and their slot registration to this package.
- #828 adds this package to tutor-mfe. It needs a version of the package published to npm, which requires this repository's `Release CI` workflow to be registered on npmjs.com as a trusted publisher for the package.
- This ticket belongs to epic #730.

</details>
