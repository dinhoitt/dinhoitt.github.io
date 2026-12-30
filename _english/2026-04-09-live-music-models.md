---
layout: post
lang: en
title: "Paper Review — Live Music Models"
date:   2026-04-09T20:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "I review the Lyria team’s Live Music Models paper, including chunk-based generation, real-time streaming and interactive control."
categories:
  - 인공지능-분야-공부
  - 논문-리뷰
cover:  "/assets/post/livemusic.png"
translation_key: '2026-04-09'
permalink: /en/posts/live-music-models/
---

Hi! Today I’ll be reviewing “Live Music Models,” a paper from the Lyria team at Google DeepMind. Published in the Creative AI Track at NeurIPS 2025, it proposes a new way to think about music generation, **generating music live in real time**.

I’ll go through the introduction, method, experiments, controllable generation, and conclusion in that order.

# Introduction

## Two forms of music

The paper starts from the idea that music exists in two complementary forms.

- **A fixed, recorded work** (“music as a noun”)

- **A live performance we experience together in real time** (“music as a verb”)

Live music is deeply connected to some fundamental human experiences, including **creative flow**, **embodied expression**, and **social connection**. Even so, generative AI systems have overwhelmingly focused on offline, turn-based generation.

## Offline vs. live generation

In an **offline setting**, you provide control inputs, wait L seconds (the offline latency), and receive T seconds of audio. In a **live setting**, you continuously adjust the controls. T seconds of interaction give you T seconds of uninterrupted audio, with a delay of D seconds between your input and the audio output.

The authors argue that keeping users in a continuous loop of listening and acting encourages more active creation, lets users communicate more through the interaction, makes room for personal expression, and gives the process as much weight as the result.

## What counts as a live music model?

One of the paper’s key contributions is a clear definition of a **live music model**. To qualify, a model has to meet all three requirements.

1. **Real-time generation** with a throughput of at least 1× real time. Here the real-time factor (RTF) is T/L, so higher is faster.

2. **Causal streaming** that continuously generates audio as a function of both user controls and past audio output.

3. **Responsive control** with a delay D short enough to make live interaction practical.

Some offline models already achieve RTF ≥ 1×, but the authors argue that they lack the causal streaming or responsive control needed for live performance.

## Why open weights matter

The authors give four reasons why on-device models are particularly well suited to live music generation.

- **Lower latency** because there are no network requests

- **Greater reliability** for real-world use

- **Privacy** for the user

- **Customization** by artists

## The proposed systems

With that background in mind, the authors introduce two systems.

- **Magenta RealTime (Magenta RT)** is an open-weight model that runs on the device.

- **Lyria RealTime (Lyria RT)** runs in the cloud and is accessible through an API.

Both use **codec language modeling** at their core. A language model models the tokens produced by the SpectroStream audio codec.

What stands out to me is that Magenta RT has just **750M parameters**, 38% fewer than Stable Audio Open (1.2B) and 77% fewer than MusicGen Large (3.3B), yet it beats both on automatic metrics of music quality.

<div align="center">
	<img src="/assets/post/livemusic.png" alt="Magenta RealTime Architecture">
	<p><em>[Figure 1] Magenta RealTime Architecture</em></p>
</div>

# Method

Magenta RT is a codec language model designed to generate high-fidelity stereo audio in real time, conditioned on acoustic style. Its pipeline has three stages, **(1) SpectroStream** for audio coding, **(2) MusicCoCa** for style embeddings, and **(3) an encoder-decoder LM** for language modeling.

## Audio Tokenization via SpectroStream

I covered EnCodec and RVQ in my [MusicGen post](/en/posts/musicgen/). Similar ideas play a central role here too.

Codec language modeling uses a discrete audio codec to turn audio into tokens that look a lot like language tokens. A codec consists of a pair of functions, an encoder and a decoder, that compress and reconstruct audio with as little perceptible distortion as possible.

This paper uses a codec called **SpectroStream**. Here are the specs.

- **Sampling rate** of 48 kHz (full band)

- **Residual vector quantization (RVQ)**

- **Full bitrate** of 16 kbps (fk = 25 Hz, dc = 64, |Vc| = 1,024)

The important part here is **reducing the bandwidth for live streaming**. Generating only the first 16 of the 64 RVQ levels brings the bitrate down to **4 kbps** and sets a target throughput of 400 tokens per second for live generation. This works because of RVQ’s hierarchical structure. The lower quantization levels capture the most important acoustic information.

