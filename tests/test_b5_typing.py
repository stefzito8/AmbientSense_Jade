from unittest import TestCase

from src.detection.b5_typing import B5TypingDetector


def _params():
    return {
        "window_s": 2.0,
        "min_peaks": 5,
        "accel_peak_threshold_g": 0.03,
        "accel_rms_min": 0.015,
        "accel_peak_max_g": 0.5,
        "mic_rms_min": 0.01,
        "mic_rms_max": 0.2,
    }


class TestB5TypingDetector(TestCase):

    def setUp(self):
        self.detector = B5TypingDetector(_params())

    def test_typing_detected(self):
        accel = [(0.0, 0.0, 1.1)] * 14 + [(0.0, 0.0, 1.0)] * 186
        mic = [0.05] * 20
        ev = self.detector.evaluate(accel, mic)
        self.assertIsNotNone(ev)
        self.assertEqual(ev.type, "b5_typing")
        self.assertGreaterEqual(ev.features["accel_peaks"], 5)

    def test_knock_rejected(self):
        accel = [(0.0, 0.0, 3.0)] * 5 + [(0.0, 0.0, 1.0)] * 195
        mic = [0.05] * 20
        ev = self.detector.evaluate(accel, mic)
        self.assertIsNone(ev)

    def test_silence_rejected(self):
        accel = [(0.0, 0.0, 1.0)] * 200
        mic = [0.003] * 20
        ev = self.detector.evaluate(accel, mic)
        self.assertIsNone(ev)

    def test_sound_only_rejected(self):
        accel = [(0.0, 0.0, 1.0)] * 200
        mic = [0.05] * 20
        ev = self.detector.evaluate(accel, mic)
        self.assertIsNone(ev)

    def test_shout_rejected(self):
        accel = [(0.0, 0.0, 1.1)] * 14 + [(0.0, 0.0, 1.0)] * 186
        mic = [0.4] * 20
        ev = self.detector.evaluate(accel, mic)
        self.assertIsNone(ev)

    def test_empty_samples_return_none(self):
        self.assertIsNone(self.detector.evaluate([], [0.05]))
        self.assertIsNone(self.detector.evaluate([(0, 0, 1)], []))