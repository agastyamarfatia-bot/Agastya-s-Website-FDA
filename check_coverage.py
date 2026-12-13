import json
raw = open('data/countries.js', encoding='utf-8').read()
data = json.loads(raw[raw.index('=')+1:].rstrip().rstrip(';'))
countries = data['countries']
print(f'Total countries: {len(countries)}')
missing = [c for c in countries if not c.get('authorities')]
print(f'Missing authorities: {len(missing)}')
for c in missing:
    print(f'  {c["iso3"]}: {c["name"]}')