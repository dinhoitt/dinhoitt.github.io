---
layout: post
lang: en
title: "Spectrograms and Mel Spectrograms with Python"
date:   2024-02-14T03:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "Let’s load a WAV file in Python and compare the waveform, spectrum, spectrogram and mel spectrogram side by side."
categories:
  - Python
cover:  "/assets/post/fft_cover.png"
translation_key: '2024-02-14'
permalink: /en/posts/spectrograms-python/
---

Today we’ll work with spectrograms and mel spectrograms in Python. It’s been a while since I posted, what with the Lunar New Year break and all, so I picked a lighter topic to ease us back in 😃😃

Remember how we applied the FFT and looked at the signal in the time and frequency domains in [The FFT with Python](/en/posts/fft-python/)?? This time we’ll write some Python code to see the signal, a spectrogram, and a mel spectrogram side by side.

First, we need the librosa library for the mel spectrogram. You can install it by typing this command in your terminal.

```cmd
pip install librosa
```

Last time we used fft, ifft, and a filter to produce four plots. This time we’ll stick to the original signal for our comparison. (I tried including a spectrogram and a mel spectrogram at every step like last time and the code got way too long... Once you understand the code below, you’ll be able to adapt it to pretty much any situation 😉😉) Here’s the full code. I’ll walk you through the important parts afterward.

```Python
import numpy as np
import matplotlib.pylab as plt
import matplotlib.gridspec as gridspec
import pandas as pd
from scipy.io import wavfile
from scipy.signal import spectrogram
import librosa
import librosa.display
from scipy.fft import fft, ifft
from pydub import AudioSegment

# Load the WAV file
audio = AudioSegment.from_file(r"C:\Users\taeso\Desktop\testfft.wav")

# Read the WAV file
fs, data = wavfile.read("C:/Users/taeso/Desktop/testfft.wav")

# Convert the data to floating point
data_float = data.astype(np.float64)

# Find the maximum absolute value
max_val = np.max(np.abs(data_float))

# Normalize the signal by dividing by its maximum absolute value
norm_data = data_float / max_val

# Create the time axis
time = np.arange(0, len(data)) / fs

# Create a figure for all the plots
fig = plt.figure(figsize=(12, 10))
gs = gridspec.GridSpec(3, 1, height_ratios=[1, 1, 1])  # Three rows and one column

# First subplot — time-domain signal
ax1 = fig.add_subplot(gs[0])
ax1.plot(time, norm_data)
ax1.set_title('Normalized Signal in Time Domain')
ax1.set_xlabel('Time [s]')
ax1.set_ylabel('Amplitude')

# Second subplot — spectrogram
ax2 = fig.add_subplot(gs[1])
frequencies, times, Sxx = spectrogram(data, fs, nperseg=1024)
img = ax2.pcolormesh(times, frequencies, 10 * np.log10(Sxx), shading='gouraud')
ax2.set_ylabel('Frequency [Hz]')
ax2.set_xlabel('Time [sec]')
ax2.set_title('Spectrogram')
fig.colorbar(img, ax=ax2, format='%+2.0f dB')

# Third subplot — mel spectrogram
ax3 = fig.add_subplot(gs[2])
S = librosa.feature.melspectrogram(y=norm_data, sr=fs, n_mels=128, fmax=fs/2)
S_DB = librosa.power_to_db(S, ref=np.max)
img = librosa.display.specshow(S_DB, sr=fs, hop_length=512, x_axis='time', y_axis='mel', ax=ax3, fmax=fs/2)
ax3.set_title('Mel Spectrogram')
fig.colorbar(img, ax=ax3, format='%+2.0f dB')


# Adjust the position and size of the first subplot
# To give the first subplot the same width as the second,
# call ax2.get_position() to get the second subplot’s position.
pos_ax2 = ax2.get_position()
ax1.set_position([pos_ax2.x0, pos_ax2.y0 + pos_ax2.height + 0.1, pos_ax2.width, pos_ax2.height])

# Place ax3 below ax2 and give it the same height.
ax3.set_position([pos_ax2.x0, pos_ax2.y0 - pos_ax2.height - 0.1, pos_ax2.width, pos_ax2.height])

"""
You could skip these manual adjustments and use plt.tight_layout() to resize everything automatically.
When I tried it, the original plot and the two spectrograms came out at different widths. So I worked out the sizes and adjusted them myself.
"""

plt.show()
```

