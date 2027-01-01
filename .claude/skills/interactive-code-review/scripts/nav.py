"""Open one changed file as a diff in VS Code, and optionally jump to a line.

python3 nav.py <review folder> <repo-relative file>          open the file as a before/after diff
python3 nav.py <review folder> <repo-relative file> <line>   go to that line in the diff already open
python3 nav.py <review folder> --progress                    open review-progress.md in the first editor group
python3 nav.py ... --dry-run                                 print what would run, send nothing

Call it once without a line when switching files, then once with the line. Call it with --progress
once, before the first diff is opened, so the progress file sits on the left and the diff on the right.

On macOS the jump is done with keystrokes (Control-G, the line number, Return), which needs the
Accessibility permission for the app that runs this script. Every keystroke is sent only right after a
check that VS Code is the frontmost app and its front window is the expected one, because a keystroke
that lands anywhere else types into whatever is in front. When a check fails, nothing is typed and the
script says so: tell the reviewer the line number instead. On other systems the script only opens the
diff and prints the line number.

The keystroke that picks an editor group (Command-1, Command-2) only works while the keyboard focus is
in an editor. A chat panel that has the focus swallows it, and the file then opens in whichever group
was used last. So before that keystroke the script opens a small file, walkthrough/focus-editor.txt,
which moves the focus into an editor, and closes it again once the window's title shows it.
"""
import os
import shutil
import subprocess
import sys

from common import git, load_config

MAC_CODE_BINARY = '/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code'
FOCUS_FILE_NAME = 'focus-editor.txt'

GUARD = '''
on guardOk(needle, windowSuffix)
  tell application "System Events"
    set frontApp to name of first application process whose frontmost is true
    if frontApp is not "Code" then return false
    set t to name of front window of process "Code"
  end tell
  -- With no editor open, the window's title is the bare window name, without the dash before it.
  if windowSuffix is not "" and t does not end with windowSuffix and ("— " & t) is not windowSuffix then return false
  if needle is not "" and t does not contain needle then return false
  return true
end guardOk
'''

ACTIVATE_WINDOW = '''
tell application "Visual Studio Code" to activate
delay 0.4
if "{suffix}" is not "" then
  tell application "System Events" to tell process "Code"
    repeat with w in windows
      if name of w ends with "{suffix}" or ("— " & name of w) is "{suffix}" then
        perform action "AXRaise" of w
        exit repeat
      end if
    end repeat
  end tell
end if
delay 0.3
if not guardOk("", "{suffix}") then return "skipped: VS Code or the expected window is not in front"
return "ok"
'''

# Waits for the front window's title to show the file, which is how the script knows an opened file has arrived.
WAIT_FOR_TITLE = '''
repeat 25 times
  if guardOk("{name}", "{suffix}") then return "ok"
  delay 0.2
end repeat
return "skipped: {name} did not come to the front"
'''

# Closes the focus file, which must be the active editor, then checks that it is gone. If it is still
# there, the Command-W went somewhere else, so the keyboard focus is not in the editor.
CLOSE_FOCUS_FILE = '''
if not guardOk("{name}", "{suffix}") then return "skipped: {name} is not the active editor"
tell application "System Events" to keystroke "w" using command down
repeat 15 times
  delay 0.2
  if not guardOk("{name}", "{suffix}") then return "ok"
end repeat
return "skipped: the keyboard focus is not in an editor; close {name} yourself"
'''

FOCUS_GROUP = '''
if not guardOk("", "{suffix}") then return "skipped: VS Code or the expected window is not in front"
tell application "System Events" to keystroke "{group}" using command down
delay 0.3
return "ok"
'''

GO_TO_LINE = '''
delay 0.3
if not guardOk("{name}", "{suffix}") then return "skipped: go to line {line} yourself"
tell application "System Events" to keystroke "g" using control down
delay 0.3
if not guardOk("", "{suffix}") then return "skipped after Control-G: go to line {line} yourself"
tell application "System Events" to keystroke "{line}"
delay 0.2
if not guardOk("", "{suffix}") then return "skipped before Return: go to line {line} yourself"
tell application "System Events" to key code 36
return "ok"
'''


def run_applescript(body, dry_run):
    if dry_run:
        print(GUARD + body)
        return 'dry run'
    result = subprocess.run(['osascript', '-e', GUARD, '-e', body], capture_output=True, text=True)
    return (result.stdout or result.stderr).strip()


def find_code_binary():
    return shutil.which('code') or (MAC_CODE_BINARY if os.path.exists(MAC_CODE_BINARY) else None)


