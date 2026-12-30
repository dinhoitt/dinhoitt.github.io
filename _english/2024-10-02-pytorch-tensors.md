---
layout: post
lang: en
title: "Tensor Manipulation in PyTorch"
date:   2024-10-02T20:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "A short PyTorch exercise on solving a matrix equation using tensors and the pseudoinverse."
categories:
  - Python
cover:  "/assets/post/transformer.png"
translation_key: '2024-10-02'
permalink: /en/posts/pytorch-tensors/
---

It’s been a while since my last post!! Things have been pretty hectic since classes started 😅

Today I thought I’d share a short bit of Python code that uses PyTorch to solve a simple matrix equation.

This was an assignment for the AI Applications course in the Department of Electrical Engineering at Kwangwoon University. If any of my juniors happen to find this post, let’s keep it between us and get on with the assignment, haha.

## Solving a matrix equation using only PyTorch

  - Solve the following matrix equation using the pseudoinverse.

  - Assume that $$A^{T}A$$ is invertible.

$$Ax=B$$
$$A = \begin{bmatrix}0 & 1 \\ 1 & 1 \\ 2 & 1 \\ 3 & 1 \end{bmatrix} $$
$$B = \begin{bmatrix}-1 \\ 0.2 \\ 0.9 \\ 2.1 \end{bmatrix} $$

```Python
import torch

# Define matrix A and vector B
A = torch.FloatTensor([[0, 1], [1, 1], [2, 1], [3, 1]])
B = torch.FloatTensor([-1, 0.2, 0.9, 2.1]).reshape(-1, 1)

# Calculate the pseudoinverse (A^T A)^{-1} A^T
A_pseudo_inv = torch.inverse(A.T @ A) @ A.T

# Solve for x in Ax = B
x = A_pseudo_inv @ B

print(x)

```

The code is pretty short, so I think it should be easy to follow.
