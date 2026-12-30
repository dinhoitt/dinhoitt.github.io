---
layout: post
lang: en
title: "What Is a Variational Autoencoder (VAE)?"
date:   2024-02-28T13:22:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "I compare autoencoders with variational autoencoders and explain how sampling and the loss function fit together."
categories:
  - 인공지능-분야-공부
  - 논문-리뷰
cover:  "/assets/post/VAE_Basic.png"
translation_key: '2024-02-28'
permalink: /en/posts/variational-autoencoders/
---

Today I want to talk about variational autoencoders (VAEs). Kingma and Welling introduced the VAE in their 2013 paper “Auto-Encoding Variational Bayes.” Along with the basic principles of the VAE, they proposed a new way to do variational Bayesian inference using deep learning. The paper laid the theoretical groundwork for VAEs and opened up a whole range of possible applications.

Some of the math gets pretty involved, so for those of you who just want the basic idea, I’ll give you an overview first. Then we’ll go into the details 😁😁

# The VAE in a nutshell

For a dataset of independent and identically distributed (i.i.d.) observations with continuous latent variables per data point, the authors propose the Auto-Encoding Variational Bayes (AEVB) algorithm. AEVB makes learning and inference particularly efficient by using the Stochastic Gradient Variational Bayes (SGVB) estimator and optimizing a recognition model that can approximate the posterior efficiently through simple ancestral sampling. We can then learn the model parameters without running an expensive iterative inference procedure like MCMC for each data point. Once trained, the approximate posterior inference model can also be used for recognition, denoising, representation, and visualization. Use a neural network as the recognition model and you’ve got a VAE.

- **Combining variational inference and deep learning.** One of the paper’s key contributions is a way to combine the two so we can efficiently train complex probabilistic models on large datasets. This is particularly useful in generative modeling, where it works well for high-dimensional data.

- **Minimizing reconstruction error and KL divergence.** These are the two quantities we want to minimize when training a VAE. Reconstruction error measures the difference between generated and real data. Kullback–Leibler (KL) divergence measures the difference between the approximate posterior and prior distributions of the latent variables. Optimizing these terms helps the model learn an efficient latent representation that we can sample from meaningfully.

- **Training with stochastic gradient descent.** VAEs train with stochastic gradient descent (SGD) and its variants. This lets us train on large datasets, making the model more scalable and practical.

- **Applications.** VAEs have uses in image generation, speech recognition, text modeling, and more. The experiments in this paper demonstrate how a VAE can model complex data structures and generate new data.

The paper had a broad impact on machine learning and AI by giving us a powerful way to learn complex data distributions and generate new data. VAEs also helped inspire further work on other generative models, including GANs, and they’re still a major topic of research.

-----------------

Now let’s get into what the paper says about VAEs, equations and all.

# Taking the VAE apart

1. __Method__

    <img src="/assets/post/vae_method.png">

    The approach in the paper’s methods section can be used to derive a lower-bound estimator (a stochastic objective function) for a range of directed graphical models with continuous latent variables. Let’s go over the notation.

    - $$Z$$ represents the latent variables in the model.
    - $$X$$ represents the observed data points the model is trying to learn from.
    - $$\theta$$ represents the parameters of the generative model.
    - $$\phi$$ represents the variational parameters. We learn them through variational inference alongside $$\theta$$.


    The solid lines in the figure represent the generative model $$p_{\theta}(z)p_{\theta}(x\vert z)$$. The dotted line represents the variational approximation $$q_{\phi}(z\vert x)$$ to the intractable posterior $$p_{\theta}(z\vert x)$$.

