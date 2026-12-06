# Plamer — SnowRunner restoration

Independent project in HB-TTRPG-tools. Owner-supplied original mod files and installed Steam game are on Runner 30. Dens-Mortis is the private runner controller; never attach a physical runner directly to a public repository. This directory is the versioned archive for our own code, editable owner-authorized source and independently derived reference notes. It is not a mirror of game assets.

## Start here
- [Project index](index.json) — checkpoint ledger, evidence status, code paths.
- [Restoration plan](RESTORATION.md) — gates and acceptance criteria.
- [Reference catalogue](reference/README.md) — verified documentation and future local reference findings.
- [Inventory tool](tools/inventory.py) — bounded, read-only discovery on the authorized host.

## Current checkpoint P00
Inventory first. No edits to Steam, saves, mod.io subscriptions, original Downloads files or editor sources. P00 is **not complete** until a private runner receipt identifies the installed Steam build, editor, map source candidates, downloaded package candidates and reference archives. A missing or ambiguous source is a blocker, not an invitation to fabricate one.

Run on the authorized private runner:
```powershell
python tools/inventory.py --self-test
python tools/inventory.py --output <private-report-path>
```
The receipt contains only inventory metadata, matched relative filenames, Steam build metadata and archive entry counts. No source contents are emitted. A private controller must pin the exact archive commit and verify the runner identity. Never publish private reports without review.

The project does not yet contain recovered Plamer map files; import only confirmed owner-authored material after verified backup and review. No publication or gameplay acceptance has occurred.
