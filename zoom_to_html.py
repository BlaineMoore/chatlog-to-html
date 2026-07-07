import subprocess
import re

# Read the Zoom chat log from the clipboard
text = subprocess.check_output(['pbpaste'], text=True)
# Remove query parameters like ?key=... (if any)
text = re.sub(r'\?key=\w+', '', text)

lines = text.splitlines()

# ----------------------------------------------------------------------
# 1. Combine lines into (speaker, full_message) pairs
#    - URL‑only continuation lines are joined with a space (no <br/>)
#    - Other continuation lines are joined with a <br/>
# ----------------------------------------------------------------------
messages = []          # will hold (speaker, full_text) tuples
current_speaker = None
current_text = ""

zoom_line_pat = re.compile(r'^\d{2}:\d{2}:\d{2}\t From (.+?) : (.*)$')
bare_url_pat = re.compile(r'^(https?://[^\s<]+)$')
reaction_pat = re.compile(r'^Reacted to "(.+)" with (.+)$')

for line in lines:
    line = line.strip()
    if not line:
        continue

    match = zoom_line_pat.match(line)
    if match:
        # Save previous message
        if current_speaker is not None and current_text:
            messages.append((current_speaker, current_text))

        speaker = match.group(1).strip()
        message = match.group(2).strip()

        # Reactions are single‑line – handle immediately
        react_match = reaction_pat.match(message)
        if react_match:
            quoted = react_match.group(1)
            emoji = react_match.group(2)
            messages.append((speaker, f'REACTION:::{quoted}:::{emoji}'))
            current_speaker = None
            current_text = ""
        else:
            current_speaker = speaker
            current_text = message
    else:
        # Continuation line (no timestamp/speaker)
        if current_speaker is not None:
            if bare_url_pat.match(line):
                # URL‑only continuation: join with a space, allowing the
                # link‑labelling logic to see the whole label+URL pattern.
                current_text += " " + line
            else:
                current_text += "<br />" + line

# Append the last message
if current_speaker is not None and current_text:
    messages.append((current_speaker, current_text))

# ----------------------------------------------------------------------
# 2. Format each message into HTML
# ----------------------------------------------------------------------
output = []

# Link‑labelling pattern: "text[:–...] URL"
full_link_pattern = re.compile(r'(.*?)([:–\-.,!])\s+(https?://[^\s<]+)')

def replace_link(m):
    """
    If the message contains a labelled link, the whole text before the
    last delimiter becomes the anchor text, and the prefix (including the
    delimiter) is omitted.
    """
    text_before = m.group(1)       # everything before the last delimiter+space+URL
    # delims = [':', '–', '-', '.', ',', '!']
    delims = [':', '–', '-', '.', ',', '!']
    # Find the last occurrence of any delimiter in text_before
    last_idx = -1
    for d in delims:
        idx = text_before.rfind(d)
        if idx > last_idx:
            last_idx = idx

    anchor_text = text_before[last_idx + 1:].strip()
    prefix = text_before[:last_idx + 1] if last_idx >= 0 else ""

    if prefix:
        return f'{prefix} <a href="{m.group(3)}" target="_blank">{anchor_text}</a>'
    else:
        # No internal delimiter: the whole line becomes the link text
        return f'<a href="{m.group(3)}" target="_blank">{anchor_text}</a>'

for speaker, text in messages:
    if text.startswith("REACTION:::"):
        parts = text.split(":::", 2)
        quoted = parts[1]
        emoji = parts[2]
        output.append(f'<li><em>{speaker} reacted to "{quoted}" with {emoji}</em></li>')
        continue

    # Apply labelled‑link transformation
    text = full_link_pattern.sub(replace_link, text)

    # Convert any remaining bare URLs
    text = re.sub(r'(?<!href=")(https?://[^\s<]+)',
                  r'<a href="\1" target="_blank">\1</a>',
                  text)

    output.append(f'<li><strong>{speaker}:</strong> {text}</li>')

print("<ul>\n" + "\n".join(output) + "\n</ul>")