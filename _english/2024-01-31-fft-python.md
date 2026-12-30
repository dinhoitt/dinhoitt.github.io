---
layout: post
lang: en
title: "The FFT with Python"
date:   2024-01-31T03:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "What makes the FFT fast? I compare it with the DFT, then load an audio file in Python and plot its frequency spectrum."
categories:
  - Python
  - 신호-처리-이론
cover:  "/assets/post/fft_cover.png"
translation_key: '2024-01-31'
permalink: /en/posts/fft-python/
---

Today we’re going back to the basics of digital signal processing!! I’ll give you a quick introduction to the FFT, then we’ll try it out in Python. I’m assuming you know the basics of digital signal processing and the DFT 😄 If I get a chance later, I’ll do a post on digital signal processing theory for absolute beginners, too 😋😋

# The basics of the FFT

The fast Fourier transform (FFT) is an algorithm for computing the discrete Fourier transform (DFT) quickly. Here’s the definition of the DFT.

<img src="/assets/post/DFT정의.png">

Calculating it directly from the definition takes O(N²) operations. The FFT needs just O(N log N), which makes it incredibly fast. I’ve included this figure to make Big O notation a bit easier to visualize.

<img src="https://velog.velcdn.com/images/welloff_jj/post/5d29a3fb-c5e1-4f81-919b-7ddfd774add5/%E1%84%87%E1%85%B5%E1%86%A8%E1%84%8B%E1%85%A9.jpeg">
<figcaption>Image from velog.io/@welloff_jj/Complexity-and-Big-O-notation</figcaption>

# FFT VS DFT

Let’s compare runtimes by looking at the code. Here’s part of a DFT I wrote in C using the standard libraries for an assignment. There was just one problem. I used four nested for loops! The image I was working with was a 512 × 512 Lena.raw file, and I kid you not, the DFT took hours to run.

So what happens if we use an FFT here instead??

```C
// Function to compute the 2D DFT
void computeDFT(unsigned char* imageData, double* outputReal, double* outputImag) {
    for (int u = 0; u < WIDTH; u++) {
        for (int v = 0; v < HEIGHT; v++) {
            double sumReal = 0.0;
            double sumImag = 0.0;

            for (int x = 0; x < WIDTH; x++) {
                for (int y = 0; y < HEIGHT; y++) {
                    int index = y * WIDTH + x;
                    double angle = 2 * PI * ((u * x / (double)WIDTH) + (v * y / (double)HEIGHT));
                    sumReal += imageData[index] * cos(angle);
                    sumImag += -imageData[index] * sin(angle);
                }
            }

            outputReal[u + v * WIDTH] = sumReal;
            outputImag[u + v * WIDTH] = sumImag;
        }
    }
}
```

The first snippet is part of my C code for the DFT, and the one below is for the FFT. Both use the standard libraries. See how those four nested loops are gone? With just two nested loops, the speed difference is ridiculous.

```C
// 2D FFT implementation
void fft2D(Complex* data, int width, int height) {
    // Apply 1D FFT row-wise
    for (int y = 0; y < height; y++) {
        fft1D(data + y * width, width);
    }

    // Apply 1D FFT column-wise
    Complex* temp = (Complex*)malloc(sizeof(Complex) * width);
    for (int x = 0; x < width; x++) {
        for (int y = 0; y < height; y++) {
            temp[y] = data[y * width + x];
        }

        fft1D(temp, height);

        for (int y = 0; y < height; y++) {
            data[y * width + x] = temp[y];
        }
    }

    free(temp);
}
```
-------------------------

See why we use the FFT to compute the DFT now?? Let’s get our hands on the FFT in Python. You can use any MP3 file for this exercise. I think you’ll find a 1D signal much more intuitive than a 2D image!!

The diagram below shows what we’re going to do.

<img src="/assets/post/과정.png">

- Check the amplitude of the audio signal in the time domain.
- Apply the FFT and check the amplitude in the frequency domain.
- Apply a band-pass filter and look at the amplitude in the frequency domain again.
- Check the amplitude of the filtered signal back in the time domain.

Here’s the Python code. Try typing it out line by line. Once you see how it all fits together, the FFT should make a lot more sense.

