---
layout: post
lang: en
title: "Introduction to Deep Learning, Part 2"
date:   2025-01-17T14:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "From perceptrons to neural networks, I work through gradients, training and regularization with TensorFlow and PyTorch examples."
categories:
  - 딥러닝-기초
  - 인공지능-분야-공부
cover:  "/assets/post/딥러닝.png"
translation_key: '2025-01-17'
permalink: /en/posts/introduction-to-deep-learning-2/
---

Over summer break, I wrote [Introduction to Deep Learning](/en/posts/introduction-to-deep-learning/) to kick off a series of posts as I studied.
Since then, I’ve kept studying and written absolutely nothing about it... 😅😥 August was hectic, and then the semester started right away, so here we are... I’m definitely finishing this series over winter break. 🤩🤩(☞ﾟヮﾟ)☞(。・∀・)ノ

Let’s pick up where we left off and get started on Part 2!

# Building Neural Networks with Perceptrons

In the last post, I promised we’d look at how neural networks work!! Let’s draw a simplified version of a neuron (perceptron) first.

<div align="center">
	<img src="/assets/post/퍼셉트론2.png" alt="Simplifed Perceptron">
	<p><em>[Figure 1] A simplified perceptron</em></p>
</div>

Even with a diagram this simple, there’s really just one thing to remember. Take the dot product of the inputs and weights, add the bias, and pass the result through a nonlinear activation function!! In the simplified diagram, the output y is just g(z).

What happens if we have two outputs?

<div align="center">
	<img src="/assets/post/퍼셉트론3.png" alt="Multi OutPut Perceptron">
	<p><em>[Figure 2] A perceptron with multiple outputs</em></p>
</div>

Each neuron makes one prediction. The important thing here is that every neuron has its own weights. They work independently for now, but once we add another layer, they can communicate through it. Every input connects to every output, which is why we call these dense layers.

Let’s think about how we’d code this. The math wasn’t too bad, so implementing it should be pretty simple too, right?

```Python
# TensorFlow example
import tensorflow as tf
class MyDenseLayer(tf.keras.layers.Layer):
	def __init__(self, input_dim, output_dim):
		super(MyDenseLayer, self).__init__()

		# Initialize weights and bias
		self.w = self.add_weight([input_dim, output_dim])
		self.b = self.add_weight([1, output_dim])

	# Define the call method to see how information flows through the layer
	def call(self, inputs):
		# Forward propagate the inputs
		z = tf.matmul(inputs, self.w) + self.b

		# Feed through a non-linear activation
		output = tf.math.sigmoid(z)

		return output

# PyTorch example
import torch
import torch.nn as nn
class MyDenseLayer(nn.module):
	def __init__(self, input_dim, output_dim):
		super(MyDenseLayer, self).__init__()

		# Initialize weights and bias
		self.w = nn.Parameter(torch.radn(input_dim, output_dim, requires_grad=True))
		self.b = nn.Parameter(torch.radn(1, output_dim, requires_grad=True))

	# Define the call method to see how information flows through the layer
	def call(self, inputs):
		# Forward propagate the inputs
		z = tf.matmul(inputs, self.w) + self.b

		# Feed through a non-linear activation
		output = tf.math.sigmoid(z)
		return output
```

These days, deep learning libraries and toolkits do most of the heavy lifting for us. One line and we’re done!

```Python
# tensorflow
import tensorflow as tf

layer = tf.keras.layers.Dense(units=2)

# pytorch
import torch
import torch.nn as nn

layer = nn.Linear(in_features=m,out_features=2)
```

Let’s turn up the complexity a little at a time.

Take a look at this network with a single hidden layer.

<div align="center">
	<img src="/assets/post/퍼셉트론4.png" alt="Single Layer Neural Network">
	<p><em>[Figure 3] Single Layer Neural Network</em></p>
</div>

We call the layer in the middle a hidden layer because we don’t observe or supervise it directly. We get to see the inputs and outputs, but what goes on in the middle is hidden.
Compared with the earlier diagram, we now have one function mapping the inputs to the hidden layer and another mapping the hidden layer to the outputs. That gives us two layers of weights, or two weight matrices.

<div align="center">
	<img src="/assets/post/퍼셉트론5.png" alt="Single Layer Neural Network">
	<p><em>[Figure 4] Single Layer Neural Network</em></p>
