---
name: manual-testing
description: Use when asked to manually test a pull request, set up a PR for manual testing, follow a PR's testing instructions, record a demo of a PR, or when the user runs /manual-testing with a PR URL, for Open edX repos (edx-platform, openedx-core, frontend-app-authoring) on the local Tutor devstack.
---

# Manual testing of a PR

Command: `/manual-testing <PR URL> [testing instructions]`. The skill runs the PR's code on the local Tutor devstack, tests the PR by hand, and records that testing as a showboat demo: a markdown file of commentary, the commands that were run, and their captured output, which anyone can rerun with `uvx showboat verify`.

`<clones>` is the parent directory of the clone that `~/.virtualenvs/tutor/bin/tutor mounts list` reports for the PR's repo. `<artifacts>` is `<clones>/pr-reviews/<repo>-<n>/manual-testing/`, created with `mkdir -p` before the first file is written. Every file the skill writes goes there. Write the scripts and notes with the file-writing tool, because the shell may have `noclobber` set, which can make `>` and `>>` fail. `<prefix>` is `mt_pr<n>_`. Always pass `gh` the full PR or issue URL, or `--repo`, because the clones' remotes are often forks.

## Local setup

These facts held when the skill was written. Re-check them with the commands shown, and ask the person if one no longer holds instead of guessing.

| What | Value | Check |
| --- | --- | --- |
| Venv with `tutor` | `~/.virtualenvs/tutor`, called as `~/.virtualenvs/tutor/bin/tutor` | `~/.virtualenvs/tutor/bin/tutor --version` |
| Containers | `tutor_main_dev-cms-1`, `-lms-1`, `-authoring-1`, `-mysql-1` | `docker ps --format '{{.Names}}'` |
| Mounted clones | `~/openedx/edx-platform` and `~/openedx/openedx-core` into CMS and LMS, `~/openedx/frontend-app-authoring` into authoring | `~/.virtualenvs/tutor/bin/tutor mounts list` |
| URLs | LMS `http://local.openedx.io:8000`, Studio `http://studio.local.openedx.io:8001`, authoring MFE `http://apps.local.openedx.io:2001/authoring/` | `docker ps` port column |
| Demo course | `course-v1:OpenedX+DemoX+DemoCourse`, the course fixture for any step that needs a course | `CourseOverview.objects.filter(id=...)` in the CMS shell |

Only the mounted clones reach the containers. A worktree or another copy of the repo does not. When the PR's repo has no mounted clone, stop and tell the person that it needs `tutor mounts add` and an image rebuild, and do that only after they say yes. Mounted clones that no PR in step 3 needs stay on their current branch.

Run a Python script in the CMS with:

```bash
docker exec -i tutor_main_dev-cms-1 python manage.py cms shell --no-imports < <script> 2>| <artifacts>/<script name>.stderr.log
```

`--no-imports` and the stderr redirect keep the output down to the script's own prints. `2>|` lets a rerun overwrite the log when the shell has `noclobber` set. When the command exits nonzero, show the last 30 lines of the log.

## Testing and the demo

Test the PR on the devstack with showboat (https://github.com/simonw/showboat), run as `uvx showboat`, and save the demo in `<artifacts>`. Run `uvx showboat --help` to see its commands, and decide yourself how to use them.
