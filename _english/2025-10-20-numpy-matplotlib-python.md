---
layout: post
lang: en
title: "NumPy and Matplotlib with Python"
date:   2025-10-20T20:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "Two short Python exercises on solving a matrix problem with NumPy and plotting functions in a grid with Matplotlib."
categories:
  - Python
translation_key: '2025-10-20'
permalink: /en/posts/numpy-matplotlib-python/
---

Today I thought I’d revisit the basics of NumPy and Matplotlib in Python. If you’re studying AI, you’re bound to run into both libraries. I’ll work from an assignment I did as an undergrad.

You’ve probably seen these libraries before in the Python code I shared in my [SSIM](/en/posts/ssim-color/) post.

This was an assignment for the Applications of Artificial Intelligence course in the Department of Electrical Engineering at Kwangwoon University. If any of my juniors happen to find this post, keep it between us and get to work on that assignment, haha.

# NumPy

### Exercise

* Solving a matrix equation

  - Solve the following matrix equation using the pseudoinverse.

  - Assume that $$A^{T}A$$ is invertible.

$$Ax=B$$

$$A = \begin{bmatrix}0 & 1 \\ 1 & 1 \\ 2 & 1 \\ 3 & 1 \end{bmatrix} $$

$$B = \begin{bmatrix}-1 \\ 0.2 \\ 0.9 \\ 2.1 \end{bmatrix} $$

```Python
import numpy as np  # This is the usual shorthand.

# Define the matrices
matrixA = np.array([[0,1],[1,1],[2,1],[3,1]])
matrixB = np.array([[-1],[0.2],[0.9],[2.1]])

# Compute (A^T A)^(-1) A^T B
pseudo_inverse_solution = np.dot(np.linalg.inv(np.dot(matrixA.T, matrixA)), np.dot(matrixA.T, matrixB))

print(pseudo_inverse_solution)

```


# Matplotlib

* Draw a 2×2 grid of plots.

  - $$y=x$$

  - $$y=x^2$$

  - $$y=\sin(x)$$

  - $$y=\cos(x)$$

```python
import matplotlib.pyplot as plt

# x range for the graphs
x = np.linspace(-10, 10, 400)

# Create the 2x2 subplot
fig, axs = plt.subplots(2, 2, figsize=(10, 8))

# y = x
axs[0, 0].plot(x, x)
axs[0, 0].set_title('y = x')

# y = x^2
axs[0, 1].plot(x, x**2)
axs[0, 1].set_title('y = x^2')

# y = sin(x)
axs[1, 0].plot(x, np.sin(x))
axs[1, 0].set_title('y = sin(x)')

# y = cos(x)
axs[1, 1].plot(x, np.cos(x))
axs[1, 1].set_title('y = cos(x)')

# Display the plot
plt.tight_layout()
plt.show()


```

The code is pretty simple, so it should be easy to follow.
