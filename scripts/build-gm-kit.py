"""Build or verify the public, offline-capable GM tool download from this checkout."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'downloads/foundry-gm-tools.zip'
ACTOR = 'skills/interpersonal-theory-of-mind-modeling/'
DICE = 'skills/tabletop-dice-rolling/'
STATE = 'skills/tabletop-sandbox-data-management/'
HANDBOOK = 'docs/storyteller-handbook/'
CONNECTOR = 'tools/foundry-mcp/'


def source_files():
    paths = [
        'tools/initiative-tracker.html', 'tools/gm-quickstart.py', 'tools/storyteller_guidance.py',
        'world-detail-engine.js', 'tools/world-detail/cli.mjs', 'tools/world-detail/test-cli.mjs',
        'tools/world-detail/README.md', 'api/ai/world-detail.json', 'skills/iterative-world-detail/SKILL.md',
        'skills/index.json', 'docs/blacklight/charles-personality-engram.json',
        'docs/blacklight/charles-personality-engram-manifest.json',
        ACTOR + 'SKILL.md', ACTOR + 'PROVENANCE.md', ACTOR + 'SCENE_MEMORY.md',
        ACTOR + 'scene_memory.py', ACTOR + 'scene_recall.py', ACTOR + 'scene-memory-schema.json',
        ACTOR + 'harbor-clerk-scene.json', ACTOR + 'autumn-conversation.json',
        DICE + 'SKILL.md', DICE + 'PROVENANCE.md', DICE + 'manifest.json',
        DICE + 'scripts/secure_dice.py', DICE + 'scripts/secure-dice.js',
        STATE + 'SKILL.md', STATE + 'PROVENANCE.md', STATE + 'scripts/tabletop_state.py',
        HANDBOOK + 'README.md', HANDBOOK + 'ai/index.json',
        CONNECTOR + 'README.md', CONNECTOR + 'server.py', CONNECTOR + 'smoke.py',
        CONNECTOR + 'requirements.txt',
    ]
    index = json.loads((ROOT / HANDBOOK / 'ai/index.json').read_bytes())
    for topic in index['modules']:
        name = topic['id']
        if not isinstance(name, str) or not name.isascii() or not name.replace('-', '').isalpha():
            raise ValueError('Invalid handbook topic ID')
        if topic['path'] != name + '.json':
            raise ValueError('Unexpected handbook topic path')
        paths.append(HANDBOOK + 'ai/' + topic['path'])
    return {'README.md': ROOT / 'downloads/GM_TOOLS.md', **{p: ROOT / p for p in paths}}


def archive_bytes(files):
    buffer = io.BytesIO()
    with ZipFile(buffer, 'w') as archive:
        for name, path in sorted(files.items()):
            info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=9)
    return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='compare every shipped file to source')
    args = parser.parse_args()
    files = source_files()
    if args.check:
        with ZipFile(OUTPUT) as archive:
            if sorted(archive.namelist()) != sorted(files):
                parser.exit(1, 'Archive member list differs from source\n')
            for name, source in files.items():
                if archive.read(name) != source.read_bytes():
                    parser.exit(1, f'Stale packaged file: {name}\n')
        result = OUTPUT.read_bytes()
    else:
        result = archive_bytes(files)
        with NamedTemporaryFile(dir=OUTPUT.parent, delete=False) as tmp:
            temp = Path(tmp.name)
            try:
                tmp.write(result)
                tmp.close()
                os.replace(temp, OUTPUT)
            finally:
                temp.unlink(missing_ok=True)
    print(f'{OUTPUT.name} | {len(files)} files | {len(result)} bytes | SHA-256 {hashlib.sha256(result).hexdigest()}')


if __name__ == '__main__':
    main()