## Style Embeddings via MusicCoCa

MusicCoCa maps audio and text into a **shared embedding space**, letting users control musical style with either a text prompt or an audio prompt. It uses a **contrastive captioner** architecture based on MuLan and CoCa.

The **audio embedding tower (MA)** is a 12-layer ViT. It takes a log-mel spectrogram (128 channels, length 992) of 10 seconds of 16 kHz audio and processes it in 16×16 patches. The **text embedding tower (MT)** is a 12-layer Transformer that handles sequences of up to 128 tokens.

Both towers use attention pooling to produce a single **768-dimensional embedding**. The model quantizes that embedding into **12 discrete tokens** with a codebook size of 1,024 and uses them to condition the LM encoder.

Training runs for 16,000 steps with Adafactor, a learning rate of 1×10⁻⁴, and a batch size of 1,024.

## Modeling Framework

Magenta RT borrows parts of the AudioLM/MusicLM architecture and makes two key changes for live generation.

1. **Replace the hierarchical cascade of multiple LMs with a single LM.**

2. **Use chunk-based autoregression to stream indefinitely.**

### Chunk-based Autoregression

This is the key to live generation. The model only sees finite sequences during training, yet at inference time it needs to be able to keep generating indefinitely. Earlier work used sliding attention windows and relative positional encodings to handle this mismatch in length. This paper takes a different approach.

The model works in chunks of **C = 2 seconds**. Under a Markov assumption, it predicts each chunk from the **H = 5 previous chunks (10 seconds of history)**. I think of it as an improvising storyteller.

- It produces one 2-second chunk at a time.

- It only remembers the previous 10 seconds (the Markov assumption).

- Anything older than that, it forgets.

- You can give it new directions each time.

The advantages include **less error accumulation** (mistakes naturally drop out after 10 seconds), **stateless inference** (no need to keep a KV cache between chunks, making deployment easier), and **flexible control** (you can update the conditioning between chunks).

### Coarse Context

To achieve RTF ≥ 1×, the model uses a **coarse representation** for the audio context in place of the full RVQ depth. Since the lower levels in RVQ’s hierarchy capture the most prominent acoustic information, the first **four RVQ tokens** per frame are enough for the history.

| Audio | RVQ depth | Purpose |
|------|---------|------|
| **Target chunk** (next 2 seconds) | 16 levels | High-fidelity generation |
| **Context** (previous 10 seconds) | 4 levels | Capture the overall sound |

Cutting the context token count to a quarter of its original size substantially reduces the Transformer encoder’s workload. Here’s the final modeling objective.

$$P_\theta(\text{Chunk}_i \mid \text{Coarse}_{i-H:i}, c_i)$$

The encoder receives **1,012 tokens** in total (1,000 audio + 12 style).

## Encoder-Decoder Language Model

The language model is an encoder-decoder Transformer trained with the T5X framework. It’s released in T5 Base (220M) and Large (770M) configurations.

The **bidirectional encoder** processes the acoustic history and style controls into an intermediate representation. The **decoder** consists of two connected Transformer modules.

- The **temporal module** processes acoustic frames to build up temporal context. It embeds and aggregates the RVQ tokens within each frame to produce a single frame-level embedding.

- The **depth module** autoregressively predicts the RVQ indices conditioned on the preceding temporal context.

With this architecture, the **T5 Large configuration achieves an RTF of 1.8 on an H100 GPU**.

In my MusicGen post, we saw how it handled codebooks with a delay pattern. What sets Magenta RT apart is how it gets the most out of its two-stage temporal and depth decoder.

# Experiments

## Experimental setup

The training dataset contains roughly **190,000 hours** of mostly instrumental stock music. Each training example is a 12-second audio clip (10 seconds of context + a 2-second target). The team trained for **1.86 million steps** using a batch size of 512, the Adafactor optimizer, and TPU-v6e (Trillium) hardware.

For sampling, they use classifier-free guidance (CFG) with a temperature of 1.3, top-K of 40, and a CFG weight of 5.0.

## Audio quality and adherence to text prompts

Here are the results on the Song Describer Dataset with a fixed generation length of 47 seconds.

| Model | Live | Sample rate | Params | FD_openl3 ↓ | KL_passt ↓ | CLAP_score ↑ |
|------|------|-------------|--------|-------------|------------|--------------|
| **Magenta RT** | ✓ | 48 kHz | 760M | **72.14** | **0.47** | 0.35 |
| Stable Audio Open | ✗ | 44.1 kHz | 1.1B | 96.51 | 0.55 | **0.41** |
| MusicGen-stereo-large | ✗ | 32 kHz | 3.3B | 190.47 | 0.52 | 0.31 |

