"""Real I2S audio backend for the INMP441 microphone (sounddevice).

Imported by the HAL only if sounddevice is available (i.e. on the Pi).
"""
import sounddevice as sd


def read_chunk(frames: int, sample_rate: int):
    data = sd.rec(frames, samplerate=sample_rate, channels=1, dtype="int16")
    sd.wait()
    return data.flatten().tolist()