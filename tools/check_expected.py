#!/usr/bin/env python3
"""Check every expected.json against corpus.json and the rules in README.md.

Usage: python3 tools/check_expected.py [--require-all]
  --require-all  also fail when a system with test screenshots has no expected.json
"""
import json, re, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMON = {'unreadable', 'note'}
FIELDS = {
    'galaxy-map': {'selected', 'name', 'galaxy', 'region', 'stellarClass', 'dominantLifeform', 'economy', 'wealth',
                   'sellPercent', 'buyPercent', 'conflict', 'water', 'dissonant', 'coreDistanceLy'},
    'discoveries': {'name', 'planets', 'moons', 'planetNames', 'moonNames'},
    'exploration-guide': {'name', 'region', 'stellarClass', 'dominantLifeform'},
    'photo-mode': {'portalAddress', 'galaxy'},
    'signal-booster': {'coordinates'},
    'analysis-visor': {'discoverer', 'discoveredAt'},
}
# PLAN §4: each field's sources in order of precedence.
PRECEDENCE = {
    'name': ['discoveries', 'galaxy-map', 'exploration-guide'],
    'galaxy': ['photo-mode', 'galaxy-map'],
    'region': ['galaxy-map', 'exploration-guide'],
    'stellarClass': ['galaxy-map', 'exploration-guide'],
    'dominantLifeform': ['galaxy-map', 'exploration-guide'],
    **{f: ['galaxy-map'] for f in ('economy', 'wealth', 'sellPercent', 'buyPercent', 'conflict', 'water', 'dissonant',
                                   'coreDistanceLy')},
    **{f: ['discoveries'] for f in ('planets', 'moons', 'planetNames', 'moonNames')},
    **{f: ['analysis-visor'] for f in ('discoverer', 'discoveredAt')},
}
RECORD = set(PRECEDENCE) | {'portalAddress', 'coordinates', 'status'}
TEXT = {'name', 'galaxy', 'region', 'stellarClass', 'economy', 'wealth', 'conflict', 'discoverer'}
NUMBER = {'sellPercent', 'buyPercent'}
INTEGER = {'coreDistanceLy', 'planets', 'moons'}
BOOLEAN = {'water', 'dissonant'}
NAMES = {'planetNames', 'moonNames'}
LIFEFORMS = {'Gek', 'Korvax', "Vy'keen", 'None'}
PORTAL = re.compile(r'^[0-9A-F]{12}$')
COORDS = re.compile(r'^[0-9A-F]{4}:[0-9A-F]{4}:[0-9A-F]{4}:[0-9A-F]{4}$')
WHEN = re.compile(r'^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$')


def coords_of(portal):
    """The galactic coordinates of a portal address (its last 11 glyphs)."""
    sss, yy, zzz, xxx = int(portal[1:4], 16), int(portal[4:6], 16), int(portal[6:9], 16), int(portal[9:12], 16)
    return f'{(xxx + 0x7FF) & 0xFFF:04X}:{(yy + 0x7F) & 0xFF:04X}:{(zzz + 0x7FF) & 0xFFF:04X}:{sss:04X}'


def check_value(field, value, where, errors):
    ok = True
    if field in TEXT: ok = isinstance(value, str) and value.strip() == value and value != ''
    elif field in NUMBER: ok = isinstance(value, (int, float)) and not isinstance(value, bool)
    elif field in INTEGER: ok = isinstance(value, int) and not isinstance(value, bool) and value >= 0
    elif field in BOOLEAN: ok = isinstance(value, bool)
    elif field in NAMES: ok = isinstance(value, list) and all(isinstance(v, str) and v for v in value)
    elif field == 'dominantLifeform': ok = value in LIFEFORMS
    elif field == 'portalAddress': ok = isinstance(value, str) and bool(PORTAL.match(value))
    elif field == 'coordinates': ok = isinstance(value, str) and bool(COORDS.match(value))
    elif field == 'discoveredAt': ok = isinstance(value, str) and bool(WHEN.match(value))
    elif field == 'selected': ok = value in ('current', 'visited')
    elif field == 'status': ok = value in ('abandoned', 'uncharted')
    elif field == 'note': ok = isinstance(value, str) and value != ''
    if not ok: errors.append(f'{where}: bad {field} {value!r}')


