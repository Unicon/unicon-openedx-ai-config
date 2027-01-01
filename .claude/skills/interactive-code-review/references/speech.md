# Speech

Every reply in a walkthrough is read aloud. Use exactly one of the methods below. Never run two at
once: both voices play together.

## Method 1 (recommended): the Markdown TTS extension for VS Code

Extension id `abhishekshr.markdown-tts`. It speaks each Claude Code reply through Claude Code's
`Stop` hook, with no API key. Checked with version 1.3.3.

Check whether it is installed:

```
code --list-extensions | grep -i markdown-tts
```

If `code` is not on the `PATH` on macOS, run it by its full path:
`/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code`.

One-time setup by the reviewer:

1. Install the extension.
2. Run the VS Code command "Markdown TTS: Show Claude Code Voice Hook Setup" and follow it. It adds
   a `Stop` hook to the Claude Code settings.
3. In VS Code settings, set:
   - `markdownTts.claudeCode.enabled`: `true`
   - `markdownTts.claudeCode.mode`: `always` (the default, `smart`, skips some replies)
   - `markdownTts.voiceSummaryMaxChars`: `3000` (the default, 500, cuts a block explanation short)
   - `markdownTts.voice` and `markdownTts.rate`: the reviewer's own choice. They will listen to
     this voice for hours, so it is worth trying a few. As a starting point, the author of this
     skill uses the macOS voice `Evan (Enhanced)` with `markdownTts.rate` at `2`, a little faster
     than normal speech (the extension's status bar item, bottom right in VS Code, shows it as
     1.2x). The speed can also be changed while it speaks, with the VS Code commands "Markdown
     TTS: Increase Reading Speed" and "Decrease Reading Speed", and the voice from the status bar
     item's right-click menu. Enhanced macOS voices are downloaded in System Settings, Accessibility,
     Spoken Content, System Voice, Manage Voices. Never choose a voice or speed for the reviewer
     without asking.
4. If the same folder is open in several VS Code windows, every window speaks. Turn
   `markdownTts.claudeCode.enabled` off in the workspace settings of all but one.

Ask the reviewer to confirm they heard the first reply. Once confirmed, do not run any other speech
command yourself.

## Method 2 (fallback, macOS only): the `say` command

Only when the reviewer says the extension is not installed, is off, or is silent. After writing
each reply, speak the same text in the background, and keep the text in the chat:

```
say -r 185 "the reply text"
```

Add `-v "<voice name>"` if the reviewer names a voice. Stop a reply that is still speaking with
`killall say` when the reviewer answers before it ends.

## If neither is available

Stop and tell the reviewer. The walkthrough is designed around a voice, and without one it is a
slower way to read a diff. They can decide to go on in text, but that is their call to make, and
the reason should be said plainly.

## Writing for the ear

- Short sentences. One idea each.
- Say identifiers as they are written, in backticks, but do not read long paths or URLs.
- A table is read row by row, left to right, so keep tables small and their cells short.
- Do not put anything in a reply that should not be spoken, such as the progress file's contents.