2. __Problem scenario__

    This is where things get tricky, so let me summarize first. The authors propose an algorithm that works efficiently even when the marginal or posterior probabilities are too complicated to calculate directly. It allows efficient online updates, which is particularly useful for large datasets. It learns latent representations to mimic the process that generated the data and enables posterior inference for better data representations.

    Let’s take a closer look at the problem the authors set out to solve.

    Following the paper, consider a dataset $$X = \{x^{(i)}\}^{N}_{i=1}$$ of N i.i.d. samples of a continuous or discrete variable x. Suppose a random process involving an unobserved continuous random variable z generated these samples. There are two steps to this process.

    - First, sample $$z^{(i)}$$ from a prior distribution $$p_{\theta^*}(z)$$.

    - Second, sample $$x^{(i)}$$ from a conditional distribution $$p_{\theta^*}(x\vert z)$$. (I’ll skip the remaining assumptions.)

    Much of this process is hidden from us, so we don’t know the true parameters $$\theta^*$$ or the values of the latent variables $$z^{(i)}$$.

    One important point is that the authors avoid the usual simplifying assumptions about marginal or posterior probabilities. They want a general algorithm that works efficiently even in the following cases.

    - **Intractability.** Suppose the marginal likelihood integral $$p_{\theta}(x) = \int p_{\theta}(z)p_{\theta}(x\vert z)\,dz$$ is intractable, so we can’t evaluate or differentiate the marginal likelihood. The true posterior density $$p_{\theta}(z\vert x) = \frac{p_{\theta}(x\vert z)p_{\theta}(z)}{p_{\theta}(x)}$$ is also intractable, so we can’t use the EM algorithm. Even the integrals needed for a reasonable mean-field VB algorithm may be intractable. This can happen with a relatively complex likelihood $$p_{\theta}(x\vert z)$$, for instance a neural network with nonlinear hidden layers.

    - **Large datasets.** When there’s a lot of data, full-batch optimization is expensive. The authors want to update the parameters using small minibatches or even single data points. Sampling-based solutions such as Monte Carlo EM tend to be slow because they typically need a costly sampling loop for each data point.

    In this setting, the paper addresses three related problems and proposes solutions.

    (1) **Efficient approximate maximum likelihood (ML) or maximum a posteriori (MAP) estimation of $$\theta$$.** The parameters themselves may be of interest if we’re analyzing a natural process, for example. They also let us imitate the hidden random process and generate artificial data that resembles the real data.

    (2) **Efficient approximate posterior inference of $$z$$ given an observation $$x$$ and a choice of parameters $$\theta$$.** This is useful for coding and data representation.

    (3) **Efficient approximate marginal inference for $$x$$.** This lets us perform any inference task that needs a prior over x. Common examples in computer vision include denoising, inpainting, and super-resolution.

    To address these problems, the authors introduce a recognition model $$q_{\phi}(z\vert x)$$ that approximates the intractable true posterior $$p_{\theta}(z\vert x)$$. Unlike the approximate posterior in mean-field variational inference, it doesn’t have to factorize, and we don’t calculate $$\phi$$ from closed-form expectations. The authors show how to learn the recognition model parameters $$\phi$$ jointly with the generative model parameters $$\theta$$.

    From a coding theory perspective, the unobserved variable $$z$$ is a latent representation. That’s why the authors call the recognition model $$q_{\phi}(z\vert x)$$ a stochastic encoder. Given a data point $$x$$, it produces a distribution over the possible codes $$z$$ that could have generated $$x$$. Similarly, they call $$p_{\theta}(x\vert z)$$ a stochastic decoder. Given $$z$$, it produces a distribution over the possible values of $$x$$.

3. __Algorithm__

    <img src="/assets/post/aevb_algorithm.png">

    Now let’s go over the AEVB algorithm from the paper. This part is really important because the VAE is an application of this algorithm.

    (1) **Initialize the parameters.** Initialize the generative model parameters $$\theta$$ and the recognition model parameters $$\phi$$.

    (2) **Repeat.** Run the following steps until the parameters converge.

    (3) **Draw a minibatch.** Randomly select $$M$$ data points from the full dataset to form a minibatch $$X^{M}$$.

    (4) **Sample noise.** Draw a random sample $$\epsilon$$ from the noise distribution $$p(\epsilon)$$. We use this noise to sample variables in latent space.

    (5) **Compute gradients.** Calculate the gradients of the minibatch estimate with respect to $$\theta$$ and $$\phi$$. Here $$L^{M}(\theta,\phi;X^{M},\epsilon)$$ is the objective function (variational lower bound) for the minibatch.

    (6) **Update the parameters.** Use the gradients to update $$\theta$$ and $$\phi$$.

    (7) **Check for convergence.** Repeat until the parameters converge. That means the parameters have stopped changing significantly and the objective has reached an optimum or stabilized.

    (8) **Return the results.**

And that’s the algorithm the authors used to build the VAE.

<img src="https://upload.wikimedia.org/wikipedia/commons/thumb/4/4a/VAE_Basic.png/425px-VAE_Basic.png">
_Image from Wikipedia_

In the end, a VAE passes an input X through an encoder to get a latent vector z. It then passes z through a decoder to generate new data as close to the original input X as possible.

So how does a VAE differ from an ordinary autoencoder (AE)?

# AE vs VAE

- **AE.** The focus is on the encoder. We attach a decoder to train the encoder, and the goal is to get a z that lets us reconstruct the input X.

- **VAE.** I think of the emphasis here as being on the decoder. There’s another difference, too. An ordinary AE produces a specific latent code, while a VAE typically represents the latent code with a Gaussian distribution.

So the AE focuses on reconstructing the input, and the VAE emphasizes the decoder so it can generate new data. Wait, then why is it called a VAE and not a VAD? Because even though the two models have different goals, their architectures are similar.

This was a pretty big, difficult topic, and the post turned out to be just as long. See you in the next one!
