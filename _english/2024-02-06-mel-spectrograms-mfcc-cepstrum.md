---
layout: post
lang: en
title: "Mel Spectrograms vs. MFCCs, with a Detour into the Cepstrum"
date:   2024-02-05T03:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "I work through the cepstrum, the mel scale and the steps that turn a spectrogram into MFCCs for audio models."
categories:
  - 신호-처리-이론
cover:  "/assets/post/post_mfcc.png"
translation_key: '2024-02-06'
permalink: /en/posts/mel-spectrograms-mfcc-cepstrum/
---

Today we’re going to talk about mel spectrograms and MFCCs!!

But first, there’s something we need to know!! Remember the envelope from [The Basics of Speech Signal Processing](/en/posts/speech-signal-processing/)? At the end, I promised we’d talk about the cepstrum. Well, to understand MFCCs, we need the cepstrum!! So let’s learn about that together in this post, too.

1. The cepstrum

    <img src="/assets/post/스피치.png">

    $$1) s[n] = x[n]*h[n]$$

    $$2) S(f) = X(f)H(f)$$

    Remember this picture and these equations?? If you don’t, please take a minute to read [The Basics of Speech Signal Processing](/en/posts/speech-signal-processing/) first 😁😁

    What we ultimately wanted was the envelope!! Equation 2 is a product in the frequency domain, and the part we want is H(f).

    X(f) is the rapidly varying part of the spectrum. Think of it as the fast, high-frequency component of the variation. H(f), on the other hand, varies slowly, so we can think of it as the low-frequency component. Can we get H(f) by simply applying a low-pass filter (LPF) to S(f)?? No. That’s because S(f) is a *product* of two signals in the frequency domain.

    If we could turn that product into a sum, we could just use an LPF to separate out H(f). How do we do that?? Take the log! Remember the rule for adding logarithms from high school math?? That’s the one!! It’s such a simple idea, and yet it changes everything 😋😋

    <img src="/assets/post/log-signal.png">

    As the graph shows, we’ve gone from $$S(f) = X(f)H(f)$$ to $$c[n] = v[n] + u[n]$$.

    In other words, the inverse Fourier transform of $$\log S(f)$$ gives us $$c[n] = v[n] + u[n]$$.

    We can write the inverse Fourier transform of $$\log X(f)$$ as $$u[n]$$, which lies higher up on the time axis. The inverse Fourier transform of $$\log H(f)$$ is $$v[n]$$, which lies lower down.

    We call c[n] the *cepstrum* of S(f). It’s a pun! Take “spec-trum,” flip the first few letters around and you get “ceps-trum” 🤣🤣 So in the figure above, u[n] is the high-time cepstrum, and v[n] is the low-time cepstrum, right?!!

    When we let only certain frequency bands through in the frequency domain, we call it filtering, right?? In the cepstrum, we call it *liftering*. They did it again, “filt-ering” to “lift-ering” 😂😂

    One last thing. What domain is n in?? We call it “frequency” in the spectrum, so in the cepstrum it’s “quefrency” hahahaha. I think that one’s a bit of a stretch 😅😅

2. MFCC (Mel-Frequency Cepstral Coefficient)

    <img src="https://i.imgur.com/Pn5LGTk.png">
    Image from <https://ratsgo.github.io/speechbook/docs/fe/mfcc>

    Ready to talk about MFCCs now? MFCCs are features we can extract from an audio signal. They’re numbers that capture what makes a sound distinctive. In slightly more technical language, they’re a set of coefficients that together represent the short-term power spectrum of a sound, based on a linear cosine transform of a log power spectrum on a nonlinear mel frequency scale. A mouthful, right 🙄🙄 It’s easier to think of them as audio features we get by doing cepstral analysis on mel frequencies. Of course, to understand that we need to know what the mel scale is. Let’s take it one step at a time.

    - Mel-Scale

    We measure frequency in hertz (Hz). When we map frequencies in Hz to bands on the mel scale, we call it mel filtering.

    The mel scale is modeled on the human ear. Our hearing isn’t linear. We’re less sensitive to changes at high frequencies and more sensitive to changes at low frequencies. In other words, the higher a sound’s frequency, the harder it is for us to pick out a change. Sounds like a logarithmic scale would be a better fit for our ears, right?? The formula below uses a log scale to convert frequencies in Hz into the more ear-friendly mel scale.

    $$Mel{x} = 2595 \times log_{10}(1 + x/700)$$

    So let’s go through it slowly one more time. Take the spectrum of a speech signal, convert it to the mel scale, and do a cepstral analysis. The coefficients you get are the audio features we call MFCCs!!

3. Mel-Spectrogram

    Once you understand MFCCs, mel spectrograms are a piece of cake!! Remember the spectrogram from [The Basics of Speech Signal Processing](/en/posts/speech-signal-processing/)?? It has a frequency axis. Map that axis to the mel scale and you’ve got a mel spectrogram!! Pretty easy, right? :) 😎😎

Now let’s compare the features.

# Mel-Spectrogram vs Spectrogram

<img src="https://wikidocs.net/images/page/193588/melspec.png">
Image from <https://wikidocs.net/193588>

### Spectrogram

- Shows the frequency content of a signal over time in detail.
- Useful for analyzing speech, music, and environmental sounds.

### Mel-Spectrogram

- Represents sound in a way that fits naturally with applications like speech recognition.
- Emphasizes lower frequencies, reducing unnecessary information and making processing more efficient.

# Mel-Spectrogram vs MFCC

<img src="https://librosa.org/doc/main/_images/librosa-feature-mfcc-1_00.png">

### Mel-Spectrogram

- From the point of view of correlation, it’s easy to see relationships between frequency components.
- Some detail at high frequencies can be lost. Highly correlated data can also carry redundant information, which can be a problem in certain applications.

### MFCC

- Decorrelation lets the coefficients carry more independent information, making processing efficient. This is especially useful in speech recognition.
- Performance can suffer with noisy data.
- More complex calculations require additional computing resources.

-------------------------

Are the differences a little clearer now?? Comparing them side by side really helped me sort things out. If you’re still confused, here’s my very, very condensed version!!

__Use a mel spectrogram when you want to look at a sound, and MFCCs when you need features you can analyze separately, as in phoneme segmentation.__

The section on the cepstrum does take a bit of signal processing background, but I tried to make the comparison of spectrograms, mel spectrograms, and MFCCs accessible to everyone. I actually shared this material with a medical professor who hadn’t studied signal processing on a joint project our lab is working on. That’s how much I had someone outside the field in mind when I put this together.

These features often come up in preprocessing for audio AI models. Your choice of preprocessing can make a huge difference in performance. Recent generative audio models like Auffusion and AudioLDM2 use mel spectrograms, while the [deep learning algorithm for assessing hypernasality](/en/posts/deep-learning-hypernasality-2/) I reviewed uses MFCCs. It’s worth getting to know each feature so you can pick the right preprocessing for the job ☺☺

P.S. Unless otherwise credited, the images in today’s post are from the AI Signal Processing course at Kwangwoon University.

Thanks for reading such a long post 😉😉
