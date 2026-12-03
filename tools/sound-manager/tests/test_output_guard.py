"""Deterministic final-gain checks, independent of audio hardware."""
import unittest
import numpy as np
from sound_manager.output_guard import RoutedGain, protection_values


class OutputGuardTests(unittest.TestCase):
    def test_ceiling_multiplies_master_without_independent_trims(self):
        guard = RoutedGain()
        samples = np.ones((480, 2), dtype=np.float32)
        result = guard.apply(samples, .5, 60)
        self.assertIs(result, samples)
        np.testing.assert_allclose(result, .3)
        np.testing.assert_allclose(guard.apply(np.ones((480, 2), np.float32), 1, 60), .6)
        np.testing.assert_allclose(guard.apply(np.ones((480, 2), np.float32), 1, 100), 1)

    def test_sample_counted_fade_is_identical_across_block_boundaries(self):
        full_guard = RoutedGain(1000)
        full = full_guard.apply(np.ones((200, 6), np.float32), 1, 100, 200)
        chunk_guard = RoutedGain(1000)
        chunks = np.concatenate([chunk_guard.apply(np.ones((n, 6), np.float32), 1, 100, 200)
                                 for n in (1, 7, 29, 63, 100)])
        np.testing.assert_allclose(full, chunks, atol=1e-7)
        self.assertAlmostEqual(float(full[0, 0]), .005)
        self.assertAlmostEqual(float(full[99, 0]), .5)
        self.assertEqual(float(full[-1, 0]), 1)
        self.assertEqual(chunk_guard.level, 1)

    def test_mute_lower_ceiling_and_resume(self):
        guard = RoutedGain(1000)
        guard.apply(np.ones((200, 2), np.float32), 1, 100, 200)
        lower = guard.apply(np.ones((10, 2), np.float32), 1, 40, 200)
        np.testing.assert_allclose(lower, .4)
        muted = guard.apply(np.ones((10, 2), np.float32), 1, 40, 200, muted=True)
        self.assertFalse(muted.any())
        self.assertEqual(guard.level, 0)
        resumed = guard.apply(np.ones((10, 2), np.float32), 1, 40, 200)
        self.assertAlmostEqual(float(resumed[-1, 0]), .05)
        self.assertFalse(guard.apply(np.ones((10, 2), np.float32), 0, 100, 200).any())

    def test_invalid_values_fail_silent(self):
        guard = RoutedGain()
        for master, ceiling, fade in ((float('nan'), 100, 0), (1, 101, 0), (1, 100, -1), (1, True, 0)):
            self.assertFalse(guard.apply(np.ones((10, 2), np.float32), master, ceiling, fade).any())
        with self.assertRaises(ValueError):
            protection_values(True, 200)
        with self.assertRaises(ValueError):
            protection_values(80, 2001)
