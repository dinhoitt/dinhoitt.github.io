---
layout: post
lang: en
title: "An Introduction to Deep Learning"
date:   2024-07-31T14:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "Why do we need deep learning? I revisit perceptrons, activation functions and the ideas behind neural networks."
categories:
  - 딥러닝-기초
  - 인공지능-분야-공부
cover:  "/assets/post/딥러닝.png"
translation_key: '2024-07-31'
permalink: /en/posts/introduction-to-deep-learning/
---

Hi everyone!! I thought I’d start a series on deep learning today 😏😏 I’m writing these posts based on the [MIT 6.S191](http://introtodeeplearning.com/) lectures. Unless otherwise credited, the images come from the course materials. So what exactly is deep learning?? Let’s start with an introduction!!

# What is Deep Learning?

<img src="/assets/post/딥러닝.png">

1. __Artificial intelligence__

    When I first started studying AI, the thing that confused me most was the difference between artificial intelligence, machine learning, and deep learning. (Honestly, I still get confused...) Well, today we’re going to sort it out once and for all.

    First, what’s intelligence? One way to define it is the ability to process information. In the broadest sense, artificial intelligence encompasses technologies that let a computer do things humans do. Take that definition to the extreme and even a calculator is AI!! It processes numerical information and imitates the way we do calculations!!

    So what’s machine learning?? How’s it different from AI??

2. __Machine learning__

    As the diagram above shows, machine learning is a subset of AI. So does a calculator use machine learning?? Pretty obvious that it doesn’t, right? The key to machine learning is right there in the name. Learning!

    Machine learning is the ability to learn without being explicitly programmed for every case. Put another way, it’s the science of teaching computers how to process information and make decisions based on data. We don’t usually teach a calculator to learn formulas from examples, do we?? That’s why a calculator doesn’t qualify as machine learning.

    Then what on earth is deep learning??

3. __Deep learning__

    The single most important concept in deep learning is the neural network. Deep learning uses neural networks to extract patterns from data and learn from them. You can think of it as using a neural network to process raw data, feeding it a large dataset so it can make better decisions in the future.

    Let’s compare traditional machine learning and deep learning with an example. Say we have an AI program that tells cats and dogs apart. In a traditional machine learning approach, a human might identify features that distinguish cats from dogs and tell the computer what to look for. With deep learning, we can prepare a large dataset and let the neural network extract and learn those features itself. We can move away from designing all the features and rules by hand. Starting to get a feel for the difference??

An awful lot of AI these days uses deep learning. Let’s talk about why.

# Why Deep Learning?

As I mentioned above, traditional machine learning can involve quite a bit of human intervention. Hand-engineering features takes time, the features can be fragile, and the process doesn’t scale well. What if we could learn the underlying features directly from the data? Deep learning grew out of the effort to address those limitations.

# Why Now?

The ideas behind deep learning have actually been around for a long time. Stochastic gradient descent, one of the basic algorithms, dates back to 1952, and the perceptron with learnable weights was introduced in 1958. If people have been working on this for so long, why is AI taking off now? There are three main reasons.

1. __Big Data__

    ![Big data](https://media.licdn.com/dms/image/D4D12AQFNUAdgaoK2zQ/article-cover_image-shrink_600_2000/0/1692816749106?e=2147483647&v=beta&t=iVpvOcBQmvYllV--CopadMhBsmyGEC85qb5jMtNFaxE)
    <figcaption>Image from <a href="https://www.linkedin.com/pulse/title-demystifying-big-data-unveiling-power-analytics-shruti-kashyap-">Shruti Kashyap on LinkedIn</a></figcaption>

    First, we have a lot more data. Getting hold of enough data is a big part of AI today. We have a wider variety of datasets, and collecting and storing data has gotten easier. That’s helped AI take off.

2. __Hardware__

    ![NVIDIA H100](https://www.nvidia.com/content/dam/en-zz/Solutions/gtcs22/data-center/h100/h100-og.jpg)
    <figcaption>Image from <a href="https://www.nvidia.com/ko-kr/data-center/h100/">NVIDIA</a></figcaption>

    The second reason is advances in hardware, especially GPUs. Even if you collect a massive dataset, the amount of computation it takes to process all of it is hard to imagine. That’s where GPUs come in. They can perform calculations in parallel, so they can get through huge datasets quickly. (And that’s why NVIDIA’s stock has gone up so much.)

3. __Software__

    Finally, software has come a long way. New models keep coming out as the technology improves, and libraries like TensorFlow and PyTorch have made it much less of a chore to code an AI model.

Those three developments coming together help explain the recent boom in AI.

Now that we’ve covered AI, machine learning, and deep learning, let’s dive into __neural networks__!!

# Perceptron

First up is the perceptron, one of the basic building blocks of deep learning. Think of it as a simple artificial neuron. As you study deep learning, you’ll probably see “neuron” more often than “perceptron.” For our purposes here you can think of them the same way. (I’ll call it a neuron from here on.)

A neural network consists of many neurons. Let’s follow what happens as information moves forward through one.

<img src="/assets/post/퍼셉트론1.png">

A neuron can take in several pieces of information. In the figure, they’re $$x_{1},x_{2},\ldots,x_{m}$$. That’s our set of inputs.

Each input gets multiplied by its own weight, element by element. Think of each input as having a weight assigned to it. The weights in the figure are labeled $$w_{0},W_{1},\ldots,W_{m}$$.

Once we’ve multiplied each input by its weight, we add up the results. We pass that single number through a nonlinear activation function. Let’s call the output y.

There’s one thing I haven’t mentioned yet. See the 1 in the diagram? That’s where the bias comes in. A bias lets the neuron shift the activation function horizontally along the x-axis.

Everything I’ve just described fits into one equation. We can rewrite it using linear algebra.

$$\widehat{y} = g(w_{0} + X^{T}W)$$

where:
$$
\mathbf{X} = \begin{bmatrix}
x_1 \\
\vdots \\
x_m
\end{bmatrix}
\quad \text{and} \quad
\mathbf{W} = \begin{bmatrix}
W_1 \\
\vdots \\
W_m
\end{bmatrix}
$$

X is the vector of inputs, and W is the vector of weights. A dot product multiplies the corresponding elements and adds up the products, so we can express the weighted sum of the inputs as the dot product of X and W. Then we add the bias term. Apply the nonlinear activation function g and we have our output y. Just a little basic linear algebra. Pretty manageable, right?

Now let’s take a closer look at what that activation function actually does.

# Activation Functions

<img src="/assets/post/활성화 함수.png">

I’ve been calling the activation function nonlinear all this time. The diagram shows a few examples. One of the best-known activation functions is the sigmoid. It takes any real number on the x-axis and squashes it into a value between 0 and 1 on the y-axis. That’s why it’s often used to turn an answer into a probability or represent a probability distribution. You’ll see it a lot when training neurons to learn probabilities.

There are all kinds of other nonlinear activation functions, too. The figure shows some common examples, and TensorFlow makes it easy to use them.

On the far right is one of the most popular activation functions, the rectified linear unit (ReLU). It’s linear on either side of x = 0, with a kink at 0. The great thing about ReLU is how easy it is to compute. It’s just two linear pieces put together, and that gives us the nonlinearity we need.

But why do we need nonlinearity?? Simple. To handle nonlinear data. __The purpose of an activation function is to introduce nonlinearity into the network.__ That lets a neural network work with nonlinear relationships in the data.

<img src="/assets/post/활성화 함수2.png">

Take the figure above. Suppose we want a neural network that can tell the green dots from the red ones. You could spend your whole life trying, and you’d never separate those dots perfectly with a linear function.

<img src="/assets/post/활성화 함수3.png">

If we stick to linear functions, the picture on the left is the best we can do, no matter how big our network gets. Add nonlinear functions and even a small network becomes more expressive. It can pick up more of the complexity in the data, as in the picture on the right. That makes neural networks much more powerful. Let’s work through an example.

# Example

<img src="/assets/post/활성화 함수4.png">

Suppose we have a trained neural network. By “trained,” I mean we know what the weights are. We’re given both the inputs and the weights. Here the bias is 1, the weight vector W is (3, −2), and the two inputs are $$x_{1}, x_{2}$$. How do we get the output?? I’ve said it about a hundred times already, right?? __Take the dot product of the inputs and weights, add the bias, and apply the nonlinear activation function.__ If that one bold sentence is all you take away from today’s post, I’d call it a 90% success.

Once we’ve done that, the neuron outputs a single number. What’s inside the nonlinear function? As you can see in the equation below (the one from earlier), it’s simply a weighted combination of the inputs plus the bias. That gives us one number.

$$
\hat{y} = g \left( w_0 + \mathbf{X}^T \mathbf{W} \right) \\
        = g \left( 1 + \begin{bmatrix} x_1 \\ x_2 \end{bmatrix}^T \begin{bmatrix} 3 \\ -2 \end{bmatrix} \right) \\
\hat{y} = g \left( 1 + 3x_1 - 2x_2 \right)
$$

But if we consider all the possible inputs the model could see, those two weights give us a straight decision boundary in two dimensions. We can plot it like this. You can see exactly how the neuron separates points in the plane with axes x1 and x2. Give the neuron a new data point and the answer depends on which side of the line it lands on.

<img src="/assets/post/퍼셉트론예시1.png">

Suppose we use the sigmoid activation function. Its output lies between 0 and 1, and we can use 0.5 as the threshold to separate everything below 0.5 from everything above it. That divides our points into two groups according to which side of the line x falls on. In this case we can actually visualize the space. We call it the neural network’s feature space.

The neuron we just looked at was very simple. The networks we’ll actually be working with can have millions or even billions of parameters. Visualizing the feature space the way we just did is next to impossible at that scale. Still, I hope this gives you a feel for what a neuron, or perceptron, does.

Next time we’ll build a neural network and see how all these pieces work together.
