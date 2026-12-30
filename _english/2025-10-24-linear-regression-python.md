---
layout: post
lang: en
title: "Linear Regression with Python"
date:   2025-10-20T20:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "How does a model learn a straight line? I walk through the loss, gradient descent and a Python implementation of linear regression."
categories:
  - Python
translation_key: '2025-10-24'
permalink: /en/posts/linear-regression-python/
---

Today I’m going to brush up on linear regression in Python. Anyone studying AI is bound to come across it. I’ll use an assignment I did as an undergrad.
You could say this is where studying machine learning really begins!

This was an assignment for the Applications of Artificial Intelligence course in the Department of Electrical Engineering at Kwangwoon University. If any of my juniors happen to find this post, keep it between us and get to work on that assignment.

# A Quick Guide to Linear Regression

Linear regression is one of the most basic models in machine learning.<br>
It models the **linear relationship** between an input variable and an output variable.

---

## 1. The core idea

In linear regression, we look for a straight line of the following form.

$$y = wx + b$$

- $$w$$ is the slope (weight).
- $$b$$ is the intercept (bias).

In other words, **we’re looking for the one straight line that best describes our data**.

---

## 2. Why use it?

Linear regression has two main uses.

- **Predicting a value** for a new input
- Identifying **trends** in the data

### Examples
- Size of a house → house price
- Hours spent studying → exam score

---

## 3. How the model learns (important!)

We train the model to minimize the following quantity.

$$J(w,b) = \frac{1}{n} \sum_{i=1}^{n} (y_i - (wx_i + b))^2$$

We call this the **mean squared error (MSE)**.

### Training in a nutshell

1. Calculate the prediction.

   $$\hat{y} = wx + b$$

2. Find the difference between the actual and predicted values.

   $$y - \hat{y}$$

3. Square the errors and take their mean.

4. Update $$w, b$$ to minimize this value.

---

## 4. Multiple linear regression

When we have several inputs, we can extend the equation like this.

$$y = w_1 x_1 + w_2 x_2 + \cdots + w_n x_n + b$$

Or we can write it in vector form.

$$y = \mathbf{w}^T \mathbf{x} + b$$

---

## 5. An intuitive way to think about it

- We have a set of data points.
- We want to find the **line (or plane)** that best fits them.

👉 In short, “Find the line with the smallest error.”

---

## 6. Limitations

Linear regression is simple, but it has its limits.

- It struggles to represent nonlinear relationships.
- It’s sensitive to outliers.
- It can’t learn complex patterns on its own.

---

## 7. Summary

- Linear regression **describes data with a straight line**.
- Our goal is to **minimize the error (MSE)**.
- It’s simple, but it’s a really important foundational model.

---

### Exercise

* Solving a matrix equation

  - Solve the following matrix equation using linear regression.

    + Find a suitable learning rate and run about 1,000 epochs.

    + Compare your result with the pseudoinverse solution.

  - Hint — Try rewriting the equation in the form y = wx.

    + Watch out! The unknown in Ax = B is x, whereas the unknown in y = wx is w.

    + Look up how to use `nn.Linear()` to remove b from the linear model.

$$Ax=B$$

$$A = \begin{bmatrix}0 & 1 \\ 1 & 1 \\ 2 & 1 \\ 3 & 1 \end{bmatrix} $$

$$B = \begin{bmatrix}-1 \\ 0.2 \\ 0.9 \\ 2.1 \end{bmatrix} $$

```Python
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as func
import torch.optim as opt

# Define matrix A and vector B
A = torch.FloatTensor([[0, 1], [1, 1], [2, 1], [3, 1]])
B = torch.FloatTensor([-1, 0.2, 0.9, 2.1]).reshape(-1, 1)

# Initialize the model (input dimension, output dimension)
model = nn.Linear(2, 1)

# Define the loss function and optimizer
cost = nn.MSELoss()
optimizer = opt.SGD(model.parameters(), lr=0.1)

# Train the model
epochs = 1000
for epoch in range(epochs):
    # Predict
    A_pred = model(A)

    # Calculate the loss
    loss = cost(A_pred, B)

    # Backpropagate and optimize
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

    # Print the loss at regular intervals
    if (epoch+1) % 100 == 0:
        print(f'Epoch [{epoch+1}/{epochs}], Loss: {loss.item():.4f}')

# Print the final weights
with torch.no_grad():
    print(f'Learned weights: {model.weight}')

#Pseudo Inverse

# Define A and B
A_np = np.array([[0, 1], [1, 1], [2, 1], [3, 1]])
B_np = np.array([-1, 0.2, 0.9, 2.1])

# Compute the pseudoinverse solution
w_pseudo_inverse = np.linalg.pinv(A_np).dot(B_np)
print(f'Weights using Pseudo Inverse: {w_pseudo_inverse}')

```
With linear regression, I got `tensor([[ 1.0000, -0.9550]], requires_grad=True)`. The direct calculation gives `[ 1.   -0.95]`. This method comes in handy when it’s hard to find an exact value in a huge dataset, or when we want to estimate a value for an input beyond the data we’ve seen (extrapolation).

Simple, but an important basic concept!
