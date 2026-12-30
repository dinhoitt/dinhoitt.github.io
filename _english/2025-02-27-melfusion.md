---
layout: post
lang: en
title: "What Is MeLFusion?"
date:   2025-02-27T13:22:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "How can an image guide text-to-music generation? I walk through MeLFusion’s visual synapse, architecture and experiments."
categories:
  - 인공지능-분야-공부
  - 논문-리뷰
cover:  "/assets/post/melfusion.png"
translation_key: '2025-02-27'
permalink: /en/posts/melfusion/
---

Today I’d like to talk about MeLFusion, the model introduced in “MeLFusion: Synthesizing Music from Image and Language Cues Using Diffusion Models” by Sanjoy Chowdhury et al. This paper was a Highlight at CVPR, a top-tier conference. It made the top 2.8%! Let’s take a look together. I’ll go through the introduction, method, experiments and results, and discussion in that order.

(I’ll skip Related Work because papers on generative AI for audio and music tend to cover much the same ground there. Also, the paper calls its method section “Synthesizing Music from Image and Text.” I’ll just call it Method.)

# Introduction

Text-to-music models generate music from a written description but can’t take visual information into account. Think about how a musician scores a movie. They look at the footage (images) as well as the screenplay (text) to get the emotions across. That’s why the authors argue we need __a music generation model that can use both images and text__.

<div align="center">
	<img src="/assets/post/melfusion2.png" alt="Introduction of Melfusion">
	<p><em>[Figure 1] Introduction of Melfusion</em></p>
</div>

Text-to-music models currently dominate music generation. Some also accept a melody or humming as an input condition, but there’s very little research on generating music from images.

There is a way to use images, as you can see at the bottom of Figure 1. Run the image through a captioning model and feed the resulting text into a text-to-music model. The trouble is that details in the image get lost and the quality suffers. The paper calls this process “tedious.”

Here’s how I’d sum up the paper’s contributions.

- The authors developed MeLFusion, a new diffusion model that generates music to match a reference image and its accompanying text.

- They built MeLBench, a new dataset of 11,250 ⟨image, text, music⟩ triplets.

- They proposed a new metric, IMSM, to quantify how well an image and a piece of music correspond.

- They reported a relative improvement of up to 67.98% in FAD.

- They outperformed previous methods in both subjective and objective evaluations, setting a new benchmark for multimodal music synthesis.

# Method

<div align="center">
	<img src="/assets/post/melfusion.png" alt="Structure of Melfusion">
	<p><em>[Figure 2] Structure of Melfusion</em></p>
</div>

I’ll break the diagram down into the blue and green sections. The blue section __extracts visual features from the image to guide music generation__. The green section __efficiently integrates those features into a text-to-music model__. Let’s work through them one at a time.

## Text-to-Image LDM

Let’s start with the blue box, which processes the image.

1. __Transforming the image with DDIM inversion__

	First, a __DDIM (denoising diffusion implicit model)__ converts the input image $$I$$ into a __latent representation__ $$z_{T}^{I}$$.

	This prepares the diffusion model for reverse sampling.

2. __Self-Attention Feature Extraction__

	During reverse diffusion, we __extract self-attention features__ from the decoder of the text-to-image LDM. Here’s how we can write the self-attention operation.

	$$
	Q = W^q f, \quad K = W^k f, \quad V = W^v f
	$$

	$$
	\text{Attention}(Q, K, V) = \text{Softmax} \left( \frac{Q K^T}{\sqrt{d_k}} \right) V
	$$

	- $$f$$ is the feature map.

	- $$W^q, W^k, W^v$$ are the weight matrices for self-attention.

	- $$d_k$$ is the attention dimension.

	- __We’ll use the extracted keys and values__ $$K^I$$ and $$V^I$$ __later when we generate the music.__

## Text-to-Music LDM with Visual Synapse

How about the green box? This is where we __combine the self-attention features we just extracted with a text-to-music model to generate music__.

1. __Text-to-Music LDM__

	We convert the music $$M$$ to a __mel spectrogram__ $$S$$, then __use AudioVAE to obtain a latent representation__ $$Z_{1}^{M}$$.

