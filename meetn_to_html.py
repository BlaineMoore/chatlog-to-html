import subprocess
import re

text = subprocess.check_output(['pbpaste'], text=True)
text = re.sub(r'\?key=\w+', '', text)

lines = text.splitlines()
output = []
last_speaker = None

speaker_pattern = re.compile(r'^([^:]+):\s+(.*)')

# Regex: 
# (.*?) captures the text before the delimiter
# ([:–\-.,!]) captures the delimiter
# \s+ matches the space
# (https?://[^\s<]+) captures the URL
full_link_pattern = re.compile(r'(.*?)([:–\-.,!])\s+(https?://[^\s<]+)')

for line in lines:
    line = line.strip()
    if not line: continue
    
    match = speaker_pattern.match(line)
    if match:
        last_speaker = match.group(1).strip()
        message = match.group(2).strip()
        
        # We use a custom function to process replacements
        def replace_link(m):
            # m.group(1) is everything before the delimiter
            # m.group(2) is the delimiter
            # m.group(3) is the URL
            
            # Find the last delimiter position in m.group(1) to get the "clause"
            # This ensures we only take the text after the LAST delimiter
            delims = [':', '–', '-', '.', ',', '!']
            text_before = m.group(1)
            
            last_idx = -1
            for d in delims:
                idx = text_before.rfind(d)
                if idx > last_idx:
                    last_idx = idx
            
            # The part we want to link is what's after the last delimiter
            anchor_text = text_before[last_idx+1:].strip()
            # The part we want to KEEP as plain text is everything before the last delimiter
            prefix = text_before[:last_idx+1]
            
            return f'{prefix} <a href="{m.group(3)}" target="_blank">{anchor_text}</a>'
        
        message = full_link_pattern.sub(replace_link, message)
        
        # Replace remaining URLs
        message = re.sub(r'(?<!href=")(https?://[^\s<]+)', r'<a href="\1" target="_blank">\1</a>', message)
            
        output.append(f"<li><strong>{last_speaker}:</strong> {message}</li>")
    else:
        if last_speaker:
            line = re.sub(r'(?<!href=")(https?://[^\s<]+)', r'<a href="\1" target="_blank">\1</a>', line)
            last_entry = output[-1].replace("</li>", "")
            output[-1] = f"{last_entry}<br />{line}</li>"
        else:
            output.append(f"<li>{line}</li>")

print("<ul>\n" + "\n".join(output) + "\n</ul>")