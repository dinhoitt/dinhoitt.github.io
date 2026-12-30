---
layout: post
lang: en
title: "The Basics of Speech Signal Processing"
date:   2024-01-20T08:03:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "What do the lines on a spectrogram mean? Let’s look at harmonics, formants, spectra and the envelope of a speech signal."
categories: "신호-처리-이론"
cover:  "/assets/post/음성신호처리.png"
translation_key: '2024-01-20'
permalink: /en/posts/speech-signal-processing/
---

Today I thought we’d talk about speech signal processing 😄

Most generative audio AI models I’ve come across have a preprocessing step that turns sound into an image before training. Preprocessing gives the model a more meaningful representation of the audio so it can learn effectively and make more accurate predictions. The main idea is to pull out important features while reducing the complexity of the audio signal.

In this post, I’ll go over what you need to know to do that. (I’ll assume you’re familiar with the basics from a course like Signals and Systems or Digital Signal Processing.)

# Spectrogram

<img src="/assets/post/음성신호처리.png">
<figcaption>I made this image myself. If you use it, please leave a comment and remember to credit me ^^</figcaption>

A spectrogram is a way to visualize a sound or a wave. It combines features of the waveform and the spectrum. You can see how pitch (the fundamental frequency) changes over time and pick out the characteristics of different sounds.

<img src="/assets/post/스펙트로그램1.png">

# Spectrum

<img src="https://blog.kakaocdn.net/dn/Bt9MZ/btqDCY5mRRM/Pu0xZZJ9KJGh0eoZGmnz7k/img.png" srcset="https://img1.daumcdn.net/thumb/R1280x0/?scode=mtistory2&amp;fname=https%3A%2F%2Fk.kakaocdn.net%2Fdn%2F08dKa%2FbtqwP7774JQ%2F7uGNF1kuHGXucRDH6YzDZK%2Fimg.png" data-origin-width="678" data-origin-height="320" data-ke-mobilestyle="widthContent" onerror="this.onerror=null; this.src='//t1.daumcdn.net/tistory_admin/static/images/no-image-v1.png'; this.srcset='//t1.daumcdn.net/tistory_admin/static/images/no-image-v1.png';">
<figcaption>http://www.speech.cs.cmu.edu/15-492/slides/03_mfcc.pdf</figcaption>

A spectrum lets you see the characteristics of a sound at a glance, including its fundamental frequency and harmonic structure. So what’s harmonic structure??

# Harmonic structure

Are you familiar with the idea of an octave in music? You might have heard someone say a singer can go all the way up to the A in their third octave.

Go up an octave and you’re basically hearing the same note, just higher. Its fundamental frequency doubles.

Divide an octave into 12 semitones with equal ratios between them, and you can calculate the frequencies as shown below.

$$\text{Frequency ratio per semitone} = \sqrt[12]{2}$$

<img src="/assets/post/배음구조 그림.png">

# Formants and the envelope

The arrows in the spectrum above point to formants. A formant is a frequency band where sound resonates. Your vocal folds produce sound, which changes as it travels through the vocal tract. Some frequencies get amplified and others attenuated. You can think of the formants as part of a filter that shapes the harmonics, making your voice sound richer or clearer.

The curve connecting the formants is called the envelope. We can sum up the speech signal in the picture and equations below.

<img src="/assets/post/스피치.png">

$$1) s[n] = x[n]*h[n]$$

$$2) S(f) = X(f)H(f)$$

Remember how I said the vocal folds produce sound and certain frequencies then get amplified or attenuated?? If equation 1 came to mind when you read that, you must’ve paid close attention in Signals and Systems or Digital Signal Processing 😁 We can express an output signal as the convolution of the input signal and the impulse response. For speech, that’s the excitation signal from the vocal folds convolved with the response of the formant filter.

Take the Fourier transform and the convolution becomes ordinary multiplication in the frequency domain, as in equation 2. You can see what that looks like in the figure.

So to find out what gives a voice its distinctive sound, we want that curve connecting the formants, the envelope. Right?? Simply filtering in the frequency domain still leaves us with the product of two signals, which is different from the component we’re after.

So in my next post I’ll tackle the big question of how to get that envelope! That’s where the cepstrum comes in.

That’s it for the basics of speech signal processing today. Convolution and Fourier transforms are things you’d typically learn in Signals and Systems or Digital Signal Processing. If you’re studying signal processing or AI, I think you’ll be able to follow along just fine. Unless otherwise credited, the images are from the AI Signal Processing course at Kwangwoon University. I took it a while back, and going through the slides again to brush up brought back so many memories 😚😚