-----------------------

Let’s look at the key parts of the code.

## Spectrogram

```Python
frequencies, times, Sxx = spectrogram(data, fs, nperseg=1024)
```

Here’s where we calculate the spectrogram.

- `data` is the audio signal we’re analyzing, usually a NumPy array.
- `fs` is the sampling rate, or number of samples per second. It determines the time resolution of the sampled signal. A common sampling rate for audio is 44.1 kHz.
- `nperseg` is the number of samples per segment. It sets the balance between frequency and time resolution. A larger value gives you finer frequency resolution at the cost of time resolution.

The `spectrogram` function uses the short-time Fourier transform (STFT) to show how a signal changes in the time-frequency domain. It returns the frequency array `frequencies`, the time array `times`, and an array `Sxx` that tells us the spectral power at each time and frequency.


```Python
img = ax2.pcolormesh(times, frequencies, 10 * np.log10(Sxx), shading='gouraud')
```

This is where we visualize the spectrogram.

- `times` contains the time corresponding to each column of the spectrogram.
- `frequencies` contains the frequency corresponding to each row.
- `10 * np.log10(Sxx)` converts the values in Sxx to decibels.
- `shading='gouraud'` specifies how to interpolate between colors. Gouraud shading creates a gentle gradient between neighboring colors so the image looks smooth.

## Mel spectrogram

```Python
S = librosa.feature.melspectrogram(y=norm_data, sr=fs, n_mels=128, fmax=fs/2)
```

Here we convert the audio signal to a spectrogram on the mel scale. In other words, we’re making a mel spectrogram.

- `y=norm_data` specifies the audio we’ll analyze. I’m using the normalized data here.
- `sr=fs` sets the sampling rate sr to fs, the sampling rate we read from the file.
- `n_mels=128` sets the number of filters in the mel filter bank. Increasing this gives us finer spacing between frequency bands.
- `fmax=fs/2` sets the highest frequency to analyze. By the Nyquist criterion, we generally go up to half the sampling rate.

```Python
S_DB = librosa.power_to_db(S, ref=np.max)
```

Here we convert the spectrogram values to decibels so it’s easier to see the contrast.

- `S` contains the input power values of the mel spectrogram.
- `ref=np.max` sets the reference for the decibel scale. Here we use the maximum value in S, so all the values are at or below 0 dB.
- `S_DB` contains our mel spectrogram data in decibels.

```Python
img = librosa.display.specshow(S_DB, sr=fs, hop_length=512, x_axis='time', y_axis='mel', ax=ax2, fmax=fs/2)
```

Now we plot the mel spectrogram against time and mel frequency. That makes it easy to see how the frequency content changes over time.

- `hop_length=512` is the number of samples between successive STFT frames. A larger hop spaces the frames farther apart in time, reducing time resolution. The window length controls frequency resolution.
- `x_axis='time', y_axis='mel'` puts time on the x-axis and the mel scale on the y-axis.
- `ax=ax2` tells Matplotlib which axes object to draw on. In the full example above I used ax3 for the third plot.
- `fmax=fs/2` sets the highest frequency to display.

-----------------

Here’s what I got when I ran the code.

<img src="/assets/post/mel_fig.png">

See the difference? You can really see how the frequency scale changes!!

It seems like most of the visitors to my blog read the posts on signal processing code and concepts like the FFT. Which means, sadly, nobody’s reading the paper reviews I worked so hard on... 😂😂

I guess that means a lot of us are working on the basics in this field!! I’ve still got plenty to learn myself, so I’ll keep going over the fundamentals and do my best to explain them accurately and in detail 😊😊
