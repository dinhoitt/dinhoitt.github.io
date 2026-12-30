---
layout: post
lang: en
title: "How Diffusion Models Work"
date:   2024-02-07T14:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "I unpack the forward and reverse processes in diffusion models and the math behind latent diffusion for audio generation."
categories:
  - 인공지능-분야-공부
cover:  "/assets/post/auffusion_image.png"
translation_key: '2024-02-07'
permalink: /en/posts/diffusion/
---

There’s a lot going on in generative audio AI research lately. I’ve been reading papers on two of the newest models, [Auffusion](https://auffusion.github.io/) and [AudioLDM2](https://audioldm.github.io/audioldm2/). Follow the links if you want to learn more about each one.

To understand either model, you need to know a few things they have in common, including diffusion, HiFi-GAN, the Transformer, and VAEs. I’ll start with diffusion in this post. Later on, I’ll write about how the two models are built and where they differ. Fair warning, there’s a lot of math in this one and it might get tricky 🙄🙄

Both papers use a latent diffusion model (LDM), so let’s look at latent diffusion, the idea behind Stable Diffusion.

1. Diffusion Overview

    Diffusion models are a type of deep generative model. They generate data.

    <img src="https://miro.medium.com/v2/resize:fit:720/format:webp/1*xc2Y6jwIUhfEGxJLytU1RA.png">
    Image from <https://miro.medium.com/v2/resize:fit:720/format:webp/1*xc2Y6jwIUhfEGxJLytU1RA.png>

    An LDM takes a latent embedding z as its input in place of pixel values x, so I’ll use z for the input throughout this post.

    As you can see in the figure, diffusion has a forward process and a reverse process. In the forward process, we add Gaussian noise according to a _fixed_ rule. In the reverse process, we subtract a _learned_ estimate of the Gaussian noise. Ultimately, we want the distribution of the images we get after going forward and then backward to resemble the input image distribution. If we can work out how much noise was added to the image, we should be able to go from a noisy image $$z_T$$ back to a real image $$z_0$$, right? That also means we can start with randomly generated noise $$z_T$$ and run reverse diffusion to generate a complete image $$z_0$$.

    Let’s take a closer look at each process.

2. Forward process

    In the forward process, we need to know the noise distribution. Why? Because we’ll use information from the forward process when we train the reverse process. We define the forward process as a fixed Markov chain from the data $$z_0$$ to the latent variable $$z_T$$. Here’s how we write that mathematically.

    $$q(z_1,z_2, ... , z_T \vert z_0) = \prod_{t=1}^{T} q(z_t \vert z_{t-1})$$

    Let’s break that down.

    $$q(z_1,z_2, \ldots, z_T \vert z_0)$$ is the conditional probability density of passing through the successive states $$z_1$$ through $$z_T$$ as we add noise, given the original data $$z_0$$.

    $$\prod_{t=1}^{T}$$ is probably familiar to you!! Multiply all the terms from t = 1 to T. Think of it as the multiplication version of sigma.

    $$q(z_t \vert z_{t-1})$$ is the distribution of the state $$z_t$$ at step t given the previous state $$z_{t-1}$$.

    In short, this equation models how we gradually add noise. We describe each change with a conditional probability distribution, then multiply the terms for all the steps to describe the whole forward process.

    We can write $$q(z_t \vert z_{t-1})$$ as follows.

    $$q(z_t \vert z_{t-1}) := \mathcal{N}(z_t; \sqrt{1 - \beta_t}z_{t-1}, \beta_t I)$$

    Let’s take it piece by piece.

    $$\mathcal{N}(z_t; \sqrt{1 - \beta_t}z_{t-1}, \beta_t I)$$ is a multivariate normal distribution with mean $$\sqrt{1 - \beta_t}z_{t-1}$$ and covariance $$\beta_t I$$. Here $$I$$ is the identity matrix, so the variables are independent and all have the same variance.

    In $$\sqrt{1 - \beta_t}z_{t-1}$$, the term $$\sqrt{1 - \beta_t}$$ is the scaling factor we apply to the previous state $$z_{t-1}$$ before adding noise at each diffusion step. It helps preserve information, control how much noise we introduce, and set things up for the reverse process. Let’s go into each of those.

    - **Preserving information.** The scaling factor lets us keep some of the information in $$z_{t-1}$$ while adding new noise. The closer $$\beta_t$$ is to 0, the more information we keep. The closer it is to 1, the more information we lose to noise.

    - **Controlling the noise.** As we gradually add noise to the data, we move away from the original data distribution. By adjusting how much of the original signal we retain at each step, the scaling factor gives us fine control over this process.

    - **Preparing for the reverse process.** Defining how noise enters the data in the forward process sets up the model to learn how to recover the data in the reverse process.

    $$\beta_t I$$ defines the variance of the added noise. It controls how much noise we add at each step and can change over time.

    The whole procedure turns our initial latent data $$z_0$$ into a noisy latent variable $$z_T$$ according to a predetermined noise schedule $$\beta_1,\ldots,\beta_T$$. Each $$\beta_t$$ is a small positive constant. The transition $$q(z_t \vert z_{t-1})$$ adds a little Gaussian noise to the previous state. It specifies how much information we retain from $$z_{t-1}$$ and how much noise we add to create the new state $$z_t$$. This way we simulate moving farther and farther from the original data as the noise builds up.

3. Reverse process

    As I mentioned earlier, the goal of the reverse process is to recover a sample starting from Gaussian noise $$z_T$$. We use trainable parameters $$\theta$$ to transform the latent variable from $$z_T$$ back to $$z_0$$. Here’s the equation.

    $$p_{\theta}(z_0, \ldots, z_{T-1}\vert z_T) := \prod_{t=1}^{T} p_{\theta}(z_{t-1}\vert z_t)$$

    Let’s break it down again.

    $$p_{\theta}(z_0, \ldots, z_{T-1}\vert z_T)$$ describes the entire probabilistic process of tracing our way back from the noisiest state $$z_T$$ to the original data $$z_0$$ using the model parameters $$\theta$$.

    $$\prod_{t=1}^{T}$$ tells us to multiply the denoising transition probabilities $$p_{\theta}(z_{t-1}\vert z_t)$$ for each time step t. In other words, the full reverse process is a product of successive denoising steps.

    We can write $$p_{\theta}(z_{t-1}\vert z_t)$$ as follows.

    $$p_{\theta}(z_{t-1}\vert z_t) := \mathcal{N}(z_{t-1}; \mu_{\theta}(z_t, t), \Sigma_{\theta}(z_t, t))$$

    This is the conditional probability distribution of the next state $$z_{t-1}$$ given the noisy state $$z_t$$.

    $$\mu_{\theta}(z_t, t)$$ is the mean vector and $$\Sigma_{\theta}(z_t, t)$$ the covariance matrix. They depend on the model parameters θ, which the model optimizes during training.

    So this reverse process is how a diffusion model learns to recover the original data from noisy data.

4. Architecture

    If you’ve followed along so far, you’ve probably got a feel for how diffusion proceeds. So how is the model itself put together?

    <img src="https://ffighting.net/wp-content/uploads/2023/08/image-41.png">
    Image from Rombach, Blattmann et al. (2022)

    As the figure shows, this diffusion model uses a U-Net. U-Nets are particularly good at producing output at the same resolution as the input. The U-Net also receives conditioning information such as text or an image through a separate input, represented here with $$\tau$$. The diffusion model uses cross-attention to incorporate that information.

5. Loss function

    Finally, let’s look at the diffusion loss function. Here’s a quick recap of what a loss function does.

    - **Measuring performance.** The loss tells us how well the model is doing. A low loss means the predictions are good, and a high loss means they’re off.

    - **Guiding training.** The model updates its parameters in a direction that reduces the loss.

    - **Gradient descent.** Most optimizers use some form of gradient descent to find a minimum of the loss function. They calculate the gradient (the derivatives) and adjust the parameters in a direction that reduces the loss.

    There’s a lot to consider when choosing a loss function. What kind of problem are we solving? Regression, classification, structured prediction? The characteristics and distribution of the data also matter when choosing between MSE, MAE, and so on. I’m going to describe the loss from Auffusion here. If you’re reading a different paper, I’d suggest checking which loss that paper uses.

    $$\mathcal{L}_{\theta} = \|\epsilon_{\theta}(z_t, t, \tau) - \epsilon\|_2^2$$

    In this paper, the authors use the loss to fine-tune the U-Net diffusion module as it models the distribution of the audio representation $$z_0$$ given a text prompt $$\tau$$. The text-guided denoising network $$\epsilon_{\theta}(z_t, t, \tau)$$ is a U-Net with cross-attention components for the text guidance $$\tau$$. Here $$z_t$$ is the noisy data and t is a randomly selected time step.

    $$\epsilon$$ is Gaussian noise sampled from the standard normal distribution $$\mathcal{N}(0,I)$$. The loss function $$\mathcal{L}_{\theta}$$ aims to minimize the mean squared error (MSE) in noise space. In other words, we want to minimize the squared difference between the noise the denoising network predicts and the noise we actually added.

That’s it for diffusion. This was a really tough one! I’d recommend reading it slowly a few times. I typed out the equations myself, so there may be typos. I hope this post comes in handy as a reference when you’re reading papers on LDMs. Next up is HiFi-GAN.

Thanks for reading such a long post 😊😊
