---
layout: post
lang: en
title: "Stereo Audio with Python"
date:   2024-07-15T11:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "I use Python to send a different sine wave to each ear and save the two channels as a stereo audio file."
categories:
  - Python
  - 신호-처리-이론
cover:  "/assets/post/binaural_beat.png"
translation_key: '2024-07-15'
permalink: /en/posts/stereo-audio-python/
---

Today I’ll show you how to add binaural beats to a stereo track in Python. We’ll send a different frequency to each ear so the brain perceives the two as a single sound.

First, stereo usually means two-channel recording and playback, with separate audio data going to speakers at the same time. Today we also have multichannel systems like the 5.1 and 6.1 surround sound you’ll find in cinemas and on TVs.

When we make a stereo track, we often use the MP3 format. An uncompressed WAV file takes up quite a bit of space, and we often use it when composing or editing music. With multiple output channels, as in stereo, the file gets even bigger, so we often compress the final result to MP3.

Now let’s write some Python to synthesize binaural beats using two stereo channels. Here’s how we’ll go about it.

1. Read the audio file.

2. Measure the average volume of the original audio.

3. Generate sine waves.

4. Adjust their volume.

5. Combine the sine waves into a stereo track.

6. Mix that track with the original audio.

7. Save the result.

Here’s the Python code.

```python
import numpy as np
import matplotlib.pylab as plt
from scipy.io import wavfile
from scipy.signal import spectrogram
from scipy.fft import fft, ifft
from pydub import AudioSegment
from pydub.generators import Sine

audio = AudioSegment.from_file("C:\\Users\\taeso\\OneDrive\\Desktop\\testbibeat.wav")


# Measure the average volume of the original audio
average_dbfs = audio.dBFS

# Set up the sine waves
frequency_right = 428  # Frequency for the right channel
frequency_left = 438   # Frequency for the left channel
duration_ms = len(audio)  # Match the duration of the original audio

# Generate the sine waves and adjust the volume
# Set the level 5 dB below the original audio
sine_right = Sine(frequency_right).to_audio_segment(duration=duration_ms).apply_gain(average_dbfs - 5)
sine_left = Sine(frequency_left).to_audio_segment(duration=duration_ms).apply_gain(average_dbfs - 5)


# Create a stereo track from the sine waves
stereo_sine = AudioSegment.from_mono_audiosegments(sine_left, sine_right)

# Mix the sine waves with the original audio
combined_audio = audio.overlay(stereo_sine)

# Save the result
combined_audio.export("C:\\Users\\taeso\\OneDrive\\Desktop\\testcomplete.mp3", format="mp3")
```

To recap, we split the original audio into two channels, mix a sine wave of a different frequency into each channel, then export the final audio as an MP3.

Listen to just the left or right channel and you’ll hear a steady beep. Listen to both channels at once and you can hear the beating.

This kind of sound has been getting a lot of research attention in sound therapy for conditions like tinnitus. I’ll leave you with the audio I made today 😀😀

<td><audio controls="" preload="none"><source src="/assets/post/testcomplete.mp3"></audio></td>
