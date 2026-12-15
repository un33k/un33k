import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

packages = ('python-slugify', 'django-ipware', 'python-ipware')
counts = {}
for name in packages:
    with urlopen(f'https://pypistats.org/api/packages/{name}/recent', timeout=20) as response:
        stats = json.load(response)
    count = stats['data']['last_month']
    if stats['package'] != name or type(count) is not int or count <= 0:
        raise ValueError(f'Invalid PyPI Stats response for {name}')
    counts[name] = count

readme = Path(__file__).resolve().parents[1] / 'README.md'
text = readme.read_text(encoding='utf-8')
before, rest = text.split('<!-- downloads:start -->')
_, after = rest.split('<!-- downloads:end -->')
today = datetime.now(timezone.utc).date()
rows = [f'**{sum(counts.values()):,} PyPI downloads** across three packages in the last 30 days · checked {today:%B} {today.day}, {today.year}', '']
for name, count in counts.items():
    rows.append(f'- [{name}](https://github.com/un33k/{name}) · [{count:,} downloads](https://pypistats.org/packages/{name})')
block = '\n'.join(rows)
readme.write_text(f'{before}<!-- downloads:start -->\n{block}\n<!-- downloads:end -->{after}', encoding='utf-8')
print(block)