</div>

Let’s zoom in on one unit in the hidden layer. Take Z2, for example. We calculate its value the same way we’ve been doing all along.
Take the dot product of the weights and inputs, add the bias, and apply a nonlinear activation function. The same goes for Z3 and Z4. The weights change, but the calculation stays the same.

<div align="center">
	<img src="/assets/post/퍼셉트론6.png" alt="Multi OutPut Perceptron">
	<p><em>[Figure 5] Multi OutPut Perceptron</em></p>
</div>

To simplify the diagram, I’ll replace all those lines with a box. It stands for a fully connected layer.
Now that we’ve seen the earlier code, this diagram should be pretty easy to turn into code too.

```Python
# Tensorflow
import tensorflow as tf

model = tf.keras.Sequential([
	tf.keras.layers.Dense(n),
	tf.keras.layers.Dense(2)
])

# Pytorch
from torch import nn

model = nn.Sequential(
	nn.Linear(m,n),
	nn.ReLU(),
	nn.Linear(n,2)
)
```

Now let’s take a look at a deeper network.

<div align="center">
	<img src="/assets/post/dnn.png" alt="Deep Neural Network">
	<p><em>[Figure 6] Deep Neural Network</em></p>
</div>

We can build a progressively more hierarchical model by stacking layers one at a time. The network computes the final output as the inputs travel deeper and deeper through those layers.

It’s the same in code. Just stack the layers in sequence to make the network deeper.

With the basics out of the way, let’s see how we can actually use a neural network.

# Applying Neural Networks

Let’s use a classic example.

### Will I pass this class?

We’ll start with a simple model with two features. Let $$x_{1}$$ be the number of lectures I attended and $$x_{2}$$ the number of hours I spent on the final project.

<div align="center">
	<img src="/assets/post/dnnex1.png" alt="Example Problem: Will I pass this class?">
	<p><em>[Figure 7] Example Problem: Will I pass this class?</em></p>
</div>

Suppose we collected the data above by observing this class over several years. Each point represents a student, and the color tells us whether they passed.

<div align="center">
	<img src="/assets/post/dnnex2.png" alt="Example Problem: Will I pass this class?">
	<p><em>[Figure 8] Example Problem: Will I pass this class?</em></p>
</div>

Let’s say I’m the purple dot at [4, 5] in this feature space. We’ll build a neural network and use the records of all the students who took the course before me to predict my chances of passing.

<div align="center">
	<img src="/assets/post/dnnex3.png" alt="Example Problem: Will I pass this class?">
	<p><em>[Figure 9] Example Problem: Will I pass this class?</em></p>
</div>

We feed our two inputs into a network with a single hidden layer. It gives me a 10% chance of passing. Does that look reasonable given the plot above?? Hardly. I attended four of the five lectures and spent five hours on the project. I’d expect to pass! So why did we get such a ridiculous prediction? We haven’t shown the network any of the data in that plot yet. In other words, it hasn’t been trained. Let’s train it.

<div align="center">
	<img src="/assets/post/dnnex4.png" alt="Quantifying Loss">
	<p><em>[Figure 10] Quantifying Loss</em></p>
</div>

First, we need a way to tell the network when it gets something wrong. That’s what we call loss. We measure the difference between the prediction and the actual value and train the model to reduce it. There are all sorts of loss functions, including L1 and L2 distances and cross-entropy.

<div align="center">
	<img src="/assets/post/dnnex5.png" alt="Binary Cross Entropy Loss">
	<p><em>[Figure 11] Binary Cross Entropy Loss</em></p>
</div>

We train the network on data from many students, reducing the loss as we go. The closer the predictions get to the actual values, the smaller the loss should get and the more accurate the model should become.

One way to give the network feedback is to use softmax with cross-entropy. Softmax turns the outputs into a probability distribution, and cross-entropy tells us how far the predicted distribution is from the target. That gives the network feedback it can use to make better predictions.

<div align="center">
	<img src="/assets/post/dnnex6.png" alt="Mean Squared Error Loss">
	<p><em>[Figure 12] Mean Squared Error Loss</em></p>
</div>

What if we want to predict an arbitrary number instead of a binary outcome? That number could be anywhere from negative to positive infinity. Say I want to predict my grade. The scale doesn’t necessarily have to run from 0 to 1 or even 0 to 100.

