---
layout: post
lang: en
title: "Binaural Beats with Python"
date:   2024-07-10T15:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "What do you hear when you add two sine waves? Let’s generate 440 Hz and 480 Hz signals in Python and listen to the result."
categories:
  - Python
  - 신호-처리-이론
cover:  "/assets/post/binaural_beat.png"
translation_key: '2024-07-10'
permalink: /en/posts/binaural-beats-python/
---

Today let’s talk about binaural beats.

First, what’s a beat? When you hear a different frequency in each ear, your brain can perceive a beat at the difference between those two frequencies. Take 440 Hz and 480 Hz, for example. Suppose we use these two sine waves to produce a beat. Here are the functions.

$$440Hz = \sin(2\pi 440t)$$

$$480Hz = \sin(2\pi 480t)$$

$$440Hz + 480Hz = \sin(2\pi 440t) + \sin(2\pi 480t)$$

What do those two sine waves sound like when we add them together?? Let’s generate them in Python. Here’s what the waveforms look like.

<img src="/assets/post/binaural_beat_result.png">

Here’s the code that produced the plot above.

```python
import numpy as np
import matplotlib.pyplot as plt
from scipy.io.wavfile import write

# Create the time arrays
sr = 44100  # Sampling rate in Hz
t = np.linspace(0, 2, 1000)
t_wav = np.linspace(0, 2, 2 * sr, endpoint=False)

# Set the frequencies
f1 = 440  # Frequency in Hz
f2 = 480  # Frequency in Hz

# Generate two sine waves
y1 = np.sin(2 * np.pi * f1 * t)
y2 = np.sin(2 * np.pi * f2 * t)

y1_wav = np.sin(2 * np.pi * f1 * t_wav)
y2_wav = np.sin(2 * np.pi * f2 * t_wav)

# Add the sine waves together
beat = y1 + y2
beat_wav = y1_wav + y2_wav

# Normalize to avoid clipping
max_val = np.max(np.abs(beat))
beat_wav_normalized = beat_wav / max_val

# plot
plt.figure(figsize=(14, 8))

plt.subplot(3, 1, 1)
plt.plot(t, y1, label='440 Hz')
plt.legend()

plt.subplot(3, 1, 2)
plt.plot(t, y2, label='480 Hz')
plt.legend()

plt.subplot(3, 1, 3)
plt.plot(t, beat, label='Beat (440 Hz + 480 Hz)')
plt.legend()

plt.xlabel('Time (seconds)')
plt.ylabel('Amplitude')
plt.title('Waveforms and Beats')

# Display the plot
plt.tight_layout()
plt.show()

# Create the WAV file
wav_file_path = "C:\\Users\\taeso\\Desktop\\440Hz_480Hz_Beats.wav"
write(wav_file_path, sr, beat_wav_normalized.astype(np.float32))

```

Here’s the WAV file. Sound familiar? It’s the ringback tone you hear when you call someone in Korea!! That tone actually makes use of the beat phenomenon.

<td><audio controls="" preload="none"><source src="/assets/post/440Hz_480Hz_Beats.wav"></audio></td>

Next time I’ll be back with Python code that sends different frequencies to the left and right channels in stereo so your brain perceives a single sound 😁😀