def focus_editor_group(review_dir, suffix, group, code_binary, dry_run):
    """
    Bring the VS Code window to the front and put the keyboard focus in editor group ``group``.

    Return "ok", or a message that starts with "skipped" when a step could not be done. With group 0 the
    window is only brought to the front.
    """
    result = run_applescript(ACTIVATE_WINDOW.format(suffix=suffix), dry_run)
    if result.startswith('skipped') or group <= 0:
        return result
    # Opening a file moves the keyboard focus into an editor, wherever it was before.
    focus_path = os.path.join(review_dir, 'walkthrough', FOCUS_FILE_NAME)
    if not os.path.exists(focus_path):
        with open(focus_path, 'w') as focus_file:
            focus_file.write('nav.py opens this file for a moment to move the keyboard focus into an editor.\n')
    if dry_run:
        print(f'{code_binary} --reuse-window {focus_path}')
    else:
        subprocess.run([code_binary, '--reuse-window', focus_path], check=True)
    for script in (WAIT_FOR_TITLE, CLOSE_FOCUS_FILE):
        result = run_applescript(script.format(name=FOCUS_FILE_NAME, suffix=suffix), dry_run)
        if result.startswith('skipped'):
            return result
    return run_applescript(FOCUS_GROUP.format(suffix=suffix, group=group), dry_run)


def open_progress_file(review_dir, dry_run):
    """Open review-progress.md in the first editor group, which is the left one in a split layout."""
    config = load_config(review_dir)
    progress_path = os.path.join(review_dir, 'review-progress.md')
    suffix = f"— {config['window']}" if config.get('window') else ''
    code_binary = find_code_binary()
    if code_binary is None or not os.path.exists(progress_path) or '"' in suffix or '\\' in suffix:
        print(f'skipped: open {progress_path} yourself')
        return
    if sys.platform == 'darwin':
        result = focus_editor_group(review_dir, suffix, 1, code_binary, dry_run)
        print(result)
        if result.startswith('skipped'):
            # Without the keystroke the file would open in whichever group has the cursor, maybe over the diff.
            print(f'Open {progress_path} yourself')
            return
    command = [code_binary, '--reuse-window', progress_path]
    if dry_run:
        print(' '.join(command))
        return
    subprocess.run(command, check=True)
    if sys.platform == 'darwin':
        # The code command returns before the file is open. A call that follows at once would otherwise
        # change the group while this file is still on its way.
        run_applescript(WAIT_FOR_TITLE.format(name='review-progress.md', suffix=suffix), dry_run)


def main():
    arguments = [a for a in sys.argv[1:] if a != '--dry-run']
    dry_run = '--dry-run' in sys.argv
    if len(arguments) == 2 and arguments[1] == '--progress':
        open_progress_file(os.path.abspath(arguments[0]), dry_run)
        return
    if len(arguments) not in (2, 3):
        raise SystemExit(__doc__)
    review_dir, relative_path = os.path.abspath(arguments[0]), arguments[1]
    line = arguments[2] if len(arguments) == 3 else None
    if line is not None and not line.isdigit():
        raise SystemExit('The line must be a number.')
    config = load_config(review_dir)
    on_mac = sys.platform == 'darwin'
    suffix = f"— {config['window']}" if config.get('window') else ''
    file_name = os.path.basename(relative_path)
    if '"' in suffix or '"' in file_name or '\\' in suffix or '\\' in file_name:
        raise SystemExit(f'Cannot drive the editor for this name; open {relative_path} at line {line} by hand.')

    if line is None:
        before_path = os.path.join(review_dir, 'before', relative_path)
        after_path = os.path.join(config['repo'], relative_path)
        if relative_path in config.get('deleted_files', []):
            after_path = os.path.join(review_dir, 'walkthrough', 'empty')
        for path in (before_path, after_path):
            if not os.path.exists(path):
                raise SystemExit(f'Missing {path}')
        code_binary = find_code_binary()
        if code_binary is None:
            raise SystemExit(f'No "code" command found. Open the diff by hand: {before_path} against {after_path}')
        if on_mac:
            print(focus_editor_group(review_dir, suffix, int(config.get('editor_group', 0)), code_binary, dry_run))
        command = [code_binary, '--reuse-window', '--diff', before_path, after_path]
        if dry_run:
            print(' '.join(command))
            return
        subprocess.run(command, check=True)
        if on_mac:
            # Wait for the diff to arrive, so a line jump that follows at once finds it.
            run_applescript(WAIT_FOR_TITLE.format(name=file_name, suffix=suffix), dry_run)
        return

    if not on_mac:
        print(f'skipped: go to line {line} yourself')
        return
    print(run_applescript(GO_TO_LINE.format(name=file_name, suffix=suffix, line=line), dry_run))
    if not dry_run:
        # A stray keystroke can edit the working copy, so report any change to the file right away.
        changed = git(config['repo'], 'status', '--short', '--', relative_path).strip()
        if changed:
            print(f'WARNING: the working copy of this file has changed: {changed}')


main()
