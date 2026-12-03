"""Final routed playback attenuation and sample-counted soft start.

This is not an acoustic SPL limiter or a replacement for native OS volume.
It only scales audio samples produced by manager output workers.
"""
import math
import numpy as np

DEFAULT_CEILING = 100
DEFAULT_FADE_MS = 200
MAX_FADE_MS = 2000


def protection_values(ceiling, fade_ms):
    """Validate explicit control edits; accept only whole-number settings."""
    if type(ceiling) is not int or not 0 <= ceiling <= 100:
        raise ValueError('Routed ceiling must be an integer from 0 to 100%')
    if type(fade_ms) is not int or not 0 <= fade_ms <= MAX_FADE_MS:
        raise ValueError('Soft start must be an integer from 0 to 2000 ms')
    return ceiling, fade_ms


class RoutedGain:
    """Independent per-worker gain state; ramp upward, reduce immediately."""
    def __init__(self, rate=48000):
        if not math.isfinite(rate) or rate <= 0:
            raise ValueError('Invalid playback sample rate')
        self.rate = rate
        self.level = 0.0

    def apply(self, samples, master, ceiling=100, fade_ms=0, muted=False):
        # Invalid controls cannot produce an unexpected full-volume burst.
        if (muted or not isinstance(master, (float, int)) or not math.isfinite(master)
                or type(ceiling) is not int or not 0 <= ceiling <= 100
                or type(fade_ms) is not int or not 0 <= fade_ms <= MAX_FADE_MS):
            target = 0.0
        else:
            target = max(0.0, min(1.0, master)) * ceiling / 100.0
        if not len(samples):
            return samples
        if target <= self.level or fade_ms == 0:
            self.level = target
            if target == 0:
                samples.fill(0)
            elif target != 1:
                samples *= target
            return samples
        # Full-scale rise takes fade_ms of processed audio, independent of
        # block size and thread scheduling. No allocations at steady state.
        step = 1000.0 / (self.rate * fade_ms)
        gains = np.minimum(target, self.level + step * np.arange(1, len(samples)+1, dtype=np.float64))
        samples *= gains[:, None]
        self.level = float(gains[-1])
        return samples
