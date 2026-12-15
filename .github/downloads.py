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
rounded_total = (sum(counts.values()) + 500) // 1000 * 1000
rows = [f'**Approximately {rounded_total:,} PyPI downloads** across three packages in the last 30 days · checked {today:%B} {today.day}, {today.year}', '']
for name, count in counts.items():
    rows.append(f'- [{name}](https://github.com/un33k/{name}) · {count:,} downloads')
block = '\n'.join(rows)

import re
from html import unescape

url = 'https://github.com/un33k/python-slugify/network/dependents'
with urlopen(url, timeout=20) as response:
    page = unescape(re.sub(r'<[^>]+>', ' ', response.read().decode('utf-8')))
match = re.search(r'([0-9][0-9,]*)\s+Repositories\s+[0-9,]+\s+Packages\b', page)
if not match:
    raise ValueError('Missing GitHub repository count; preserving previous snapshot')
repositories = int(match[1].replace(',', ''))
users = f'**[{(repositories + 500) // 1000}K GitHub repositories depend on python-slugify]({url})**'
left, tail = after.split('<!-- users:start -->')
_, right = tail.split('<!-- users:end -->')
updated = f'{before}<!-- downloads:start -->\n{block}\n<!-- downloads:end -->{left}<!-- users:start -->\n{users}\n<!-- users:end -->{right}'
readme.write_text(updated, encoding='utf-8')
print(users)
print(block)
