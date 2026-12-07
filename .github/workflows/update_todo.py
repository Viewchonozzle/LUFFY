import pathlib
import re

readme_path = pathlib.Path('README.md')
lines = readme_path.read_text().splitlines()

title = '### 📝 Complete TODO List'
title_index = next(i for i, line in enumerate(lines) if line.strip() == title)

start = title_index + 1
while start < len(lines) and not lines[start].startswith('- [ ] **'):
    start += 1

end = start
while end < len(lines) and lines[end].startswith('- [ ] **'):
    end += 1

entries = []
for path in sorted(pathlib.Path('.').rglob('*.py')):
    path_text = path.as_posix()
    if path_text.startswith('.github/'):
        continue
    for line_number, line in enumerate(path.read_text().splitlines(), start=1):
        if '# TODO' not in line:
            continue
        match = re.search(r'#\s*TODO(?P<rest>.*)$', line)
        if not match:
            continue
        rest = match.group('rest').strip()
        description = rest[1:].strip() if rest.startswith(':') else rest
        entries.append((path_text, line_number, description))

entries = sorted(set(entries), key=lambda entry: (entry[0], entry[1], entry[2]))
new_bullets = [
    f'- [ ] **{path}:{line_number}** - {description}'
    for path, line_number, description in entries
]

updated_lines = lines[:start] + new_bullets + lines[end:]
readme_path.write_text('\n'.join(updated_lines) + '\n')
print(f'Wrote {len(entries)} TODO entries.')
