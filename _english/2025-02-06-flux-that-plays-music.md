---
layout: post
lang: en
title: "Paper Review — FLUX That Plays Music"
date:   2025-02-06T13:22:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "I read FLUX That Plays Music and trace how FluxMusic uses a Diffusion Transformer and rectified flow for music generation."
categories:
  - 인공지능-분야-공부
  - 논문-리뷰
cover:  "/assets/post/flux.png"
translation_key: '2025-02-06'
permalink: /en/posts/flux-that-plays-music/
---

Today I’ll be reviewing “Flux That Plays Music” (2024) by Zhengcong Fei et al. Let’s jump right in.

# Introduction

Text-to-music systems generally use language models or diffusion models. MusicLM, MusicGen, and AudioLDM are a few well-known examples. (A little side note here. By language models I mean Transformers!! Transformers got their start in language processing, but now we use them in all sorts of fields.)

Diffusion models do a great job of modeling high-dimensional data, which makes them powerful tools for music generation. The downside is that they’re computationally expensive and sampling takes a long time. That’s where FLUX brings in __rectified flow__.

Rectified flow defines a linear path between data and noise to improve training efficiency and generation quality. This paper takes the approach used in the open-source text-to-image model Flux and applies it to music generation.

In the introduction, the authors say this is the first application of a rectified flow–based Diffusion Transformer to text-to-music generation. They report better performance and shorter training times than previous diffusion-based text-to-music models.

### Model architecture of FluxMusic

<div align="center">
	<img src="/assets/post/flux.png" alt="Model architecture of FluxMusic">
	<p><em>[Figure 1] Model architecture of FluxMusic</em></p>
</div>

The paper jumps straight into the architecture in the introduction. I’ll give you a quick tour of each part here and save the theory for the Methodology section.

1. __Caption__

    <div align="center">
	<img src="/assets/post/flux2.png" alt="Model architecture of FluxMusic">
	<p><em>[Figure 2] Model architecture of FluxMusic</em></p>
    </div>

    This part uses pretrained encoders to extract features from the input text.

    - __CLAP-L__ extracts coarse text features y. These are combined with a sinusoidal encoding of the time step for use in the modulation mechanism.

    - __T5-XXL__ extracts fine-grained text features c. The model combines c with the music sequence x as its main input.

    Say the input is “A calm and relaxing ambient track with soft piano and guitar.” CLAP-L picks up the overall mood from words like “calm” and “relaxing,”
    while T5-XXL supplies details like “soft piano” and “guitar.”

2. __Noise Latent__

    <div align="center">
	<img src="/assets/post/flux3.png" alt="Model architecture of FluxMusic">
	<p><em>[Figure 3] Model architecture of FluxMusic</em></p>
    </div>

    The input here is an initial latent representation of the music with noise added.

    Starting from a mel spectrogram, the model divides the latent representation into small patches and applies a linear transformation. Positional embeddings tell the model where each patch belongs so it can make sense of their spatial order.

3. __DoubleStream Blocks__

    <div align="center">
	<img src="/assets/post/flux4.png" alt="Model architecture of FluxMusic">
	<p><em>[Figure 4] Model architecture of FluxMusic</em></p>
    </div>

    This part stacks m DoubleStream blocks to process the text and music sequences in parallel. It learns representations for text and music separately and then brings them together through attention.

    Learning how text and music interact gives the model the initial information it needs to generate music that matches the text condition.

4. __SingleStream Blocks__

    <div align="center">
	<img src="/assets/post/flux5.png" alt="Model architecture of FluxMusic">
	<p><em>[Figure 5] Model architecture of FluxMusic</em></p>
    </div>

    Here we have a stack of n blocks. We drop the separate text stream and process only the music data. Using the combined text and music information from the previous stage, the model gradually removes noise to produce a clean music sequence.

    This stage handles the final prediction and denoising of the music data. In other words, __it helps turn the generated latent representation back into a mel spectrogram.__

    A vocoder converts the final output back into an audio waveform. Like many other diffusion-based models, this one uses [HiFi-GAN](/en/posts/hifi-gan/).


# Related Work

(_The related work section goes over the history of music generation. I’ve skipped that part and kept just the theory relevant to the model._)