```Python
import numpy as np
import matplotlib.pylab as plt
import pandas as pd
from scipy.io import wavfile
from scipy.signal import spectrogram
from scipy.fft import fft, ifft
from pydub import AudioSegment

# Load the MP3 file
audio = AudioSegment.from_file(r"C:\Users\Home\Desktop\testfft.MP3")
# Convert the MP3 to mono and export it as a WAV file
"""
For this FFT we want a one-dimensional audio signal.
Most MP3 files are stereo, with separate left and right channels.
Since MP3 is a compressed format, we’ll work with an uncompressed WAV file.
"""
audio = audio.set_channels(1)
audio.export("C:/Users/Home/Desktop/testfft.wav", format="wav")

# Load the WAV file
fs, data = wavfile.read("C:/Users/Home/Desktop/testfft.wav")

# Convert the data to floating point
data_float = data.astype(np.float64)

# Find the maximum absolute value
max_val = np.max(np.abs(data_float))

# Normalize the signal by dividing by its maximum absolute value
norm_data = data_float / max_val

# Create the time axis
time = np.arange(0, len(data)) / fs

# Plot the normalized time-domain signal
plt.figure(figsize=(12, 6))
plt.plot(time, norm_data)
plt.title('Nomalized Signal in Time Domain')
plt.xlabel('Time(seconds)')
plt.ylabel('Amplitude')
plt.show()

# Apply a Hamming window
hamming_window = np.hamming(len(norm_data))
windowed_data = norm_data * hamming_window

# Compute the FFT
fft_data = fft(windowed_data)

# Plot the frequency spectrum
frequencies = np.linspace(0, fs, len(fft_data))
plt.figure(figsize=(12, 6))
plt.plot(frequencies[:len(frequencies)//2], np.abs(fft_data)[:len(frequencies)//2]) # plot only the positive frequencies
plt.title('Frequency Spectrum')
plt.xlabel('Frequency (Hz)')
plt.ylabel('Amplitude')
plt.show()

# Create an array of frequencies
frequencies = np.linspace(0, fs, len(fft_data)//2)

# Apply the band-pass filter
f_low = 1500
f_high = 6000
band_pass_filter = (frequencies >= f_low) & (frequencies <= f_high)
fft_data_filtered_half = fft_data[:len(fft_data)//2]
fft_data_filtered_half[(frequencies < f_low) | (frequencies > f_high)] = 0

# Extend the filtered data to the full FFT length, preserving symmetry
fft_data_filtered = np.concatenate((fft_data_filtered_half, np.conj(fft_data_filtered_half[-2:0:-1])))

# Transform the filtered signal back to the time domain
filtered_data = ifft(fft_data_filtered)

# Keep only the real part of the time-domain signal
filtered_data_real = np.real(filtered_data)

# Plot the filtered signal in the frequency domain
plt.figure(figsize=(12, 6))
plt.plot(frequencies[:len(frequencies)//2], np.abs(fft_data)[:len(frequencies)//2])
plt.title('Filtered Frequency Spectrum')
plt.xlabel('Frequency (Hz)')
plt.ylabel('Amplitude')
plt.show()

# Adjust the time array to match the length of the filtered signal
time = time[:len(filtered_data_real)]

# Plot the filtered signal in the time domain
plt.figure(figsize=(12, 6))
plt.plot(time, filtered_data_real)
plt.title('Filtered Signal in Time Domain')
plt.xlabel('Time (seconds)')
plt.ylabel('Amplitude')
plt.show()

# Undo normalization
filtered_data_unnormalized = filtered_data_real * max_val

# Convert to 16-bit integers
filtered_data_int16 = np.int16(filtered_data_unnormalized)

# Save the filtered signal as a WAV file
wavfile.write('C:/Users/Home/Desktop/testfft_filtered.wav', fs, filtered_data_int16)
```

Here’s the result. The filter worked nicely, and you can see the frequency characteristics of the audio signal.

<img src="/assets/post/fft1.png"><img src="/assets/post/fft2.png"><img src="/assets/post/fft3.png"><img src="/assets/post/fft4.png">

Next time we’ll plot a spectrogram alongside the graphs we just made. This was a long post, but I think we packed a lot into it!

Hope this helped 😁😁
