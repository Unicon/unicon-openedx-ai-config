"""Per-block tracker for an interactive code review walkthrough.

python3 progress.py <review folder>            rebuild review-progress.md and print the next block
python3 progress.py <review folder> 3 4        mark blocks 3 and 4 done, then rebuild
python3 progress.py <review folder> --list     print every block with its number, line range, and state

A block is a run of changed lines, at head line numbers. Blocks a few lines apart in one file are joined.
Block numbers are positions in walkthrough/order.json (the reading order), starting at 1. That file is
built from walkthrough/files.json on the first run; to change the file order later, edit files.json and
delete order.json.
"""
import json
import os
import re
import sys

from common import git, load_config

GAP_BETWEEN_JOINED_BLOCKS = 6


def changed_blocks(config):
    """Every run of changed lines, as (path, start, end, changed line count) at head line numbers."""
    diff = git(config['repo'], 'diff', '-U0', '-M', config['base'], config['head'])
    found, old_path, path = [], None, None
    for line in diff.splitlines():
        if line.startswith('--- a/'):
            old_path = line[6:]
        elif line.startswith('+++ b/'):
            path = line[6:]
        elif line.startswith('+++ /dev/null'):
            path = old_path
        hunk = re.match(r'@@ -\d+(?:,(\d+))? \+(\d+)(?:,(\d+))? @@', line)
        if hunk:
            removed = int(hunk.group(1) or 1)
            start, added = int(hunk.group(2)), int(hunk.group(3) or 1)
            end = start + max(added, 1) - 1
            found.append((path, start, end, added + removed))
    return found


def join_nearby_blocks(found):
    joined = []
    for path, start, end, changed in found:
        if joined and joined[-1][0] == path and start - joined[-1][2] <= GAP_BETWEEN_JOINED_BLOCKS:
            previous_path, previous_start, _, previous_changed = joined[-1]
            joined[-1] = (previous_path, previous_start, end, previous_changed + changed)
        else:
            joined.append((path, start, end, changed))
    return joined


def path_of(block_key):
    return block_key.rsplit(':', 1)[0]


def start_line_of(block_key):
    return int(block_key.rsplit(':', 1)[1].split('-')[0])


def reading_order(block_keys, walkthrough_dir):
    order_path = os.path.join(walkthrough_dir, 'order.json')
    if os.path.exists(order_path):
        with open(order_path) as order_file:
            order = json.load(order_file)
        if sorted(order) != sorted(block_keys):
            raise SystemExit('order.json no longer matches the diff (did the base or head change?). '
                             'Differences: ' + ', '.join(sorted(set(order) ^ set(block_keys))))
        return order
    with open(os.path.join(walkthrough_dir, 'files.json')) as files_file:
        file_rank = json.load(files_file)
    missing = sorted({path_of(k) for k in block_keys} - set(file_rank))
    if missing:
        raise SystemExit('files.json is missing changed files: ' + ', '.join(missing))
    order = sorted(block_keys, key=lambda k: (file_rank.index(path_of(k)), start_line_of(k)))
    with open(order_path, 'w') as order_file:
        json.dump(order, order_file, indent=0)
    return order


def main():
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    review_dir = os.path.abspath(sys.argv[1])
    walkthrough_dir = os.path.join(review_dir, 'walkthrough')
    config = load_config(review_dir)
    found = join_nearby_blocks(changed_blocks(config))
    block_keys = [f'{path}:{start}-{end}' for path, start, end, _ in found]
    changed_lines = {key: changed for key, (_, _, _, changed) in zip(block_keys, found)}
    order = reading_order(block_keys, walkthrough_dir)

    state_path = os.path.join(walkthrough_dir, 'progress-done.json')
    done = set()
    if os.path.exists(state_path):
        with open(state_path) as state_file:
            done = set(json.load(state_file))
    arguments = sys.argv[2:]
    for argument in arguments:
        if argument == '--list':
            continue
        block_number = int(argument)
        if not 1 <= block_number <= len(order):
            raise SystemExit(f'There is no block {block_number}; blocks run from 1 to {len(order)}.')
        done.add(order[block_number - 1])
    with open(state_path, 'w') as state_file:
        json.dump(sorted(done), state_file)

    if '--list' in arguments:
        for block_number, key in enumerate(order, 1):
            print(f"{block_number:>4} {'done' if key in done else '    '} {key} ({changed_lines[key]} changed lines)")
        return

    total_lines = sum(changed_lines.values())
    done_lines = sum(changed_lines[key] for key in done)
    percent = round(100 * done_lines / total_lines)
    bar = '█' * (percent // 5) + '░' * (20 - percent // 5)
    # The checklist shows files only. A file is done when every one of its blocks is done.
    blocks_by_file = {}
    for key in order:
        blocks_by_file.setdefault(path_of(key), []).append(key)
    files_done = sum(all(key in done for key in keys) for keys in blocks_by_file.values())
    lines = [f"# {config['name']} review progress (head {config['head'][:8]})", '']
    if config.get('title'):
        lines += [config['title'], '']
    summary_start = len(lines)
    lines += [f'**{percent}% complete** {bar}', '',
              f'- Files: {files_done} of {len(blocks_by_file)} done, {len(blocks_by_file) - files_done} to go',
              f'- Changed lines: {done_lines} of {total_lines} done, {total_lines - done_lines} to go', '',
              '| Done | File | Changed lines |', '| --- | --- | --- |']
    for path, keys in blocks_by_file.items():
        lines_done_in_file = sum(changed_lines[key] for key in keys if key in done)
        mark = '✅' if all(key in done for key in keys) else ('🟡' if lines_done_in_file else '⬜')
        lines.append(f'| {mark} | {path} | {lines_done_in_file} of {sum(changed_lines[key] for key in keys)} |')
    with open(os.path.join(review_dir, 'review-progress.md'), 'w') as progress_file:
        progress_file.write('\n'.join(lines) + '\n')
    print('\n'.join(lines[summary_start:summary_start + 4]))
    for block_number, key in enumerate(order, 1):
        if key not in done:
            print(f'Next block {block_number}: {key} ({changed_lines[key]} changed lines)')
            break
    else:
        print('Next block: none, all done')


main()