We can use a loss called mean squared error (MSE). In this case, we’d calculate the MSE between the predicted grades and the grades students actually received. Squaring the differences before averaging means the sign doesn’t matter. Ultimately, the network learns to predict an output for a given input by minimizing the loss.

# Training Neural Networks

Let’s put the information we get from the loss together with the problem of finding the network weights. What we’re after is a neural network that does well on average across this huge dataset.

$$
W^* = \underset{W}{\arg\min} \frac{1}{n} \sum_{i=1}^n \mathcal{L}(f(x^{(i)}; W), y^{(i)})

W^* = \underset{W}{\arg\min} J(W)
$$

So what are we actually trying to find? The weights of the neural network, that vector W we keep talking about. We can use all our data to find W, and W in turn determines the loss. Remember what loss was? It tells us how far off the network’s predictions are from the actual values.

Keep in mind that this weight vector is just a collection of numbers. Which numbers should we arrive at after looking at all that data? That’s the problem we solve by training the network.

<div align="center">
	<img src="/assets/post/lossopt.png" alt="Loss Optimization">
	<p><em>[Figure 13] Loss Optimization</em></p>
</div>

If our network has just two weights, as in the earlier example, we can draw a landscape like this. Each combination of weights gives us a loss value, which goes on the z-axis. Now we can see what the loss looks like as we vary those two weights.

<div align="center">
	<img src="/assets/post/lossopt2.png" alt="Loss Optimization">
	<p><em>[Figure 14] Loss Optimization</em></p>
</div>

Ultimately, we want the point where the loss is lowest. That’s the optimum. Start anywhere on the graph and calculate the gradient, or slope, $$\frac{\partial J(W)}{\partial W}$$ at that point.
We’re getting a very local estimate of which way the surface slopes. If we keep working out which way is uphill and which way is downhill, then follow the landscape downhill, we should be able to find a local minimum.

<div align="center">
	<img src="/assets/post/lossopt3.png" alt="Loss Optimization">
	<p><em>[Figure 15] Loss Optimization</em></p>
</div>

<div align="center">
	<img src="/assets/post/lossopt4.png" alt="Loss Optimization">
	<p><em>[Figure 16] Gradient Descent</em></p>
</div>

Did you catch the word “local” up there? The minimum we find might not be the global minimum of the entire loss landscape. This algorithm is called gradient descent.
Following the steps we just discussed makes it fairly straightforward to reach a local minimum. Here’s a quick recap.

---

### **Gradient Descent Algorithm**

1. **Initialize weights randomly**

   Initialize the weights by sampling at random.

   $$W \sim \mathcal{N}(0, \sigma^2)$$

2. **Loop until convergence**

   Repeat the following steps until the algorithm converges.

3. **Compute gradient**

   Compute the gradient of the loss function $$J(W)$$ with respect to the weights $$W$$.

   $$\frac{\partial J(W)}{\partial W}$$

4. **Update weights**

   Update the weights using the learning rate $$\eta$$.

   $$W \leftarrow W - \eta \frac{\partial J(W)}{\partial W}$$

5. **Return weights**

   Return the optimized weights $$W$$.

---

Here’s what that looks like in code.
The MIT 6.S191 material only shows TensorFlow,
so I’ll also show you how to implement it using NumPy alone and then with PyTorch.

```Python
### Using NumPy
import numpy as np

# Loss function (example)
def loss_function(W):
    return np.sum(W ** 2)

# Gradient of the loss function
def gradient(W):
    return 2 * W

# Gradient Descent Implementation
def gradient_descent(initial_weights, learning_rate, iterations):
    W = initial_weights
    for _ in range(iterations):
        grad = gradient(W)
        W = W - learning_rate * grad
    return W

### Using PyTorch
import torch

# Initialize weights as a trainable tensor
weights = torch.randn(1, requires_grad=True)

# Learning rate
lr = 0.01

# Loop for Gradient Descent
while True:  # loop forever
    # Compute the loss
    loss = compute_loss(weights)  # Replace with your loss computation function

    # Compute gradients
    loss.backward()  # This computes dloss/dweights

    # Update weights
    with torch.no_grad():  # Disable gradient tracking for weight update
        weights -= lr * weights.grad

    # Clear gradients for the next iteration
    weights.grad.zero_()

### Using TensorFlow
import tensorflow as tf

wights = tf.Variable([tf.random.normal()])

while True:
	with tf.GradientTape() as g:
		loss = compute_loss(weights)
		gradient = g.gradient(loss, weights)

	weights = wights - lr * gradient
```

