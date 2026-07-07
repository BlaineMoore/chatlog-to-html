# chatlog-to-html

Turns a webinar chat log (copied to the clipboard) into clean HTML `<ul>` markup ready to paste into WordPress. Supports **Zoom** and **Meetn** chat exports.

## How it works

1. Copy a chat log to the clipboard.
2. An Alfred workflow (hotkey-triggered) passes the clipboard contents to [`dispatch.py`](dispatch.py) as an argument.
3. `dispatch.py` detects whether the text is a Zoom or Meetn export and hands it off to the matching parser.
4. The parser prints an HTML `<ul>` list, one `<li>` per message, with:
   - The speaker's name in bold
   - Continuation lines joined with `<br />`
   - URLs converted to `<a>` links, using any preceding label text as the link text when present
   - Zoom "Reacted to..." lines rendered as an italic `<em>` note

## Files

| File | Purpose |
| --- | --- |
| `dispatch.py` | Entry point. Detects chat format and routes to the right parser. Accepts input as `argv[1]` (how Alfred's "External Script" action passes the clipboard) or via stdin. |
| `zoom_to_html.py` | Parses Zoom's `HH:MM:SS\t From Name : message` format, including multi-line messages and reactions. |
| `meetn_to_html.py` | Parses Meetn's `Name: message` format. |
| `Chat Log to List Items - Zoom.alfredworkflow` | Importable Alfred workflow for Zoom logs. |
| `Chat Log to List Items - Meetn.alfredworkflow` | Importable Alfred workflow for Meetn logs. |

## Usage

### Via Alfred

Import the `.alfredworkflow` file(s), or build your own workflow: a hotkey/keyword step that captures the clipboard, followed by a **Run Script** action set to **External Script**, pointed at `dispatch.py`. Alfred passes the clipboard text in as the script's argument automatically.

### From the command line

```bash
pbpaste | python3 dispatch.py
```

or run a specific parser directly:

```bash
pbpaste | python3 zoom_to_html.py
pbpaste | python3 meetn_to_html.py
```

Output is printed to stdout as HTML, ready to copy into a WordPress post.
