---
layout: post
lang: en
title: "Paper Review — Multi-Scale Sub-Band CQT Discriminator"
date:   2025-07-01T13:22:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "Why use a constant-Q transform in a vocoder discriminator? I look at frequency resolution, sub-bands and multiple scales."
categories:
  - 인공지능-분야-공부
  - 논문-리뷰
cover:  "/assets/post/msct.png"
translation_key: '2025-07-01'
permalink: /en/posts/multi-scale-sub-band-cqt-discriminator/
---

It’s been ages since I last posted. Between writing papers, running experiments, and picking a new research topic, I have no idea where the time went.

In the meantime, I released my model on [GitHub](https://github.com/dinhoitt/BemaGANv2), heard from Hugging Face, and even got a question from another researcher. It actually felt like I’d become a researcher myself. 😊

One researcher looked through my GitHub repo and suggested an approach I could try. Today I’m going to review the paper behind it.

The paper is “Multi-Scale Sub-Band Constant-Q Transform Discriminator for High-Fidelity Vocoder” (2023) by Yicheng Gu et al.

# Introduction

This paper focuses on improving GAN-based vocoders that reconstruct waveforms from intermediate representations, typically mel spectrograms.

Research on GAN-based vocoders tends to focus on either the generator or the discriminator. This paper focuses on the discriminator.

Most work on GAN-based vocoders uses STFT spectrograms during training.

That can fall short for signals like singing and speech, where different frequency bands need different amounts of attention.

That’s what led the researchers to try the constant-Q transform (CQT). It gives us more flexibility than the STFT in how we set the resolution across frequency bands.

# Multi-Scale Sub-band CQT Discriminator

The paper proposes an MS-SB-CQT discriminator architecture that can plug into any GAN-based vocoder.

It consists of sub-discriminators with identical architectures operating on CQT spectrograms at different scales.

Each sub-discriminator first sends the real and imaginary parts of the CQT separately through the proposed sub-band processing (SBP) module to get latent representations.

It then combines the two representations and sends them through convolutional layers. The output goes into the loss calculation.

<div align="center">
	<img src="/assets/post/msct.png" alt="MS-SB-CQT discriminator architecture">
	<p><em>[Figure 1] Model architecture</em></p>
</div>

Let’s go through the diagram piece by piece.

# The Strengths of the Constant-Q Transform

Let’s see why the authors make a case for the CQT.

The key is that the ratio of each frequency bin’s center frequency to its bandwidth (the Q factor) stays constant. This gives us coarser frequency resolution at high frequencies and finer resolution at low frequencies. (That’s a nice way to reflect how our ears work.)

$$Q = \frac{f_k}{\Delta f_k}$$

Organizing frequencies into octaves also gives us an efficient way to compress information.

<div align="center">
	<img src="/assets/post/msct.png" alt="Constant-Q transform in the discriminator">
	<p><em>[Figure 2] Differences between an STFT spectrogram and a CQT spectrum</em></p>
</div>

# Multi-Scale Sub-Discriminators

The authors borrow the idea of a multi-scale discriminator (MSD) to capture information at a wider range of time-frequency resolutions.

They assign sub-discriminators to CQTs with different resolution trade-offs. Since the number of bins per octave determines the resolution, they use three sub-discriminators with B set to 24, 36, and 48.

$$Q_k \overset{\mathrm{ref.}}{=} \frac{f_k}{\Delta f_k}
= \left( 2^{\frac{1}{B}} - 1 \right)^{-1}$$

$$f_k = f_1 \cdot 2^{\frac{k-1}{B}}$$



# Sub-Band Processing Module

Now let’s get back to the SBP module I mentioned earlier.

The CQT gives us flexible time-frequency resolution, but the varying window length introduces a problem.

The kernels in different frequency bins are out of sync in time.

To address this, the authors design a set of kernels that are synchronized within each octave.

That still leaves the problem of alignment across octaves. In fact, the researchers found cases in their experiments where using CQT spectrograms with this bias actually hurt vocoder quality.

The SBP module splits the real or imaginary part of the CQT spectrogram into sub-bands by octave. Each band goes through its own convolutional layer to get a representation. Finally, the module combines the representations of all the bands into one latent representation. (See Figure 1.)

# Experiments

The paper runs four experiments to answer the questions below. I’ll cover just three of them. The datasets include both speech and singing. You can find the dataset composition, implementation details, and so on in the paper.

**EQ1.** How effective is the proposed MS-SB-CQT discriminator?

**EQ2.** Does using MS-SB-CQTD and MS-STFTD together improve the vocoder further?

**EQ3.** Does MS-SB-CQTD generalize to other GAN-based vocoders?

**EQ4.** Is the proposed SBP module necessary? (I’ll skip this one.)

1. EQ1 & EQ2

	- HiFi-GAN (+C) and HiFi-GAN (+S) both outperformed HiFi-GAN.

	- HiFi-GAN (+C) outperformed HiFi-GAN (+S), with a substantial improvement in MOS.

	- HiFi-GAN (+S+C) performed best in both objective and subjective evaluations.

	This confirms the benefit of training the discriminators together. Each provides information that complements the others.

<div align="center">
	<img src="/assets/post/msct3.png" alt="Evaluation of different discriminator combinations with HiFi-GAN">
	<p><em>[Figure 3] Experimental results and comparison table</em></p>
</div>

2. EQ3

	- Training MelGAN and NSF-HiFiGAN jointly with the MS-SB-CQT and MS-STFT discriminators significantly improved both models.

	- MelGAN in particular overfit the low frequencies and ignored mid- and high-frequency components, introducing noise.

	- Adding MS-STFTD and MS-SB-CQTD helped the model capture global information in the spectrogram and improved the results.

	- The low-frequency metrics got worse, but preference tests showed a substantial improvement in overall quality.

	- NSF-HiFiGAN could already synthesize high-quality singing voices, but some frequency detail was still missing.

	- Adding the MS-STFT and MS-SB-CQT discriminators addressed this issue.

<div align="center">
	<img src="/assets/post/msct4.png" alt="Evaluation of the discriminators with MelGAN and NSF-HiFiGAN">
	<p><em>[Figure 4] Experimental results and comparison table</em></p>
</div>

I’ll wrap up here for today. Thanks for reading.
