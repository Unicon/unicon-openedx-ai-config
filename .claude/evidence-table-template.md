# Evidence table template

The Evidence section of a PR description proves each acceptance criterion and each edge case with one test. It has three parts, in this order: an acceptance-criteria table, an edge-case table, and a Known gaps list. The HTML shape is in `.claude/pr-description-template.html`. This file says what goes in each cell and how to fill it without introducing errors.

## The two tables

Both tables have the same seven columns. Only the first column differs.

| Column | Acceptance-criteria table | Edge-case table |
| --- | --- | --- |
| 1 | Gherkin criteria | Edge case |
| 2 | Name of test proving it | same |
| 3 | Docstring of test | same |
| 4 | Test code | same |
| 5 | File and line number | same |
| 6 | Test type | same |
| 7 | Test passing? | same |

Keep the `colgroup` widths from the template (27%, 16%, 17%, 8%, 14%, 10%, 8%). The table breaks out wider than the text column on purpose, so the last column is not cut off.

## Rows

- **Acceptance criteria:** one row per Gherkin scenario in the ticket, in the ticket's order, numbered `AC1`, `AC2`, and so on. A `Scenario Outline` is one row; its `Examples` table stays inside the steps. Row ids are `ac1`, `ac2`, so other parts of the page can link to `#ac3`.
- **Edge cases:** one row per edge case from the ticket's required test list, then one row per edge case the PR's own decisions create (for example, a pagination rule or a query-count guarantee). Number them `Edge case 1`, `Edge case 2`, with row ids `edge-1`, `edge-2`. Write each edge case as one complete sentence that states the behavior, such as "A live criterion whose ObjectTag is archived is left out."

Use exactly one test per row. Pick the most direct proof of the row's point: the test whose assertions check that exact behavior, at the highest layer that checks it (an integration test over a view test, a view test over an API test, when they assert the same thing). The same test may prove two rows. When no single test covers all of a row, pick the closest one and say what is uncovered under Known gaps.

## Cells

### Column 1: the criterion

Copy the Gherkin verbatim from the ticket: same words, same punctuation, same indentation. Never paraphrase, fix typos, or reflow it. Show only the `Scenario:` (or `Scenario Outline:`) line in `p.scenario`. Put every line after it, the Given, When, Then and And lines and any Examples table, in the collapsed `Steps` details as `pre.gherkin`. Parse the scenarios from the ticket body with a script rather than retyping them, and check the count against the ticket.

### Column 2: test name

Write the name as pytest would address it inside its file: `test_name` for a module-level function, `ClassName.test_name` for a method. Take it from the source, not from memory.

### Column 3: docstring

Copy the docstring verbatim (`ast.get_docstring(node, clean=True)`) into the collapsed `Docstring` details as `pre.doc`. When the test has none, write `<span class="none">No docstring.</span>`. Never write a docstring for a test that has none.

### Column 4: test code

Use a `Show code` button, not inline code. The button's `data-code` key is `<file name>:<line>`, and it opens the shared modal. Add one entry per key to the `code-sources` JSON script: `name` (column 2), `label` (column 5 text), `url` (column 5 link), and `code`. The code runs from the test's first decorator through its last line, copied from the file at the linked commit. JSON-encode the entries and replace `</` with `<\/` so a code line cannot close the script tag.

### Column 5: file and line number

Link to the file at a full commit SHA, never a branch name, so the line stays correct after later pushes: `https://github.com/<owner>/<repo>/blob/<sha>/<path>#L<line>`. The line is the `def` line (`node.lineno`), not the decorator line. The link text is `<path>:<line>`, with `<wbr>` after each `/` so long paths wrap. Use the SHA of the commit the PR head points at, in the repo the branch lives in (often a fork). Read the code from a local checkout at that same commit.

### Column 6: test type

Name the type in the summary of a collapsed details block, and explain it inside in one or two sentences: what runs (Python API only, HTTP through the view, or the host platform with real enrollments), which database it uses locally and in CI, and where it runs if CI does not run it. Use one fixed explanation per type, word for word the same in every row. Typical types:

- openedx-core API test: calls the Python API against a real Django database, without HTTP. SQLite locally, MySQL 8 in openedx-core's CI.
- openedx-core view test: sends HTTP requests through DRF's test client, so routing, authentication, permissions and serializers run.
- openedx-platform integration test: runs in the platform's LMS test settings with the PR's openedx-core branch installed. Link the platform PR, and say where the tests passed when openedx-core's CI does not run them.

Evidence that is not a test, such as a step of the showboat demo, can stand in when no test proves the point. Then column 2 names the demo step and links it, and columns 3 to 5 say `Not a test.`

### Column 7: test passing?

Use a badge: `badge ok` "Pass", `badge warn` "Pass, but <what it does not check>", or `badge bad` "Fail". The badge reports a real run of that test in this session (or the results already recorded for this PR when the user says not to rerun). Never mark a test Pass without that result. When a test could not be run, for example because the sibling repository's environment is unavailable, use `badge warn` "Not run". A `warn` badge needs a matching Known gaps line that says why.

## Known gaps

List what the tables do not prove, one complete sentence each: a row whose test passes without checking the contents, a row covered only in part, a test never seen failing. Write "None." when there is nothing.

## Markdown twin

The page's `markdown-source` holds the same tables as GitHub markdown, one row per line:

```text
| Gherkin criteria | Name of test proving it | Docstring of test | Test code | File and line number | Test type | Test passing? |
| --- | --- | --- | --- | --- | --- | --- |
| AC1: Scenario: <line><details><summary>Steps</summary><pre><steps></pre></details> | `<name>` | <details><summary>Docstring</summary><pre><doc></pre></details> | <details><summary>Code</summary><pre><code></pre></details> | [`<path>:<line>`](<url>) | <details><summary><type></summary><explanation></details> | Pass |
```

Inside a cell, HTML-escape the text, write `|` as `&#124;` and each newline as `&#10;`, so a row stays on one line.

## Generate it with a script

Build the tables with a script, not by hand, so names, docstrings, code and line numbers come from the source:

```python
import ast

def tests_in(path):
    """Map each test's def line to its name, docstring and source, decorators included."""
    source = path.read_text()
    lines = source.splitlines()
    found = {}

    def visit(node, prefix=""):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.ClassDef):
                visit(child, prefix + child.name + ".")
            elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                start = min([d.lineno for d in child.decorator_list] + [child.lineno])
                found[child.lineno] = {
                    "name": prefix + child.name,
                    "doc": ast.get_docstring(child, clean=True),
                    "code": "\n".join(lines[start - 1:child.end_lineno]),
                }

    visit(ast.parse(source))
    return found
```

Keep the choice of test per row as a map from row number to `(file, def line)`, and assert every pick exists in `tests_in()` before rendering.

## Check before delivering

- The number of AC rows equals the number of scenarios in the ticket, and each first column matches the ticket text exactly.
- Every `data-code` key has a `code-sources` entry, and every link opens at the `def` line.
- Every `warn` or `bad` badge has a Known gaps line.
- Every `Show code` button opens the code of the test its row names. The page-level render checks are in the `write-pr-description` skill.
