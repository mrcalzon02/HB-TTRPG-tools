"""Offline fork-capability descriptor contract, no runtime probing.

Run: python3 -m unittest -v test_station_fork_capabilities
"""
import unittest
import station_fork_capabilities as caps

class ForkCapabilitiesTests(unittest.TestCase):
    def test_manifest_complete_and_never_claims_runtime(self):
        manifest=caps.manifest()
        self.assertEqual(manifest["schema"],"station-console-fork-capabilities.v1")
        self.assertEqual(len(manifest["forks"]),11)
        self.assertEqual(len(manifest["features"]),28)
        for fork in manifest["forks"]:
            self.assertEqual(set(fork["capabilities"]),set(caps.CAPABILITY_FEATURES))
            self.assertIn(fork["engine"],("ss14","byond","opendream"))
            for feature in fork["capabilities"].values():
                self.assertIn(feature["state"],caps.CAPABILITY_STATES)
                self.assertEqual(feature["availability"],"unverified-runtime")
                self.assertNotIn("supported",feature)
                for source in feature["evidence"]:
                    self.assertTrue(source["url"].startswith("https://"))
                    self.assertEqual(set(source),{"url","revision","blob_sha"})

    def test_unmodified_engine_package_not_native_adapter(self):
        self.assertEqual(caps.get_feature("ss14","maps.live")["state"],"native-adapter-required")
        self.assertEqual(caps.get_feature("aster-reach","maps.live")["state"],"native-adapter-source")
        self.assertEqual(caps.get_feature("aster-reach","access.list")["state"],"native-adapter-source")
        self.assertEqual(caps.get_feature("aster-reach","round.restart")["state"],"native-reference-only")
        self.assertEqual(caps.get_feature("tgstation","access.list")["state"],"unverified")
        self.assertIn("station-console-live.v1",caps.get_feature("goonstation","players.live")["protocols"])

    def test_exact_source_toolchain_and_fork_paths(self):
        expected={"tgstation":"516.1694","goonstation":"516.1693","paradise":"516.1687",
                  "baystation12":"516.1679","vgstation13":"516.1689"}
        for fork,version in expected.items():
            toolchain=caps.get_fork_descriptor(fork)["toolchain"]
            self.assertEqual(toolchain["source_version"],version)
            self.assertIsNone(toolchain["minimum_version"])
        self.assertIn("8.0.100",caps.get_fork_descriptor("vgstation14")["toolchain"]["source_version"])
        self.assertIn("10.0.100",caps.get_fork_descriptor("ss14")["toolchain"]["source_version"])
        self.assertEqual(caps.get_feature("vgstation13-opendream","runtime.start")["state"],"native-adapter-required")
        self.assertNotEqual(caps.get_feature("vgstation13","runtime.start")["state"],
                            caps.get_feature("vgstation13-opendream","runtime.start")["state"])

    def test_exact_fork_engine_filter(self):
        self.assertEqual({r["id"] for r in caps.fork_catalog("ss14")},
                         {"ss14","ss14-persistence","aster-reach","vgstation14"})
        self.assertEqual({r["id"] for r in caps.fork_catalog("opendream")},
                         {"opendream","vgstation13-opendream"})
        with self.assertRaises(ValueError):caps.get_fork_descriptor("unknown")
        with self.assertRaises(ValueError):caps.get_fork_descriptor("vgstation13","opendream")
        with self.assertRaises(ValueError):caps.get_feature("ss14","imaginary")

    def test_copy_isolation(self):
        row=caps.get_fork_descriptor("aster-reach")
        row["capabilities"]["maps.live"]["availability"]="fabricated-ready"
        self.assertEqual(caps.get_feature("aster-reach","maps.live")["availability"],"unverified-runtime")
        manifest=caps.manifest()
        manifest["features"].clear()
        self.assertEqual(len(caps.manifest()["features"]),28)

if __name__=="__main__":unittest.main()