As I explained in my [Diffusion](/en/posts/diffusion/) post, a typical diffusion model uses a U-Net. __FLUX swaps that U-Net for a Transformer.__ That’s what we call a __Diffusion Transformer__.

### Diffusion Transformer

A Diffusion Transformer replaces the U-Net architecture of a conventional diffusion model with a Transformer.

- __Limitations of conventional diffusion models__

U-Nets are CNN-based and good at capturing spatial correlations in the data. Scaling up the parameter count is difficult, though, and they have limitations when generating high-resolution data. The complex process of going from data to noise and back also makes sampling slow.

- __What the Diffusion Transformer improves__

The model splits the data into patches, treats them as a sequence, and uses attention to learn how the patches relate to one another. It’s easier to scale up the parameter count than with a U-Net, and the model can handle more complex data structures.

# Methodology

### Rectified Flow Trajectories

Now for the heart of the model, rectified flow.

A diffusion model transforms a data distribution $$p_{0}(x)$$ into a noise distribution $$p_{1}(x)$$ and learns the reverse process.

$$
z_t = (1 - t)x_0 + t\epsilon, \quad \epsilon \sim \mathcal{N}(0, I)
$$

Here, $$z_{t}$$ is the state vector as we move from $$p_{0}(x)$$ to $$p_{1}(x)$$. __This vector path is the idea behind rectified flow.__

$$\mathcal{p}_t(z_t)$$ is the marginal probability distribution of $$z_{t}$$ at time t.

$$
\mathcal{p}_t(z_t) = \mathbb{E}_{\epsilon} [\mathcal{p}_t(z_t | \epsilon)]
$$

What we want to determine along this path is the direction and speed at which the state $$z_{t}$$ changes at time t.

Rectified flow uses the following loss function to learn the velocity field $$v_\Theta(z, t)$$, which is the network’s output.

$$
L = \mathbb{E}_{t, \mathcal{p}_t(z | \epsilon), \mathcal{p}(\epsilon)} \left[ \| v_\Theta(z, t) - u_t(z | \epsilon) \|^2 \right]
$$

### Model Architecture

We’ve covered most of the architecture in the introduction, but there’s one piece I left out, and it’s the most important one in the paper.

<div align="center">
	<img src="/assets/post/auffusion2.png" alt="Architecture of Auffusion, a diffusion model">
	<p><em>[Figure 6] Architecture of Auffusion, a diffusion model</em></p>
</div>

The overall process is familiar.

A VAE compresses the mel spectrogram into a latent representation. We add noise to that representation and train the model to remove it in the reverse process (denoising). At generation time, the model produces a mel spectrogram that matches the caption. A vocoder (usually HiFi-GAN) then converts it back into an audio signal.

I borrowed the figure above from a paper because I think it illustrates diffusion models particularly well. __Flux follows the same steps, but the U-Net in this diagram becomes a set of Transformer-based stream blocks. That’s really the difference here.__

This model uses 10.24-second audio clips sampled at 16 kHz. (A quick aside. From the Nyquist sampling theorem, we can infer that the generated audio has a bandwidth of 8 kHz.) The model divides the VAE-compressed mel spectrogram $$X_{\text{spec}} \in \mathbb{R}^{h \times w \times c}$$ into 2×2 patches. (So we’ll end up with a grid of $$\frac{h}{2}\times\frac{w}{2}$$ patches, right?)

### Discussion

The paper also includes a discussion in the Methodology section.

- __Model at scale__. Adjusting the parameter count lets us balance performance against computational efficiency. We can change the model size by varying the number of Transformer layers, embedding dimensions, and attention heads. Table 1 shows how the authors chose those settings for each model size.

<div align="center">
	<img src="/assets/post/flux6.png" alt="Scaling law of FluxMusic model size">
	<p><em>[Table 1] Scaling the FluxMusic model</em></p>
</div>

- __Incorporating synthetic data__. The paper also talks about data synthesis. Large paired text and music datasets are hard to come by, so the authors explore improving performance by training on synthetic data. In other words, they discuss using FluxMusic itself to augment the dataset and improve the model.

# Experiments

You can probably guess the results. FluxMusic did well on both the objective and subjective metrics!! At the time of writing, it’s actually ranked second among state-of-the-art models. Check out the [paper](https://arxiv.org/abs/2409.00587) for the full experiments and results. I’ll wrap up here for today. Thanks for reading!