The key here is the gradient.
It tells us which way is uphill
and what the landscape looks like locally, i.e., how the loss changes as a function of all the weights.
How on earth do we calculate it, though? That process is called backpropagation.
Let’s go through it together.

<div align="center">
	<img src="/assets/post/backpro.png" alt="Computing Gradient: Backpropagation">
	<p><em>[Figure 17] Computing Gradient: Backpropagation</em></p>
</div>

Let’s start with the simplest network. What would the gradient of the loss with respect to W2 look like here?
A tiny change to W2 can have a big effect on the loss. Nudge W2 one way or the other and the loss will go up or down.

Let’s differentiate. We’ll apply the chain rule backward, starting from the loss and working our way to the output. Here’s what we get.

$$\frac{\partial J(W)}{\partial w_2} = \frac{\partial J(W)}{\partial \hat{y}} \cdot \frac{\partial \hat{y}}{\partial w_2}$$

Applying the chain rule again to calculate the gradient with respect to W1 gives us this expression.

$$\frac{\partial J(W)}{\partial w_1} = \frac{\partial J(W)}{\partial \hat{y}} \cdot \frac{\partial \hat{y}}{\partial z_1} \cdot \frac{\partial z_1}{\partial w_1}$$

We follow the chain rule backward until we reach the weight we’re interested in
and keep repeating the process.
Ultimately, we work our way from the output back to the input, calculating the values we need along the way.

Even with a huge number of layers and neurons, we can work out how much a small change to each weight would affect the loss.
Those calculations tell us how to adjust all the weights in the network to bring the loss down.

# Neural Networks in Practice: Optimization

The equations above are really just the chain rule. Libraries like TensorFlow and PyTorch make this incredibly easy to use.
You don’t need to implement it yourself, but it’s important enough that I think it’s worth working through at least once.

<div align="center">
	<img src="/assets/post/landscape.png" alt="Training Neural Networks is Difficult">
	<p><em>[Figure 17] Training Neural Networks is Difficult</em></p>
</div>

Optimizing a real neural network is much harder and takes a lot more computation than our example suggests. You may have seen this famous figure before.
It’s an attempt to visualize the loss landscape of a very deep network.
A real network can have millions or even billions of dimensions, a long way from our two-dimensional example.
So how do we even get a map like this?? The paper that published this figure came up with a clever way to do it.
The result looks pretty chaotic. The big takeaway here is that __if we start in the wrong place, we might never reach the global optimum.__
That’s why initialization matters so much.

Since we want the global minimum and could get stuck at a local one, we should design our network to have a loss landscape that’s easy to optimize.
The landscape in the picture looks pretty rough. We’d like a smoother one. What can we do?

$$W \leftarrow W - \eta \frac{\partial J(W)}{\partial W}$$

There’s one parameter in the equation we saw earlier that we haven’t talked about yet. It’s $$\eta$$.
We call it the learning rate. How should we set it?

<div align="center">
	<img src="/assets/post/landscape2.png" alt="Setting the Learning Rate">
	<p><em>[Figure 18] Setting the Learning Rate</em></p>
</div>

<div align="center">
	<img src="/assets/post/landscape3.png" alt="Setting the Learning Rate">
	<p><em>[Figure 19] Setting the Learning Rate</em></p>
</div>

As the figures show, if the learning rate is too high, the loss can diverge.
If it’s too low, we can get stuck at a local minimum before reaching the global one.
So what should we set it to? Let’s think through a few ideas.

The first idea is simple. Try a bunch of learning rates and see which one works well.
People actually do this a lot. 😎

Is there a smarter way? As it turns out, there are plenty of approaches to setting the learning rate.
There are also plenty of gradient descent algorithms, including SGD and Adam. It’s worth thinking carefully about which optimizer to use
and testing how different methods affect training.

