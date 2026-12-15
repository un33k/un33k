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
    rows.append(f'- [{name}](https://github.com/un33k/{name}) · [{count:,} downloads](https://pypistats.org/packages/{name})')
block = '\n'.join(rows)
from urllib.parse import quote

links = []
totals = []
for name in packages:
    with urlopen(f'https://deps.dev/_/s/pypi/p/{name}', timeout=20) as response:
        release = json.load(response)['version']
    version = quote(release['version'], safe='')
    total = release['dependentCount']
    if not version or type(total) is not int or total <= 0:
        raise ValueError(f'Invalid deps.dev data for {name}')
    totals.append(total)
    links.append(f'[{name}: {total:,}](https://deps.dev/pypi/{name}/{version}/dependents)')

# A project can depend on multiple packages. The largest set is a lower bound.
heading = f'### Notable users · At least {max(totals):,} dependent PyPI projects'
users = heading + '\n\nDirect and indirect dependents of the latest versions, per deps.dev. Counts overlap.\n\n' + ' · '.join(links)
left, tail = after.split('<!-- users:start -->')
_, right = tail.split('<!-- users:end -->')
updated = f'{before}<!-- downloads:start -->\n{block}\n<!-- downloads:end -->{left}<!-- users:start -->\n{users}\n<!-- users:end -->{right}'
readme.write_text(updated, encoding='utf-8')
print(users)
print(block)
