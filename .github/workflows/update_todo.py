import pathlib
import re
import subprocess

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

bullet_pattern = re.compile(
    r'^- \[ \] \*\*(?P<path>.+):(?P<line>\d+)\*\* - (?P<description>.*)$'
)
entries = []
for line in lines[start:end]:
    match = bullet_pattern.match(line)
    if match:
        entries.append((
            match.group('path'),
            int(match.group('line')),
            match.group('description'),
        ))

changed_files = set(subprocess.check_output(
    ['git', 'diff', '--name-only', 'origin/main...HEAD', '--', '*.py'],
    text=True,
).split())


def parse_todos(path):
    todos = []
    for line_number, line in enumerate(pathlib.Path(path).read_text().splitlines(), start=1):
        if '# TODO' not in line:
            continue
        match = re.search(r'#\s*TODO(?P<rest>.*)$', line)
        if not match:
            continue
        rest = match.group('rest').strip()
        if rest.startswith(':'):
            description = rest[1:].strip()
        else:
            description = rest
        todos.append((path, line_number, description))
    return todos


for path in changed_files:
    entries = [entry for entry in entries if entry[0] != path]
    entries.extend(parse_todos(path))

entries = sorted(set(entries), key=lambda entry: (entry[0], entry[1], entry[2]))
new_bullets = [
    f'- [ ] **{path}:{line_number}** - {description}'
    for path, line_number, description in entries
]

updated_lines = lines[:start] + new_bullets + lines[end:]
readme_path.write_text('\n'.join(updated_lines) + '\n')

print('Changed Python files:', sorted(changed_files))
print('Total TODO entries:', len(entries))
print('Updated TODO section:')
for bullet in new_bullets:
    if any(path in bullet for path in sorted(changed_files)):
        print(bullet)
