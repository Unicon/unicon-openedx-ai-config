"""Create a review folder for an interactive code review walkthrough.

python3 setup_review.py --repo <checkout> --base <sha> --head <sha> --out <review folder> \
    --name "owner/repo PR 12" --title "the PR's title" [--window <VS Code window name>] [--editor-group 2]

It writes, inside the review folder:
  before/                   each changed file as it was at the base commit (empty for a new file)
  walkthrough/config.json   what the other scripts need
  walkthrough/files.json    the file order for the walkthrough: edit it before the first progress.py run
  review-notes.md           one empty section per file, only if the file does not exist yet
It never checks anything out and never changes the repository.
"""
import argparse
import json
import os
import subprocess

from common import git, is_test_path


def changed_files(repo, base, head):
    """Return (status, old path, new path) for every file the diff touches."""
    files = []
    for line in git(repo, 'diff', '--name-status', '-M', base, head).splitlines():
        parts = line.split('\t')
        status = parts[0][0]
        old_path = parts[1]
        new_path = parts[2] if status in ('R', 'C') else parts[1]
        files.append((status, old_path, new_path))
    return files


def write_before_side(repo, base, files, review_dir):
    """Copy the base version of every changed file into before/, empty when the file is new."""
    for status, old_path, new_path in files:
        before_path = os.path.join(review_dir, 'before', new_path)
        os.makedirs(os.path.dirname(before_path), exist_ok=True)
        content = b''
        if status not in ('A', 'C'):
            content = subprocess.run(['git', '-C', repo, 'show', f'{base}:{old_path}'],
                                     capture_output=True, check=True).stdout
        with open(before_path, 'wb') as before_file:
            before_file.write(content)


def default_file_order(files):
    """Source files in diff order, then test files, so the rules are read before their tests."""
    paths = [new_path for _, _, new_path in files]
    return [p for p in paths if not is_test_path(p)] + [p for p in paths if is_test_path(p)]


def write_notes_skeleton(notes_path, config, ordered_paths):
    lines = [f"# {config['name']} review notes", '',
             f"Line numbers are at head {config['head'][:8]}. Walked through from base {config['base'][:8]}.", '',
             '## PR as a whole', '']
    for path in ordered_paths:
        lines += [f'## {path}', '']
    with open(notes_path, 'w') as notes_file:
        notes_file.write('\n'.join(lines))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--repo', required=True, help='path of the local checkout')
    parser.add_argument('--base', required=True, help='commit, ref, or tree for the "before" side')
    parser.add_argument('--head', required=True, help='commit or ref under review')
    parser.add_argument('--out', required=True, help='review folder to create')
    parser.add_argument('--name', required=True, help='short name of the review, e.g. "owner/repo PR 12"')
    parser.add_argument('--title', default='', help="the PR's title, shown in the progress file")
    parser.add_argument('--window', default=None,
                        help='name of the VS Code window to drive, as its title ends after the dash; '
                             'default is the name of the current folder')
    parser.add_argument('--editor-group', type=int, default=2,
                        help='editor group the diff opens in (2 is the right side of a split); 0 leaves focus alone')
    args = parser.parse_args()

    repo = os.path.abspath(args.repo)
    review_dir = os.path.abspath(args.out)
    base = git(repo, 'rev-parse', '--verify', f'{args.base}^{{commit}}').strip()
    head = git(repo, 'rev-parse', '--verify', f'{args.head}^{{commit}}').strip()
    files = changed_files(repo, base, head)
    if not files:
        raise SystemExit('The diff between base and head is empty.')

    os.makedirs(os.path.join(review_dir, 'walkthrough'), exist_ok=True)
    write_before_side(repo, base, files, review_dir)
    open(os.path.join(review_dir, 'walkthrough', 'empty'), 'w').close()

    config = {'repo': repo, 'base': base, 'head': head, 'name': args.name, 'title': args.title,
              'window': os.path.basename(os.getcwd()) if args.window is None else args.window,
              'editor_group': args.editor_group,
              'deleted_files': [new_path for status, _, new_path in files if status == 'D']}
    with open(os.path.join(review_dir, 'walkthrough', 'config.json'), 'w') as config_file:
        json.dump(config, config_file, indent=1)
    ordered_paths = default_file_order(files)
    with open(os.path.join(review_dir, 'walkthrough', 'files.json'), 'w') as files_file:
        json.dump(ordered_paths, files_file, indent=0)
    notes_path = os.path.join(review_dir, 'review-notes.md')
    if not os.path.exists(notes_path):
        write_notes_skeleton(notes_path, config, ordered_paths)

    print(f'Review folder: {review_dir}')
    print(f'{len(files)} changed files, base {base[:8]}, head {head[:8]}')
    checked_out = git(repo, 'rev-parse', 'HEAD').strip()
    if checked_out != head:
        print(f'WARNING: the checkout is at {checked_out[:8]}, not the head {head[:8]}. '
              'The diff view shows the working copy, so check the head out before the walkthrough.')
    dirty = git(repo, 'status', '--short').strip()
    if dirty:
        print('WARNING: the working copy has local changes:\n' + dirty)
    print('Next: put walkthrough/files.json in reading order, then run progress.py on the review folder.')


main()