Magenta RT gets the best scores on FD_openl3 and KL_passt, suggesting its generated audio resembles real audio. Stable Audio Open has a slightly higher CLAP score, possibly because it uses CLAP embeddings during training.

The paper also reports that at the time of writing, Magenta RT was **the top-ranked open-weight model** on the Music Arena leaderboard.

## Evaluating musical transitions

To test a capability specific to live music models, the authors run experiments transitioning between pairs of text prompts. They linearly interpolate the MusicCoCa text embeddings over 60 seconds and measure the cosine similarity between the output audio embeddings and the conditioning embeddings. Magenta RT moves smoothly between styles while maintaining high similarity to the target embeddings throughout the transition.

# Controllable Generation

## Style Conditioning via Text and Audio

At inference time, the system takes a **weighted average** of the MusicCoCa embeddings of N control prompts (text or audio) to form a target conditioning vector.

$$\mathbf{c} = \sum_{i=1}^{N} w_i M(\mathbf{c}_i) / \sum_i w_i$$

A key advantage of MusicCoCa embeddings is that we can blend styles with **embedding arithmetic**. For example, a weighted sum of embed("techno") and embed("flute") gives a good approximation of embed("techno flute"). We can also adjust the relative influence of each concept through the weights.

**Audio prompts** give us more direct control over a particular musical style or instrument that’s hard to describe in words. The authors expect them to be more effective than text prompts because they’re closer to the training setup, where the model extracts style from the target audio.

Overall, this conditioning mechanism gives us control over high-level characteristics like **genre, style, instrumentation, and mood**.

## Audio Injection

Audio injection lets the user continuously steer generation with a **live audio stream**.

At each generation step, the system mixes the user’s input audio with the model’s output, tokenizes the mix, and feeds it back as context for the next step. The important thing is that **the user’s audio is never played back directly**. The model predicts a continuation of the past context, which includes the user’s audio. Depending on the situation, it might repeat that audio, transform it, or just pick up some of its characteristics.

The system uses **classifier-free guidance (CFG)** to control how much influence the user’s audio has.

$$(1 + w) \cdot \text{Logits}_{\text{pos}} - w \cdot \text{Logits}_{\text{neg}}$$

It runs inference on both a positive example (with the user’s input mixed in) and a negative example (model output only). The weight w controls the strength of the effect.

The authors propose two modes to deal with latency, **Free** and **Looper**.

- **Free mode** mixes in the user’s input at its original timing. It’s intuitive, but the user’s influence drops out near the end of the context.

- **Looper mode** assumes a repeating structure at a fixed tempo and mixes audio from the previous loop into the current context. It gives the user more influence, but introduces a delay of one loop and requires a specified tempo.

# Conclusion

The paper introduces a new class of generative systems called **live music models**. It proposes an interactive approach to performance that keeps a human in the loop and puts the emphasis on the **creative process**.

The authors point to two directions for future research.

- **Ultra-low-latency control** would bring today’s delay of at least two seconds down far enough for the model to behave like a real-time instrument or effects processor.

- **Multistem training** could let the model jam with the user as a musical partner and provide dynamic live accompaniment.

## Limitations

- Working in 2-second chunks means it takes at least two seconds for user input to affect the output.

- With an audio context window of at most 10 seconds, it’s hard for the model to build long-term song structures like verses and choruses on its own.

# Wrapping Up

A few things really stood out to me as I read this paper.

First, I liked how neatly the authors **defined a live music model in terms of three properties**. We’ve seen models achieve RTF ≥ 1× before, but this is the first paper I’ve seen that systematically lays out what live music requires, including causal streaming and responsive control.

Second, the combination of **chunk-based autoregression and coarse context** struck me as particularly clever. Using 2-second chunks and a Markov assumption to handle indefinite streaming, then cutting computation by using only coarse RVQ levels for the context, felt like a very practical solution.

Third, the fact that a 750M-parameter model can outperform MusicGen Large (3.3B) seems like a great example of how architecture and training strategy can matter more than scaling up the model.

Thinking about my own tinnicare project, I wonder if I could use chunk-based autoregression to stream therapeutic sounds in real time. Blending style embeddings to generate personalized sounds for individual patients could also be an interesting research topic.

That’s it for my review of “Live Music Models”! Thanks for reading.