def check_system(folder, shots, errors):
    path = folder / 'expected.json'
    data = json.loads(path.read_text())
    rel = path.relative_to(ROOT)
    if data.get('version') != 1: errors.append(f'{rel}: version must be 1')
    entries = data.get('screenshots', {})
    record = data.get('system', {})
    tested = {Path(s['path']).name: s['screenType'] for s in shots if 'test' in s['use']}
    for name in tested.keys() - entries.keys(): errors.append(f'{rel}: no entry for {name}')
    for name in entries.keys() - tested.keys(): errors.append(f'{rel}: {name} is not a test screenshot of this system')
    readings = defaultdict(lambda: defaultdict(list))  # field -> screen type -> values
    for name, entry in entries.items():
        kind = tested.get(name)
        if kind is None: continue
        where = f'{rel} {name}'
        for key, value in entry.items():
            if key not in FIELDS[kind] | COMMON: errors.append(f'{where}: {key} is not read from {kind} screens'); continue
            if key == 'unreadable':
                if not isinstance(value, list) or not value or len(set(value)) != len(value):
                    errors.append(f'{where}: unreadable must be a non-empty list of distinct fields'); continue
                bad = [f for f in value if f not in FIELDS[kind] or f in entry]
                if bad: errors.append(f'{where}: unreadable lists {bad}')
                continue
            check_value(key, value, where, errors)
            if key not in ('selected', 'note'): readings[key][kind].append(value)
        if kind == 'galaxy-map' and 'selected' not in entry: errors.append(f'{where}: galaxy map without selected')
        if kind == 'discoveries':
            for count, names in (('planets', 'planetNames'), ('moons', 'moonNames')):
                if count in entry and names in entry and entry[count] != len(entry[names]):
                    errors.append(f'{where}: {count} is {entry[count]} but {names} has {len(entry[names])}')
    for key in record.keys() - RECORD: errors.append(f'{rel} system: unknown field {key}')
    # The system's galaxy, its folder and its screenshots' entries in corpus.json agree.
    galaxy = folder.parent.name
    if isinstance(record.get('galaxy'), str) and record['galaxy'].lower() != galaxy:
        errors.append(f'{rel} system: galaxy {record["galaxy"]!r} is not its folder {galaxy}/')
    for s in shots:
        if s['galaxy'] != galaxy or not s['path'].startswith(f'{galaxy}/{folder.name}/'):
            errors.append(f'{rel}: corpus.json puts {s["path"]} in galaxy {s["galaxy"]}')
    for key, value in record.items(): check_value(key, value, f'{rel} system', errors)
    # The record holds, for each field, a value from its highest-precedence source that shows it.
    for field, sources in PRECEDENCE.items():
        if field == 'name':
            # The current name: the newest one any source shows whole, which can come from a lower-precedence
            # source when the discoveries page shows only an older name or scrolls the new one.
            shown = [v for s in sources for v in readings['name'][s]]
            scrolled = any('name' in e.get('unreadable', []) for n, e in entries.items() if tested.get(n) == 'discoveries')
            if 'name' in record and record['name'] not in shown:
                errors.append(f'{rel} system: name {record["name"]!r} is not among the readings {shown}')
            elif 'name' not in record and shown and not scrolled:
                errors.append(f'{rel} system: name missing')
            continue
        top = next((readings[field][s] for s in sources if readings[field][s]), None)
        if top is None:
            if field in record: errors.append(f'{rel} system: {field} has no source screenshot')
        elif record.get(field) not in top:
            errors.append(f'{rel} system: {field} {record.get(field)!r} is not among its top source\'s readings {top}')
    if record.get('status') and any(f in record for f in ('economy', 'wealth', 'conflict')):
        errors.append(f'{rel} system: an {record["status"]} system has no economy, wealth or conflict')
    # Location: every portal address and the coordinates describe one place.
    places = {coords_of(p) for p in readings['portalAddress']['photo-mode']} | set(readings['coordinates']['signal-booster'])
    if len(places) > 1: errors.append(f'{rel}: the glyphs and coordinates disagree: {sorted(places)}')
    if 'coordinates' in record and places and record['coordinates'] not in places:
        errors.append(f'{rel} system: coordinates {record["coordinates"]} differ from the screenshots')
    if 'portalAddress' in record:
        if 'coordinates' in record and coords_of(record['portalAddress']) != record['coordinates']:
            errors.append(f'{rel} system: portalAddress does not convert to the coordinates')
        photos = readings['portalAddress']['photo-mode']
        if photos and record['portalAddress'] not in photos:
            errors.append(f'{rel} system: portalAddress is not one of the photo-mode readings')
    if not record.get('coordinates') and places: errors.append(f'{rel} system: coordinates missing')


def main():
    require_all = '--require-all' in sys.argv[1:]
    corpus = json.loads((ROOT / 'corpus.json').read_text())
    systems = defaultdict(list)
    for s in corpus['screenshots']:
        systems[ROOT / s['galaxy'] / s['system']].append(s)
    errors, checked, missing = [], 0, []
    for folder, shots in sorted(systems.items()):
        if not any('test' in s['use'] for s in shots): continue
        if (folder / 'expected.json').exists():
            check_system(folder, shots, errors); checked += 1
        else:
            missing.append(str(folder.relative_to(ROOT)))
    for path in ROOT.glob('*/*/expected.json'):
        if path.parent not in systems: errors.append(f'{path.relative_to(ROOT)}: not a system in corpus.json')
    if require_all: errors += [f'{m}: no expected.json' for m in missing]
    for e in errors: print(e)
    print(f'{checked} systems checked, {len(missing)} without expected.json, {len(errors)} errors')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
