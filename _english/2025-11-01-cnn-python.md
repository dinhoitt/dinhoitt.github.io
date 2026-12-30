---
layout: post
lang: en
title: "CNNs with Python"
date:   2025-11-01T20:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "I revisit convolution, pooling and image classification with a CNN assignment from my undergraduate AI course."
categories:
  - Python
  - 딥러닝-기초
translation_key: '2025-11-01'
permalink: /en/posts/cnn-python/
---

Today I’m going to brush up on CNNs in Python. If you’re studying AI, you’re bound to run into them. I’ll use an assignment I did as an undergrad.

This was an assignment for the Applications of Artificial Intelligence course in the Department of Electrical Engineering at Kwangwoon University. If any of my juniors happen to find this post, keep it between us and get to work on that assignment.

# Understanding Convolutional Neural Networks (CNNs)

## 1. The core idea

A convolutional neural network (CNN) is a deep learning model designed primarily for processing images. (These days, CNNs are used in many other domains too.)

Here’s the key idea.

> Extract features while preserving the spatial structure of an image, including how things are positioned relative to one another.

A typical fully connected network flattens the image into one dimension, losing the explicit spatial structure.

A CNN uses filters to extract local features from the image.

---

## 2. Basic CNN architecture

A typical CNN consists of three types of layers.

1. Convolution Layer

2. Pooling Layer

3. Fully Connected Layer

---

## 3. The convolutional layer (the key part!)

### The concept

A small filter moves across the image, performing a calculation at each position.

$$\text{Output} = \text{Input} * \text{Filter}$$

Here, `*` stands for convolution.

---

### The intuition

Each filter detects a particular feature.

Here are a few things it might detect.

- Vertical lines

- Horizontal lines

- Edges

In other words, a CNN learns patterns in images automatically.

---

### Main parameters

- Filter size (e.g., 3×3)

- Stride (how far the filter moves each time)

- Padding (how we handle the borders)

---

## 4. Pooling Layer

### What does pooling do?

- Shrinks the feature maps

- Reduces computation

- Helps prevent overfitting

### Common methods

- Max pooling takes the largest value in each region.

- Average pooling takes the mean.

---

## 5. Fully Connected Layer

In the final stage, we classify the image using the features we’ve extracted.

This part has the same structure as a conventional neural network.

---

## 6. How it all fits together

1. Feed in an image.

2. Extract features through convolution.

3. Use pooling to shrink and summarize the feature maps.

4. Repeat these steps. Deeper layers learn higher-level features.

5. Get the final output from the fully connected layer.

---

## 7. Important properties

### (1) Local Receptive Field

A filter looks at one small region of the image at a time to extract features.

---

### (2) Weight Sharing

We apply the same filter across the entire image.<br>
That cuts down the parameter count considerably.

---

### (3) Translation Invariance

The network can recognize the same features even when an object moves to a different position.

---

## 8. Limitations

- CNNs need a lot of data.

- Computation can get expensive, especially for deep CNNs.

- Designing the architecture can be complicated.

---

## 9. Summary

A CNN is a neural network that uses filters to extract features from images automatically.

---

### Exercise

### Let’s build the following CNN

* Input

  + Input type: torch.Tensor

  + Input shape: (?, 1, 28, 28)

    - Assume a batch of 28×28 grayscale images.

* Layers

  + Layer 1

    - Conv2d >> 32 output channels, kernel size 3, stride 1, padding 1

    - ReLU

    - MaxPool >> Kernel size: 2, Stride: 2

    - Input → output (?, 1, 28, 28) → (?, 32, 14, 14)

  + Layer 2

    - Conv2d >> 64 output channels, kernel size 3, stride 1, padding 1

    - ReLU

    - MaxPool >> Kernel size: 2, Stride: 2

    - Input → output (?, 32, 14, 14) → (?, 64, 7, 7)

  + Layer 3

    - Conv2d >> 128 output channels, kernel size 3, stride 1, padding 1

    - ReLU

    - MaxPool >> Kernel size: 2, Stride: 2, Padding: 1

    - Input → output (?, 64, 7, 7) → (?, 128, 4, 4)

  + Layer 4

    - Linear >> input: 4x4x128 output: 625

    - ReLU

    - Dropout

    - Input → output (4×4×128) → (625)

  + Layer 5

    - Linear >> input: 625 output: 10

    - Softmax (keep in mind that we’re using PyTorch’s cross-entropy loss)


```Python
import torch
import torchvision.datasets as dsets
import torchvision.transforms as transforms
import torch.nn.init

device = 'cuda' if torch.cuda.is_available() else 'cpu'

# for reproducibility
torch.manual_seed(777)
if device == 'cuda':
    torch.cuda.manual_seed_all(777)

class CustomCNN(nn.Module):
    def __init__(self):
        super(CustomCNN, self).__init__()
        # Layer 1: Conv2d -> ReLU -> MaxPool
        # Input (?, 1, 28, 28) -> output (?, 32, 14, 14)
        self.layer1 = nn.Sequential(
            nn.Conv2d(in_channels=1, out_channels=32, kernel_size=3, stride=1, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=2, stride=2)
        )
        # Layer 2: Conv2d -> ReLU -> MaxPool
        # Input (?, 32, 14, 14) -> output (?, 64, 7, 7)
        self.layer2 = nn.Sequential(
            nn.Conv2d(in_channels=32, out_channels=64, kernel_size=3, stride=1, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=2, stride=2)
        )
        # Layer 3: Conv2d -> ReLU -> MaxPool
        # Input (?, 64, 7, 7) -> output (?, 128, 4, 4)
        self.layer3 = nn.Sequential(
            nn.Conv2d(in_channels=64, out_channels=128, kernel_size=3, stride=1, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(kernel_size=2, stride=2, padding=1)
        )
        # Layer 4: Linear -> ReLU -> Dropout
        # Input (4*4*128) -> output (625)
        self.fc1 = nn.Linear(4*4*128, 625)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(p=0.5)
        # Layer 5: Linear -> Output
        # Input (625) -> output (10)
        self.fc2 = nn.Linear(625, 10)  # No explicit Softmax needed with CrossEntropyLoss.

    def forward(self, x):
        # Forward pass through layer 1
        x = self.layer1(x)
        # Forward pass through layer 2
        x = self.layer2(x)
        # Forward pass through layer 3
        x = self.layer3(x)
        # Flatten the output for the fully connected layer
        x = x.view(x.size(0), -1)
        # Forward pass through layer 4
        x = self.fc1(x)
        x = self.relu(x)
        x = self.dropout(x)
        # Forward pass through layer 5
        x = self.fc2(x)
        return x

# Create the model
model = CustomCNN()
print(model)

```
