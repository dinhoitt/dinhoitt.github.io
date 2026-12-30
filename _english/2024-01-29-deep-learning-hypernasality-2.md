---
layout: post
lang: en
title: "Measuring Hypernasality with Deep Learning, Part 2"
date:   2024-01-29T03:15:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "I walk through the speech datasets, neural network and posterior probabilities behind the objective hypernasality measure."
categories: "논문-리뷰"
cover:  "/assets/post_논문리뷰1.png"
translation_key: '2024-01-29'
permalink: /en/posts/deep-learning-hypernasality-2/
---

Picking up where we left off, here’s the rest of my review of Mathad, Vikram C., et al. “A deep learning algorithm for objective assessment of hypernasality in children with cleft palate.” *IEEE Transactions on Biomedical Engineering* 68.10 (2021), 2986–2996.

In [Part 1](/en/posts/deep-learning-hypernasality-1/), we looked at cleft palate and oral and nasal articulation. Now let’s dig into the datasets and see how the authors put their DNN together 😀😀 You’ll also see a feature called MFCC come up in preprocessing. I’ll explain that in a later post on [signal processing](/en/posts/mel-spectrograms-mfcc-cepstrum/) 😊😊👍👍

# DATABASES

1. Healthy Speech Corpus

   First, the authors trained a DNN on 100 hours of typical speech from the LibriSpeech database. The recordings are in English, from 251 adults (125 men and 126 women).

2. Americleft Database

   The Americleft database contains speech samples from 60 children with cleft palate (CP), 37 boys and 23 girls, and 10 children with typical speech, 6 boys and 4 girls.

3. NMCPC Database

   The NMCPC database contains American English speech samples from 10 controls (8 boys and 2 girls) and 41 children with CP (22 boys and 19 girls). The mean age was 9.2 ± 3.3 years. It’s a publicly available database you can request from Dr. Luis Cuadros at the New Mexico Cleft Palate Center.

# METHODS

<img src="/assets/post/cp_dnn_model.png">
Fig3

Figure 3 shows the DNN the authors used to classify sounds as NC, OC, NV, or OV.

### Model architecture

This is a feedforward neural network with a 39-dimensional MFCC input layer, hidden layers with 1,024 units each, and a four-dimensional softmax output layer. The output layer gives us the posterior probabilities for NC, OC, NV, and OV. (If I get the chance, I’ll do a post on what posterior probabilities are 😁)

### Training the DNN

First, the authors aligned and labeled the 100 hours of typical speech recordings in LibriSpeech and their transcripts at the phoneme level using the Montreal Forced Aligner (MFA). (MFA uses machine learning to align speech with phonemes.) They grouped the segmented phonemes into four classes, NC, OC, NV, and OV.

The speech was sampled at 16 kHz and processed in short frames using a 20 ms Hamming window with 10 ms of overlap. For each 20 ms frame, the model took a 39-dimensional feature vector comprising 13 mel-frequency cepstral coefficients (MFCCs), their velocity (Δ) coefficients, and their acceleration (ΔΔ) coefficients. The network learned to distinguish the four phoneme classes. Each frame had a label indicating its class. The authors used categorical cross-entropy to calculate the loss and the Adam optimizer to estimate the network parameters. They trained the network for 25 epochs at a learning rate of 0.001.

### Using DNN posterior probabilities as nasality features

For each input frame, the DNN gives us four posterior probabilities, one for each class (NC, OC, NV, OV).

<img src="/assets/post/그림5.png">
Fig.5

As Figure 5 shows, an increase in P(NC) or P(NV) indicates nasality in a consonant or vowel, respectively. So the authors use these posterior probabilities as nasality features to calculate the Objective Hypernasality Measure (OHM).

### Calculating OHM

$$OHM(x_i) = \max \left( \log \left( \frac{P(NC|x_i)}{P(OC|x_i)} \right), \log \left( \frac{P(NV|x_i)}{P(OV|x_i)} \right) \right)$$

OHM is the measure of hypernasality proposed in this paper. Remember [Part 1](/en/posts/deep-learning-hypernasality-1/)??

What if someone says a sentence with no nasal consonants, yet P(NC) is high?? In other words, what if
$$P(NC|x_i)$$
is high?? The OHM goes up, which suggests hypernasality, right?? The reasoning behind OHM is surprisingly simple.

But why take the larger of the consonant and vowel scores?? The paper doesn’t go into much detail, so I gave it some thought. For one thing, some sentences don’t have a single nasal vowel. You can even say a nasal vowel without nasalizing it if you try. So within one sentence, the consonants might suggest hypernasality while the vowels don’t, right?? My guess is they took the maximum to keep things simple and get a more accurate measure of the degree of hypernasality.

# Wrapping up

That’s as far as I’ve read. The rest of the paper discusses the validity of OHM. It doesn’t go into much more detail on the architecture or the theory behind the AI model.

There’s so much research on AI in medicine these days. Out of all those areas, I happened to get the chance to join a research project in this one, which is what got me reading this paper.

Some of you may have been wondering what that MFA model was when it came up earlier!! Maybe I’ll read up on that one for my next paper review. Thanks for sticking with me through such a long post 😊😊
