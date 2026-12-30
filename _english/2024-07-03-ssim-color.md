---
layout: post
lang: en
title: "SSIM for Color Images"
date:   2024-07-03T10:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "I use Python to compare two color images with structural similarity and mean squared error, then visualize the differences."
categories:
  - Python
  - 신호-처리-이론
cover:  "/assets/post/ssim.png"
translation_key: '2024-07-03'
permalink: /en/posts/ssim-color/
---

Today let’s talk about the Structural Similarity Index Measure (SSIM). SSIM is a way to predict the perceived quality of digital TV, photos, video, and so on. Since it measures the similarity between two images, people also use it in generative AI to compare an original image with a generated one.

SSIM works out similarity by comparing pixel values in the two images. When I searched for code to calculate SSIM on color images, I couldn’t find any... (Maybe I’m just bad at searching...) There were plenty of examples for grayscale images, so I decided to write my own color version from the theory and equations.

SSIM has three main components.

1. __Luminance__ compares the mean brightness of the two images.

2. __Contrast__ compares their contrast.

3. __Structure__ compares their structure.

Here’s the equation for SSIM.

$$\text{SSIM}(x, y) = \frac{(2\mu_x \mu_y + C_1)(2\sigma_{xy} + C_2)}{(\mu_x^2 + \mu_y^2 + C_1)(\sigma_x^2 + \sigma_y^2 + C_2)}$$

In this equation,
- $$x$$ and $$y$$ are windows in the two images we’re comparing.
- $$\mu_x$$ and $$\mu_y$$ are the mean brightness values of $$x$$ and $$y$$, respectively.
- $$\sigma_x$$ and $$\sigma_y$$ are the standard deviations of $$x$$ and $$y$$, respectively.
- $$\sigma_{xy}$$ is the covariance of $$x$$ and $$y$$.
- $$C_1$$ and $$C_2$$ are constants for numerical stability.

SSIM ranges from −1 to 1. The closer it gets to 1, the more similar the images are. As a rough rule of thumb, I’d consider two images with an SSIM of 0.9 or higher almost identical.

For a color image, we can calculate SSIM separately on each of the red, green, and blue channels and take the average. Here’s how that looks mathematically.

$$\text{SSIM}_{r}(R_{1}, R_{2}), \text{SSIM}_{g}(G_{1}, G_{2}), \text{SSIM}_{b}(B_{1}, B_{2}),$$

$$\text{SSIM}_{rgb} = \frac{1}{3} \text{SSIM}_{r} + \frac{1}{3} \text{SSIM}_{g} + \frac{1}{3} \text{SSIM}_{b}$$

Let’s put those equations to work in Python.

I wrote this code for my capstone design project. The ground-truth mel spectrogram image is img1. I compared it with img2, img3, and img4 using SSIM to see which GAN did the best job of reconstructing the mel spectrogram. There’s an MSE calculation in there too, but you can ignore it for now.

```python
import numpy as np
import matplotlib.pyplot as plt
import imageio.v2 as imageio
from skimage import img_as_float
from skimage.metrics import structural_similarity as ssim
from skimage.metrics import mean_squared_error
import os

# Update the file paths
path1 = os.path.expanduser('C:\\capstone\\test4_origin.wav_mel_spectrogram.png')
path2 = os.path.expanduser('C:\\capstone\\test4_msdmpd_converted_generated.wav_mel_spectrogram.png')
path3 = os.path.expanduser('C:\\capstone\\test4_medmpdsnake_converted_generated.wav_mel_spectrogram.png')
path4 = os.path.expanduser('C:\\capstone\\test4_mrdmpd_converted_generated.wav_mel_spectrogram.png')

# Load the images
img1 = img_as_float(imageio.imread(path1))
img2 = img_as_float(imageio.imread(path2))
img3 = img_as_float(imageio.imread(path3))
img4 = img_as_float(imageio.imread(path4))

# Resize the images
min_rows = min(img1.shape[0], img2.shape[0], img3.shape[0], img4.shape[0])
min_cols = min(img1.shape[1], img2.shape[1], img3.shape[1], img4.shape[1])

img1 = img1[:min_rows, :min_cols]
img2 = img2[:min_rows, :min_cols]
img3 = img3[:min_rows, :min_cols]
img4 = img4[:min_rows, :min_cols]

# Choose win_size
win_size = min(3, min_rows, min_cols) if min(min_rows, min_cols) >= 3 else 1

# Calculate SSIM and MSE
def calculate_metrics(imgA, imgB):
    ssim_total = 0
    mse_total = 0
    for i in range(3):  # Loop over the RGB channels
        ssim_val = ssim(imgA[:,:,i], imgB[:,:,i], win_size=win_size, data_range=imgB[:,:,i].max() - imgB[:,:,i].min())
        mse_val = mean_squared_error(imgA[:,:,i], imgB[:,:,i])
        ssim_total += ssim_val
        mse_total += mse_val
    return ssim_total / 3, mse_total / 3  # Return the averages

ssim12, mse12 = calculate_metrics(img1, img2)
ssim13, mse13 = calculate_metrics(img1, img3)
ssim14, mse14 = calculate_metrics(img1, img4)


# Visualize the results
fig, axes = plt.subplots(nrows=1, ncols=4, figsize=(20, 4), sharex=True, sharey=True)
ax = axes.ravel()

ax[0].imshow(img1)
ax[0].set_xlabel('Original Image')
ax[0].set_title('original')

ax[1].imshow(img2)
ax[1].set_xlabel(f'MSE: {mse12:.2f}, SSIM: {ssim12:.2f}')
ax[1].set_title('msdmpd')

ax[2].imshow(img3)
ax[2].set_xlabel(f'MSE: {mse13:.2f}, SSIM: {ssim13:.2f}')
ax[2].set_title('medmpdsnake')


ax[3].imshow(img4)
ax[3].set_xlabel(f'MSE: {mse14:.2f}, SSIM: {ssim14:.2f}')
ax[3].set_title('mrdmpd')

plt.tight_layout()
plt.show()
```

That’s it for my post on SSIM. Thanks for reading 😁😁