For more detail, check out [Optimizing Gradient Descent](http://ruder.io/optimizing-gradient-descent/).

# Neural Networks in Practice: Mini-batches

The gradient descent we’ve been talking about is computationally expensive
because it involves summing over every single point in the dataset.
(Remember how we defined the loss? It’s an average over all the data points, so we have to add up all their gradients too.)

In practice, this can be completely infeasible. The datasets and models get so big that calculating a full gradient at every epoch becomes impractical.

Let’s introduce a different algorithm called stochastic gradient descent (SGD).
We pick a single training example and calculate its gradient in place of the gradient over the entire dataset.

---

### **Algorithm Steps**

1. **Initialize weights randomly**

   Initialize the weights by sampling at random.

   $$W \sim \mathcal{N}(0, \sigma^2)$$

2. **Loop until convergence**

   Repeat the following steps until convergence.

3. **Pick single data point**

   Pick a single data point $$i$$ from the dataset.

4. **Compute gradient**

   Compute the gradient of the loss for the selected point $$i$$.

   $$\frac{\partial J_i(W)}{\partial W}$$

5. **Update weights**

   Update the weights using the learning rate $$\eta$$.

   $$W \leftarrow W - \eta \frac{\partial J(W)}{\partial W}$$

6. **Return weights**

   Return the optimized weights $$W$$.

---

This makes the gradient much easier to compute, but the downside is instability.
An estimate based on a single example is very noisy. So where’s the middle ground? __Use a batch of examples somewhere between one point and the entire dataset. We call that a mini-batch.__

A common approach is to approximate the gradient by averaging the gradients of 32 samples. It’s still a little noisy, but it usually works pretty well in practice.
It’s much simpler, and since the batches are usually fairly small, it’s faster per update than full-batch gradient descent.

How quickly we get to a solution depends on both the speed of the computation and the accuracy of the gradient.
That’s why mini-batches can get us there more quickly and accurately than single-example SGD.

Another advantage is that we can parallelize the computation. Different parts of a GPU can work on different data points.
That’s a great way to take advantage of the GPU’s architecture and hardware.

# Neural Networks in Practice: Overfitting

Now let’s talk about another problem we run into when training neural networks, __overfitting__.

<div align="center">
	<img src="/assets/post/overfitting.png" alt="The Problem of Overfitting">
	<p><em>[Figure 20] The Problem of Overfitting</em></p>
</div>

Overfitting happens when a neural network learns the training dataset so closely that it can’t generalize well. Huge datasets tend to contain plenty of meaningless variation, like noise. If the model learns even the noise, as in the figure, it won’t generalize.

The opposite problem is underfitting, where the model hasn’t learned enough. Giving it more time to train often helps.

So how can we prevent overfitting??

## Dropout

There are tons of ways to prevent overfitting. The first one that comes to mind is dropout.

<div align="center">
	<img src="/assets/post/dropout1.png" alt="Dropout">
	<p><em>[Figure 21] Dropout</em></p>
</div>

<div align="center">
	<img src="/assets/post/dropout2.png" alt="Dropout">
	<p><em>[Figure 22] Dropout</em></p>
</div>

When training a network like the one in Figure 21, we randomly set some neurons’ activations to zero, giving us something like Figure 22. A common dropout probability is 50%. We keep randomly choosing which units to drop as we train, and we turn dropout off at inference time. The libraries make this really easy to implement.

```Python
# Tensorflow
tf.keras.layers.Dropout(p=0.5)

#Pytorch
torch.nn.Dropout(p=0.5)
```

## Early Stopping

<div align="center">
	<img src="/assets/post/earlystop.png" alt="Early Stopping">
	<p><em>[Figure 23] Early Stopping</em></p>
</div>

The second method is early stopping. We usually hold back some of the data when training a network. You can choose the proportions yourself, but a common split is 60% for training, 20% for validation, and 20% for testing.

The training set is exactly what it sounds like. We use it to train the network directly. The longer we train, the lower the training loss tends to get, but we risk overfitting. That’s where the validation set comes in.

We don’t use the validation set to update the weights. We calculate the loss on it and watch the trend. As the figure shows, at first the training and validation losses both decrease. Then the validation loss starts to rise. That’s a sign that the model is overfitting and losing its ability to generalize, so we stop training.

-----------

That’s it for the very basics of deep learning, with a focus on neural networks. In the next post in this series, I’ll go over a few of the best-known neural network models 😊
