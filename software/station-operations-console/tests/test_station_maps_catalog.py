"""Owner-local static catalogue fixture; no server, package or network activity.
Run from the module directory: python3 -m unittest -v test_station_maps_catalog
"""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import station_maps as maps


def make_install(root):
    resource=root/"Resources"
    prototype=resource/"Prototypes"/"Maps"
    native=resource/"Maps"
    prototype.mkdir(parents=True)
    native.mkdir(parents=True)
    registered=native/"station.yml"
    registered.write_text("meta: {}\n")
    preview=native/"asteroid.yml"
    preview.write_text("meta: {}\n")
    manifest=prototype/"station.yml"
    manifest.write_text("- type: gameMap\n  id: FixtureStation\n  mapName: Fixture station\n  mapPath: /Maps/station.yml\n")
    return manifest,registered,preview


class CatalogTests(unittest.TestCase):
    def setUp(self):
        with maps._CATALOG_LOCK:maps._CATALOG_CACHE.clear()

    def test_cached_filters_and_mutation_isolation(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);make_install(root)
            p={"runtime":str(root),"engine":"ss14"}
            initial=maps.catalog_summary(p)
            self.assertFalse(initial["cached"])
            self.assertEqual(initial["total"],2)
            self.assertEqual(initial["selectable"],1)
            self.assertEqual(initial["preview_only"],1)
            self.assertTrue(initial["selection_complete"])
            with patch.object(maps,"_build_catalog",side_effect=AssertionError("cache reparsed")):
                second=maps.catalog_summary(p,query="station",selectable=True,fmt="ss14")
                self.assertTrue(second["cached"])
                self.assertEqual(second["matched"],1)
                self.assertEqual(second["maps"][0]["id"],"FixtureStation")
                second["maps"][0]["name"]="tampered"
                self.assertEqual(maps.selectable_map(p,"FixtureStation")["name"],"Fixture station")
                self.assertEqual(maps.catalog(p,selectable=False)[0]["kind"],"map_file")

    def test_metadata_invalidation_map_edit_and_prototype_edit(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);manifest,registered,preview=make_install(root)
            p={"runtime":str(root),"engine":"ss14"}
            maps.catalog(p)
            registered.write_text("meta: {changed: true}\n")
            updated=maps.catalog_summary(p)
            self.assertFalse(updated["cached"])
            row=maps.selectable_map(p,"FixtureStation")
            self.assertEqual(row["size_bytes"],registered.stat().st_size)
            manifest.write_text(manifest.read_text().replace("FixtureStation","RenamedStation"))
            with self.assertRaises(ValueError):maps.selectable_map(p,"FixtureStation")
            self.assertEqual(maps.selectable_map(p,"RenamedStation")["native_map_path"],"/Maps/station.yml")
            preview.unlink()
            self.assertEqual(maps.catalog_summary(p)["total"],1)
            registered.unlink()
            with self.assertRaises(ValueError):maps.selectable_map(p,"RenamedStation")

    def test_duplicate_id_and_preview_only_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);manifest,_,preview=make_install(root)
            p={"runtime":str(root),"engine":"ss14"}
            title="FixtureStation"
            manifest.write_text(manifest.read_text()+f"- type: gameMap\n  id: {title}\n  mapPath: /Maps/asteroid.yml\n")
            report=maps.catalog_summary(p)
            self.assertEqual(report["ambiguous_ids"],[title])
            with self.assertRaises(ValueError):maps.selectable_map(p,title)
            self.assertEqual(len(maps.catalog(p,selectable=True)),0)
            self.assertEqual(len(maps.catalog(p,selectable=False)),2)
            with self.assertRaises(ValueError):maps.selectable_map(p,"file:Resources/Maps/asteroid.yml")

    def test_runtime_switch_path_escape_and_other_engine(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);a=root/"a";b=root/"b";a.mkdir();b.mkdir()
            manifest,_,_=make_install(a);make_install(b)
            p={"runtime":str(a),"engine":"ss14"}
            maps.catalog(p)
            manifest.write_text("- type: gameMap\n  id: Escape\n  mapPath: /../outside.yml\n")
            (a/"outside.yml").write_text("meta: {}\n")
            with self.assertRaises(ValueError):maps.selectable_map(p,"Escape")
            p["runtime"]=str(b)
            self.assertFalse(maps.catalog_summary(p)["cached"])
            self.assertTrue(maps.selectable_map(p,"FixtureStation")["selectable"])
            (b/"demo.dmm").write_text("standalone DMM fixture")
            p["engine"]="byond"
            self.assertEqual(maps.catalog_summary(p,fmt="dmm")["matched"],1)
            with self.assertRaises(ValueError):maps.selectable_map(p,"file:demo.dmm")

    def test_bounded_cache(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            for i in range(maps.CATALOG_CACHE_LIMIT+2):
                r=root/str(i);r.mkdir();make_install(r)
                maps.catalog({"runtime":str(r),"engine":"ss14"})
            self.assertLessEqual(len(maps._CATALOG_CACHE),maps.CATALOG_CACHE_LIMIT)


if __name__=="__main__":unittest.main()
