---
layout: post
lang: en
title: "Paper Review — Flow Matching for Generative Modeling"
date:   2025-03-26T13:22:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "I follow Yaron Lipman’s lecture on flow matching, working through probability paths, vector fields and conditional flow matching."
categories:
  - 인공지능-분야-공부
  - 논문-리뷰
cover:  "/assets/post/flowmathcing1.png"
translation_key: '2025-03-26'
permalink: /en/posts/flow-matching-for-generative-modeling/
---

Today I’m going to talk about flow matching. I’d never really hit a wall reading papers about individual models, but the first time I read this one, I hit it hard. 😥 Lately I keep realizing just how important the math is... Still, I’ll do my best to walk you through it!!

This post covers “Flow Matching for Generative Modeling” (Yaron Lipman et al., 2022). There’s a YouTube lecture where one of the authors explains the paper himself, and I’m approaching today’s post pretty much as if I were writing down what he says. You can get the slides I use here as a PDF from the [original video](https://www.youtube.com/watch?v=5ZSwYogAxYg). The lecture is about an hour long, so there’s quite a bit to cover.

<div align="center">
	<img src="/assets/post/Lecture 03 - Yaron Lipman (1)-2-1.png" alt="How generative models, flows, flow matching and diffusion fit together">
</div>

If you had to sum up the entire talk in one slide, this would be it. Lipman works his way down the hierarchy of topics from top to bottom.

Within **generative models**, we have a subclass called **flows**, or **continuous normalizing flows**. Within that we have **flow matching**, and diffusion models fit into flow matching as a special case. There’s a trade-off between **scalability** and **generality** in generative modeling. Lipman’s argument is that flow matching strikes a good balance between the two and gives us room to combine new design choices and ideas to build new applications.

<div align="center">
	<img src="/assets/post/Lecture 03 - Yaron Lipman (1)-3-1.png" alt="Mapping the source distribution to the data distribution">
</div>

Let’s start with generative models and work our way down.

In generative modeling, we start with some **source distribution $$P$$**. (We usually assume a standard Gaussian, but it could be any distribution.) Our goal is to find a map that takes this distribution to an unknown distribution $$Q$$, the much more complicated **data distribution**.

In probabilistic terms, we’d like to draw a sample $$x_0$$ from the source distribution and pass it through a **map $$\Psi$$ (psi)** to get a sample from the unknown data distribution. Our job is to find a map $$\Psi$$ that does this.

That may be the main goal of a generative model, but there’s another interesting side to it. Along with generating samples, we might want to quantify how likely a given sample is. That’s fallen a little out of fashion in recent years, but it’s still an important application.

<div align="center">
	<img src="/assets/post/Lecture 03 - Yaron Lipman (1)-4-1.png" alt="Samples from the unknown data distribution">
</div>

The big question is how to do this in practice with large, high-dimensional datasets. We don’t have direct access to the data distribution or its probabilities. All we have are training samples drawn from that unknown distribution, shown here as red dots. Those red dots are our **training set**.

<div align="center">
	<img src="/assets/post/Lecture 03 - Yaron Lipman (1)-5-1.png" alt="A two-dimensional velocity field">
</div>

Now let’s move on to a popular family of generative models called **flows**. Flows use a **velocity field $$v$$** to represent the generative map $$\Psi$$. The field on the left takes a time and a position as input and returns the velocity vector at that point. Here we’re looking at a 2D example.

<div align="center">
	<img src="/assets/post/Lecture 03 - Yaron Lipman (1)-6-1.png" alt="Integrating a velocity field to obtain a flow">
</div>


Integrating the velocity field defines our generative model, the transformation $$\Psi$$. Start with a sample $$x_0$$ and follow the velocity field until time 1. Mathematically, we describe this with an **ordinary differential equation (ODE)**. It says the velocity of the trajectory equals the value of the velocity field at the current position. Integrating it gives us a deformation of space called a diffeomorphism. (The original video makes this a little more intuitive.)

We’ll use the shorthand $$x_t$$ for the result of starting at $$x_0$$ and integrating up to time $$t$$. This gives us a family of deformations indexed by $$t$$. The deformation at $$t=1$$ is the generative model we’re after.

<div align="center">
	<img src="/assets/post/Lecture 03 - Yaron Lipman (1)-7-1.png" alt="How the probability density evolves under a flow">
</div>


Coupled to this generative model (the map $$\Psi$$) is a probability distribution that evolves over time. Let’s go back to the probabilistic view. Draw a random variable $$x_0$$ from $$P$$ (noise) and push it forward to time $$t$$ using the velocity field, or flow. We now have a random variable $$x_t$$ whose distribution we’ll write as $$p_t$$. The figure above shows how the density evolves over time. I recommend watching the original video alongside this part.

To understand the relationship between velocity and probability, we use a fundamental equation of generative flows, the **continuity equation**. It’s a partial differential equation (PDE) with spatial derivatives. Essentially, it tells us how probability density changes at a fixed point. Pick a point in space and hold it fixed. The rate of change of the density there is the negative divergence of the probability current (density $$\times$$ velocity). In other words, measuring the flux of probability into and out of that point tells us how the density changes there. This basic equation motivates many flow algorithms, including the flow matching approach we’re about to see.

<div align="center">
	<img src="/assets/post/Lecture 03 - Yaron Lipman (1)-8-1.png" alt="Choosing a training objective for generative flows">
</div>

So we have a representation for our generative model, the velocity field. To train it, we still need a loss function that’s differentiable and tractable.

<div align="center">
	<img src="/assets/post/Lecture 03 - Yaron Lipman (1)-9-1.png" alt="Training flows by maximizing likelihood">
</div>

The first differentiable, tractable solution was to use a standard divergence to compare the density generated by the flow with the empirical distribution given by our training set. That’s the approach taken in the Neural ODE work by Chen et al. The idea is to minimize the KL divergence between $$Q$$ and the density generated by the flow, which we’ll call $$P_1$$ here. In effect, this is equivalent to maximizing the likelihood of the samples.

<div align="center">
	<img src="/assets/post/Lecture 03 - Yaron Lipman (1)-10-1.png" alt="Computing log-likelihood along ODE trajectories">
</div>

The first tricky question is how to get gradients of the log probability of a given sample from a velocity field $$V$$. We need to take a sample and compute its probability. The authors (the Neural ODE authors, not the speaker here) proposed using the continuity equation. It’s a PDE, but if we solve it along characteristics, we get an ODE along a particular path defined by $$V_t$$. We can write an ODE for how the log probability changes along that path. I won’t go too deep into this since it’s off the main topic of the paper. The important point is that to estimate the probability at a training sample when training a Neural ODE, we have to solve an ODE during the training iteration. That means running a simulation or using an ODE solver and backpropagating through the process. On top of that, we have to calculate the divergence of a high-dimensional vector field. Running these simulations during training turned out to be a major obstacle to scaling this approach up to large datasets and models.

<div align="center">
	<img src="/assets/post/Lecture 03 - Yaron Lipman (1)-11-1.png" alt="Connecting source and target distributions with a probability path">
</div>

With **flow matching**, we go back to the continuity equation and ask what kind of loss would let us train flows at a larger scale. We’ll still train a flow, but with a different loss. The diagram illustrates the idea. Imagine that this blob represents the space of all probability measures. In particular, it contains our source distribution (noise) and our target distribution. We’d like to connect those two points with a path of probability distributions. The continuity equation tells us that given a time-dependent vector field (a velocity field) and a starting distribution, that curve is uniquely determined. Once we set the velocity and start at $$P_0 = P$$, the continuity equation determines the entire path, including the final distribution $$P_1$$.


**That gives us an idea. Probabilities under $$P_1$$ are hard to compute during training. What if we compared velocities directly, since that’s how continuous normalizing flows represent the model in the first place?** That’s the key idea behind flow matching. Lipman will break down what we need to make this work, but the whole idea really comes down to comparing velocities in place of probabilities.

<div align="center">
	<img src="/assets/post/Lecture 03 - Yaron Lipman (1)-12-1.png" alt="Supervising a velocity field with a flow matching loss">
</div>

To pull this off, we have to add a little supervision. There’s no free lunch, after all. Specifically, we need a probability path coupled with a velocity field so that together they satisfy the continuity equation. Once we have those, all we have to do is regress the vector field. We have a trainable neural network with parameters, which we’ll call $$v_t$$. We want to minimize the difference between its predictions and the supervising velocity field along the probability path we care about.

In a sense, we could think of this as a new kind of divergence between probability measures $$p_1$$ and $$q$$, or between paths. Recent work in this area actually shows that it can bound more familiar divergences and distances, like the Wasserstein distance $$W_2$$ between measures. It’s still unclear whether we can start using this loss right away, though. We have to construct $$p_t$$ and $$u_t$$ and make the loss tractable. Two pieces are still missing before we have a simple algorithm anyone can run. We need to set up the supervision signal $$p_t$$ and come up with a tractable loss whose gradients we can estimate without bias during training. That’s what Lipman tackles next.

<div align="center">
	<img src="/assets/post/Lecture 03 - Yaron Lipman (1)-13-1.png" alt="Building a marginal path from conditional probability paths">
</div>

First, and most importantly, we have to create supervision for flow matching. We need a probability path that starts at the source noise and ends at the data, together with a velocity field that makes that happen. Here’s a 2D example. We’ll use a construction that’s pretty popular in the literature, marginalization. Essentially, we integrate over the training distribution $$q$$ (a sum of delta functions for discrete training data is fine). For each data point $$x_1$$, we define a conditional probability path $$p_t(x\mid x_1)$$. These conditional paths work a bit like kernels. They’re the degrees of freedom we can use to make sure $$p_t$$ satisfies the boundary conditions.

<div align="center">
	<img src="/assets/post/Lecture 03 - Yaron Lipman (1)-14-1.png" alt="Boundary conditions at time zero and time one">
</div>

Let’s look at a conditional probability path and ask what conditions on it would be sufficient for the marginal path above to satisfy the boundary conditions. Once we frame it that way, the answer is pretty simple. There’s a little animation of this in the original video at around 14:30. At time 0, we want to do nothing. We just start with our source distribution, the noise distribution. If we plug time 0 into this integral, the term independent of $$x_1$$ comes out of the integral, and $$q$$ integrates to 1. That gives us back $$p$$. To reach $$q$$ at time 1, we just concentrate all the probability mass at $$x_1$$. Mathematically, we get a delta function that places all the mass at $$x_1$$ at time 1. Plug that into the equation and we recover $$q$$ at time 1.

<div align="center">
	<img src="/assets/post/Lecture 03 - Yaron Lipman (1)-16-1.png" alt="A conditional velocity field pointing toward a data point">
</div>

That’s all we need to do. Start at the source distribution and make sure all the mass ends up at $$x_1$$ at time 1. How? It’s actually pretty straightforward. As we’ll see in a moment, the visual idea is to have the velocity at every point face toward $$x_1$$. Integrate that and we’ll get to $$x_1$$. The only question is how fast we move and how long it takes. We just need to scale the lengths of the arrows so that wherever we start in space, we reach $$x_1$$ at time 1.

Before we get to the actual equations, there’s something almost magical that happens once we have this vector field. We can use this simple field to describe the complicated field coupled to the original probability path. We do that through the marginalization shown here. There’s a term that looks a bit like Bayes’ rule, but the point is that combining the conditional paths and fields using this equation gives us the velocity field that generates the original probability path. So when we’re building supervision, all we really have to worry about is how to push all the probability mass to a single point at time 1. Solve that problem and we’ve basically got supervision for the entire process.

How do we actually do it? Introduce a simple flow conditioned on $$x_1$$. At time 0, the flow should be the identity. At time 1, it should map every point to $$x_1$$. One simple approach is a linear combination with two coefficients that depend only on time. As the little graphs above show, $$\sigma_t$$ (sigma t) goes from 1 at time 0 to 0 at time 1, while $$\alpha_t$$ (alpha t) starts at 0 and ends at 1. Check the formula and you’ll see that at time 0 it’s the identity as a function of $$x_0$$. At time 1 it maps every point $$x_0$$ in space to $$x_1$$, so both conditions hold. In terms of densities, if $$x_0$$ follows $$P$$, the distribution of $$x_t$$ is a copy of $$P$$ scaled by $$\sigma_t$$ and shifted by $$\alpha_t x_1$$. As $$\sigma_t$$ goes to zero, we concentrate all the mass around $$\alpha_t x_1$$. It’s a very simple coupling. Those two functions $$\alpha_t$$ and $$\sigma_t$$ are also connected to diffusion, as we’ll see in a few slides.

So far, we’ve formulated a family of probability paths that take us from $$P$$ to $$Q$$, along with their coupled velocity fields.

<div align="center">
	<img src="/assets/post/Lecture 03 - Yaron Lipman (1)-17-1.png" alt="From the marginal loss to conditional flow matching">
</div>

Now we’d like to plug $$p$$ and $$u$$ into the loss, but that’s tricky. The marginal field $$u_t$$ requires integrating over all the data, so there’s no easy way to plug it straight in. Here’s where another little bit of magic helps. **For training purposes, the flow matching loss is equivalent to a loss we can compute one training sample at a time.** We can look at the conditional $$u_t$$ and $$p_t$$ in place of the marginal ones and then integrate over the examples. Amazingly, the gradient of this loss matches the gradient of the original loss exactly. So we can easily get an unbiased estimate of the gradient by randomly choosing a time, a training sample, and a point from the conditional probability path.

There’s one more simplification that’ll come in handy later. We can use something called the Law of the Unconscious Statistician, or simply change variables in the expectation integral. To draw from $$p_t$$, we can sample $$x_0$$ and push it through the conditional flow from earlier. This lets us integrate over training examples and source points (noise samples). We substitute $$x_t$$ for the sample $$x$$ drawn from $$p_t$$. By the ODE, $$u_t$$ evaluated at $$x_t$$ is exactly the velocity of the flow.

<div align="center">
	<img src="/assets/post/Lecture 03 - Yaron Lipman (1)-18-1.png" alt="The basic flow matching training algorithm">
</div>

Here’s the simplified version. We’ve arrived at the basic flow matching training algorithm, and this is really all there is to it. At each training iteration, sample a time between 0 and 1, a data point $$x_1$$, and a source point (noise sample) $$x_0$$. Calculate $$x_t$$ using the conditional flow from $$x_0$$ to $$x_1$$, for example with the linear combination above. Then take the gradient of the loss. Essentially, we evaluate our network at $$x_t$$ and try to bring its prediction as close as possible to the velocity at $$x_t$$. That’s the basic algorithm.

Lipman also mentions that several groups discovered flow matching in parallel, starting from different motivations and approaches. He’s put the relevant references in the lower right corner throughout the talk (I’m not sure if I mentioned that earlier).

What’s interesting is that so far we’ve had two kinds of design choices in flow matching. We can choose any source distribution $$p$$ we like. It could be a Gaussian or something else. We can also choose how to flow from noise to data. Remember, all we need to ensure at the end is that all the mass reaches $$x_1$$ at time 1.

Once we’ve trained the model, sampling just means starting with a source sample and numerically solving the ODE up to time 1 using the learned velocity field. You can use whatever numerical solver you like.

<div align="center">
	<img src="/assets/post/Lecture 03 - Yaron Lipman (1)-19-1.png" alt="Comparing flow matching and diffusion training algorithms">
</div>

This is a good point to highlight the connection between flow matching and diffusion. It helps explain in what sense flow matching generalizes diffusion. The basic pseudocode for diffusion is on the right. One important detail is that we’re sticking with the convention that $$x_0$$ is noise and $$x_1$$ is data. If you’re familiar with diffusion models, you’ll know it’s usually the other way around, but I don’t think that matters much here.

<div align="center">
	<img src="/assets/post/Lecture 03 - Yaron Lipman (1)-6-1.png" alt="A flow described by an ordinary differential equation">
</div>

The important point is that in diffusion we have to sample from a distribution conditioned on a training example, and we can’t choose that conditional distribution arbitrarily. It comes from a forward noising process. In continuous time this is typically a stochastic differential equation (SDE) with drift and diffusion terms. We need a closed-form solution for the probability density of the random variables that solve the SDE. The SDE counterpart of the continuity equation is called the Fokker–Planck equation. We still need to be able to write down a closed-form expression for the conditional density at every point. There are several cases with known solutions. Variance exploding and variance preserving are two examples.

These paths come with constraints. One important restriction is that they’re all Gaussian, meaning they’re shifts and rescalings of a Gaussian. The schedules for the parameters that scale the mean and variance also have to come from the diffusion process. For example, in the variance-preserving case we get an exponential function. This illustrates another issue with diffusion models. We can’t get all the way to pure noise, a perfect Gaussian, in finite time. We always have to stop a little short.

The requirement that $$P$$ be Gaussian and the inability to reach pure noise in finite time are two limitations we can avoid. Flow matching tells us that neither is essential to the framework. Once we free ourselves from the forward stochastic process, we can design a process that takes us from the source to the target right from the start and learn it through regression. That’s the difference.

In a way, I’d say flow matching keeps the essence of diffusion and drops the extra constraints we don’t need to generate a flow from the source to the target.

I’ll stop here for today. We’ve covered about 25 minutes of the hour-long video. The rest gets pretty difficult, and there’s a lot of it, so I’m going to leave it out.

To recap, we’ve looked at flow matching and seen how diffusion models fit into it as a special case. We’ve also seen how flow matching can transport any source distribution, including a Gaussian, to a target $$Q$$ and how it lets us work with more general paths.

I think that’s the most important part of the whole story, so I’ll leave it there. Thanks for reading.