2. __Forward Diffusion Process__

	Here we gradually __turn__ $$Z_{1}^{M}$$ __into noise__ $$Z_{T}^{M}$$. The model adds noise through a __Markovian noise process__.

	$$
	q(z_t^M | z_{t-1}^M) = \mathcal{N} \left( z_t^M ; \sqrt{1 - \beta_t} z_{t-1}^M, \beta_t \mathbf{I} \right)
	$$

	- $$\beta_t$$ is the __variance schedule__ at time step $$t$$.

	- $$q(z_t^M \mid z_{t-1}^M)$$ is the __transition probability distribution__ from the previous step $$z_{t-1}^M$$ to $$z_t^M$$.

3. __Visual Synapse — Combining image and music information__

	This is the heart of the paper!! __What sets MeLFusion apart from earlier text-to-music models is that it brings image self-attention features into the music generation process.__ It combines the features using __learnable weights__ $$\alpha_l$$, one α parameter per layer.

	$$
	K_l^M = \alpha_l K_l^I + (1 - \alpha_l) K_l^M
	$$

	$$
	V_l^M = \alpha_l V_l^I + (1 - \alpha_l) V_l^M
	$$

	- $$K_l^I$$ and $$V_l^I$$ are the __self-attention features extracted in the blue box__.

	- $$K_l^M$$ and $$V_l^M$$ are the __cross-attention features used in the green box__.

	- $$\alpha_l$$ is a learnable weight that controls __how much influence the image has__.

4. __Generating music through reverse diffusion__

	Next, reverse diffusion produces the music latent representation. A VAE decoder converts it into a mel spectrogram, and a vocoder converts the mel spectrogram into a raw audio signal. The vocoder here is HiFi-GAN.

## Overall Framework

The paper lays out the whole framework nicely as an algorithm. It’s worth a look.

<div align="center">
	<img src="/assets/post/melfusion4.png" alt="MeLFusion: Training and Sampling">
	<p><em>[Algorithm] MeLFusion training and sampling</em></p>
</div>

# Experiments and Results

For the experiments, the authors introduced __MeLBench__, a dataset of ⟨image, text, music⟩ triplets. They also ran experiments on an extended version of MusicCaps.

<div align="center">
	<img src="/assets/post/melfusion5.png" alt="Structure of Melfusion">
	<p><em>[Figure 3] The distribution of different genres in MeLBench</em></p>
</div>

## IMSM (Image-Music Similarity Metric)

As I mentioned in the introduction, the authors proposed a new evaluation metric called IMSM. Here’s the equation.

$$
A_{\text{IMSM}} = A_{\text{CLIP}} A_{\text{CLAP}}^T
$$

The math is simple. We take the dot product of CLIP similarities between __images and captions__ and CLAP similarities between __audio and captions__. In other words, the metric uses __text as a bridge__ to describe the relationship between an image and a sound. (How do people come up with ideas this simple and ingenious... I’m genuinely impressed.)

<div align="center">
	<img src="/assets/post/melfusion6.png" alt="Results of Experiments">
	<p><em>[Table 1] Experimental results</em></p>
</div>

As you can see in the table, the authors report that MeLFusion performs better.

# Discussion

- The IMSM score is fairly high (0.83), but there’s still a gap to a perfect match (1.0). The authors plan to explore ways to better capture how the emotions, mood, and colors of an image relate to sound.

- The model is computationally expensive. It runs two LDMs, after all! The authors plan to use lighter diffusion models and design a more efficient U-Net.

- Even though the authors built MeLBench by expanding MusicCaps, the dataset is still limited in size.

# Wrapping Up

The paper also talks about future work, including plans to extend the approach to video-based music generation. This one really left an impression on me.

The idea is so simple, and yet I kept wondering how anyone thought of it in the first place. (Let’s just say I caught a glimpse of what I’m up against in grad school...) It also hit me that a paper this cleanly written, with such a clear point and such a good idea, can stand out even at a top-tier conference. I guess I’d better study hard so I can write a paper like this myself. 😂😂 That’s all for today! Thanks for reading.
