"""Rebuild the offline character list after a successful seasonal export."""
import json
from pathlib import Path

ART = Path(__file__).resolve().parents[1] / 'source-art' / 'characters'
HOMES = {'Winter': 'Vaelgard', 'Autumn': 'Aurenfall', 'Spring': 'Eldoria', 'Summer': 'Sunspire'}


def publish(characters):
    entries = []
    for name, (_, people, season, *_) in characters.items():
        if all((ART / (name + suffix)).is_file() for suffix in ('.html', '.png', '.blend')):
            entries.append(dict(name=name, home=HOMES[season], detail=people,
                                group='Characters', image=name+'.png', models=[name+'.html']))
    target = ART / 'character-catalog.js'
    temp = target.with_suffix('.tmp')
    temp.write_text('window.characterCatalog = ' + json.dumps(entries, indent=2) + ';\n', encoding='utf8')
    temp.replace(target)
