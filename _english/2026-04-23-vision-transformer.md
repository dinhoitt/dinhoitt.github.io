---
layout: post
title: "What Is a Vision Transformer (ViT)?"
lang: en
date:   2026-04-23T20:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "How can a Transformer read an image? I go through patches, embeddings and the experiments in the original Vision Transformer paper."
categories:
  - 인공지능-분야-공부
  - 논문-리뷰
cover:  "/assets/post/vit.png"
translation_key: "2026-04-23"
permalink: /en/posts/vision-transformer/
---


Hi everyone, it’s been a while! I’ve just started studying vision-language models (VLMs), so today I’d like to talk about one of their key components, the Vision Transformer.

The paper I’m introducing today is Dosovitskiy, Alexey, et al., “An Image is Worth 16x16 Words: Transformers for Image Recognition at Scale,” ICLR 2021. This landmark paper applied the Transformer directly to vision. ViT went on to become the backbone of countless multimodal models, including CLIP, BLIP, and LLaVA. I’ll go through the Introduction, Related Work, Method, Experiments, and Conclusion in that order.

# Introduction

In natural language processing (NLP), the Transformer has become the de facto standard. The practice of __pretraining on a large corpus and fine-tuning on smaller tasks__ is well established. Even with models exceeding 100 billion parameters, __performance shows no signs of leveling off.__

<div align="center">
	<img src="/assets/post/vit1.png" alt="ViT Model Overview">
	<p><em>[Figure 1] ViT Model Overview</em></p>
</div>

In computer vision, though, __CNNs still dominate.__ Inspired by the success of Transformers in NLP, researchers have tried applying self-attention to vision, either combining it with CNNs or replacing convolution altogether. The __specialized attention patterns__ these approaches use have made it hard to scale them efficiently on modern hardware accelerators.

The authors try applying __a standard Transformer directly to images with minimal modifications.__ Here’s the basic idea.

- Split an image into __fixed-size patches.__

- Treat each patch __like a word (token) in NLP.__

- Feed the sequence of patch embeddings into a standard Transformer.

- Train it on an image classification task with supervised learning.

Interestingly, __this approach underperforms ResNet on a medium-sized dataset like ImageNet.__ It lacks the __inductive biases built into CNNs, such as translation equivariance and locality.__

But pretrain it on __large datasets (14 million to 300 million images)__ and the picture changes completely. The authors put it this way, __“large scale training trumps inductive bias.”__ To me, that one sentence captures the whole ViT paper.

Here’s how I’d sum up the paper’s contributions.

- The authors introduce the __Vision Transformer (ViT)__, which applies a standard Transformer directly to images.

- They achieve state-of-the-art results on multiple benchmarks, including 88.55% on ImageNet, 94.55% on CIFAR-100, and 77.63% on VTAB.

- ViT outperforms BiT-L at __roughly a quarter of the pretraining cost.__

- They show empirically that the scale of the data can outweigh inductive bias.

# Related Work

I’d group previous attempts to apply self-attention to vision into four broad approaches.

First, a __naive application__ of self-attention to images would have every pixel attend to every other pixel. The __cost grows quadratically with the number of pixels.__ Even a 224×224 image would require around 2.5 billion similarity calculations. So researchers have tried a number of approximations.

1. __Local neighborhood attention.__ Parmar et al. (2018) restricted self-attention for each query pixel to its local neighborhood.

2. __Sparse Transformer.__ Child et al. (2019) introduced a scalable approximation to global self-attention.

3. __Block / axial attention.__ Ho et al. (2019) and Wang et al. (2020a) took this to the extreme by applying attention along one axis at a time.

These methods worked well, but __implementing them efficiently on hardware accelerators took some intricate engineering.__

The closest prior work to ViT is __Cordonnier et al. (2020).__ Their model extracted 2×2 patches from the input image and applied full self-attention over them. It’s very similar to ViT, with two key differences.

- ViT uses __large-scale pretraining__ to show that a vanilla Transformer can outperform state-of-the-art CNNs.

- Cordonnier et al.’s 2×2 patches were practical only for low-resolution images. ViT can also handle __medium-resolution images.__

So when I think about ViT’s contribution, the __originality of the idea__ matters less to me than __proving it at scale__ and __making it work at practical resolutions.__

# Method

## Vision Transformer(ViT)

Let’s start with the overall architecture. We can break the flow of data through ViT down into eight steps.

1. Image input

2. Split into patches

3. Patch embedding (linear projection)

4. Prepend a [class] token

5. Add position embeddings

6. Pass through L Transformer encoder layers

7. Extract the [class] token and apply layer normalization (LN)

8. Classification head

Now let’s take it one piece at a time.

### Turning an Image into a Sequence of Patches

A standard Transformer takes a 1D sequence of token embeddings as input. So to work with a 2D image, we first reshape it as follows.

$$
x \in \mathbb{R}^{H \times W \times C} \rightarrow x_p \in \mathbb{R}^{N \times (P^2 \cdot C)}
$$

- $$H, W$$ are the dimensions of the original image.

- $$C$$ is the number of channels (3 for RGB).

- $$(P, P)$$ is the resolution of each patch.

- $$N = HW/P^2$$ is the total number of patches, i.e., the __effective sequence length of the Transformer.__

For ViT-Base/16, with a 224×224 input and 16×16 patches, we get $$N = 224^2 / 16^2 = 196$$ patches. Each patch has $$16 \times 16 \times 3 = 768$$ dimensions.

We map each flattened patch to D dimensions using a __learnable linear projection__ $$E$$. We call the result a __patch embedding.__

### The [class] Token and Position Embeddings

Much like BERT’s [class] token, ViT __prepends a learnable embedding__ to the sequence of patch embeddings. The final layer’s output for this token, $$z_L^0$$, serves as the __representation of the entire image__ and goes to the classification head.

To retain location information, ViT adds __position embeddings__ to the patch embeddings. The authors use standard learnable 1D position embeddings and report no significant gains from more sophisticated 2D-aware methods. That’s because the model can __learn the 2D spatial structure on its own__ from 1D position information alone. We’ll see this in the experiments later.

Putting it all together, we can write the input embeddings as follows.

$$
z_0 = [x_{class}; \ x_p^1 E; \ x_p^2 E; \ \cdots; \ x_p^N E] + E_{pos}
$$

$$
E \in \mathbb{R}^{(P^2 \cdot C) \times D}, \quad E_{pos} \in \mathbb{R}^{(N+1) \times D}
$$

One [class] token plus N patches gives us $$N+1$$ tokens in total.

### Transformer Encoder

The Transformer encoder alternates between __multi-head self-attention (MSA) blocks__ and __MLP blocks.__ Layer normalization comes __before each block (pre-norm)__, with a residual connection added after each one. The MLP consists of two layers with a GELU nonlinearity.

- __MSA block__ ($$\ell = 1, \ldots, L$$)

$$
z'_\ell = \text{MSA}(\text{LN}(z_{\ell-1})) + z_{\ell-1}
$$

- __MLP block__ ($$\ell = 1, \ldots, L$$)

$$
z_\ell = \text{MLP}(\text{LN}(z'_\ell)) + z'_\ell
$$

- __Final image representation__

$$
y = \text{LN}(z_L^0)
$$

Apply LN to the output at position 0 of the last layer (the [class] token) and you have the final image representation. Of the $$N+1$$ tokens, __only the output of the [class] token__ goes into classification. The rest are discarded.

### Inductive Bias

This, I think, is the most important design principle behind ViT. The authors stress that ViT has __far less image-specific inductive bias__ than a CNN.

- __CNNs__ have locality, 2D neighborhood structure, and translation equivariance __built into every layer.__

- In __ViT__, only the MLP layers are local. Self-attention layers are __global.__

ViT makes use of 2D structure in __just two places.__

1. When it cuts the image into patches at the very beginning.

2. When it adjusts position embeddings for images of a different resolution during fine-tuning.

Beyond that, the position embeddings initially contain no 2D location information. ViT has to __learn all the spatial relationships from scratch.__ This ties directly into “scale trumps inductive bias” from the Introduction.

## Hybrid Architecture and Fine-Tuning

You can also build a hybrid model by __forming the input sequence from a CNN feature map__ in place of raw image patches. In that case, the patch embedding projection $$E$$ acts on patches extracted from the CNN feature map.

ViT follows the usual recipe of __pretraining on a large dataset and then fine-tuning on a downstream task.__ For fine-tuning, the authors remove the pretrained prediction head and attach a zero-initialized $$D \times K$$ feedforward layer, where $$K$$ is the number of downstream classes.

Interestingly, it helps to __fine-tune at a higher resolution than the one used for pretraining.__ For higher-resolution inputs, the patch size stays the same and the sequence gets longer. The pretrained position embeddings no longer fit, so the authors resize them using __2D interpolation.__

# Experiments and Results

The authors evaluate how well ViT, ResNet (BiT), and the hybrid model learn representations. The experiments cover comparisons with the state of the art, data requirements, scaling, and an analysis of the internal representations.

## Setup

The authors pretrain on three datasets.

| Dataset | Classes | Images |
|---|---|---|
| ImageNet (ILSVRC-2012) | 1,000 | 1.3M |
| ImageNet-21k | 21,000 | 14M |
| JFT | 18,000 | 303M |

They use three ViT variants based on BERT configurations.

| Model | Layers | Hidden D | Heads | Params |
|---|---|---|---|---|
| ViT-Base | 12 | 768 | 12 | 86M |
| ViT-Large | 24 | 1,024 | 16 | 307M |
| ViT-Huge | 32 | 1,280 | 16 | 632M |

Names like __ViT-L/16__ tell you both the model size and the patch size (L = Large, 16 = 16×16 patches). Sequence length is inversely proportional to the square of the patch size, so __smaller patches cost more to process.__

## Comparison to State of the Art

<div align="center">
	<img src="/assets/post/vit2.png" alt="Comparison with state of the art">
	<p><em>Comparison with state of the art on popular image classification benchmarks</em></p>
</div>

Here’s how the largest model, ViT-H/14, and ViT-L/16 compare with BiT (Big Transfer) and Noisy Student. A few things stand out.

- __ViT-L/16 (JFT) beats BiT-L trained on the same dataset on every task__ while using __far less compute.__

- __ViT-H/14__ sets new records with 88.55% on ImageNet, 94.55% on CIFAR-100, and 77.63% on VTAB.

- BiT-L: 9.9k TPUv3-core-days, Noisy Student: 12.3k vs __ViT-H/14: 2.5k__

- Even ViT-L/16 trained only on the public ImageNet-21k dataset is competitive at 0.23k core-days.

## Pre-training Data Requirements

For me, this is the most important experiment in the ViT paper. It answers the question, __“How much does dataset size matter for a model with as little inductive bias as ViT?”__

<div align="center">
	<img src="/assets/post/vit3.png" alt="Transfer to ImageNet">
	<p><em>[Figure 2] Transfer to ImageNet (Figure 3 in the paper)</em></p>
</div>

An interesting pattern emerges from the pretraining results across the three datasets (ImageNet, ImageNet-21k, and JFT-300M).

- On __ImageNet (1.3M)__, ViT-Large __actually does worse__ than ViT-Base, even with regularization.

- On __ImageNet-21k (14M)__, ViT-Base and ViT-Large __perform about the same.__

- On __JFT-300M (303M)__, __larger models have a clear advantage.__

The BiT CNN also beats ViT on ImageNet, but __ViT pulls ahead as the dataset grows.__

The results are consistent across subsets of JFT (9M, 30M, 90M, and 300M) with identical hyperparameters and no regularization. ViT-B/32 does much worse than ResNet50 at 9M but better at 90M and above. The takeaway is that __convolutional inductive bias helps on small datasets. With enough data, learning patterns directly from the data is sufficient and can even be an advantage.__

That’s __“scale trumps inductive bias”__ in action.

## Scaling Study

With data size no longer a bottleneck on JFT-300M, the authors look at __performance relative to computational cost.__ They make three main observations.

- __ViT has a much better performance-to-compute trade-off than ResNet.__ It achieves the same performance with __roughly a quarter to half the compute.__

- __Hybrids have a slight advantage only at smaller model sizes.__ The gap disappears for larger models, which even the authors call “somewhat surprising.”

- __ViT shows no signs of plateauing within the range tested__, suggesting room for further scaling.

## Inspecting Vision Transformer

The authors look at how ViT processes images from three angles.

1. __Initial linear embedding.__ The principal components of the first layer’s projection filters __resemble basis functions for fine structure within a patch.__ They play a similar role to early filters in a CNN.

2. __Position embeddings.__ Nearby patches have similar embeddings, and rows and columns emerge as distinct patterns. The __learnable 1D embeddings pick up 2D structure on their own.__

3. __Attention distance.__ This is analogous to the receptive field in a CNN. Some heads __attend to most of the image from the very first layer__, integrating global information. Others keep their attention close by and capture local features. __Attention distance increases with depth.__

The attention distance analysis really stood out to me. You can actually see one of the key differences between ViT and a CNN. ViT can __use global information right from the start.__

## Self-supervision

Finally, the authors run a preliminary experiment on __masked patch prediction__, modeled after BERT’s masked language modeling. ViT-B/16 reaches 79.9% accuracy on ImageNet, a gain of 2 percentage points over training from scratch. The authors acknowledge that there’s still a sizable gap of 4 points behind supervised pretraining.

# Conclusion

Here’s how the authors wrap up the paper.

- __What sets the approach apart?__ Beyond extracting patches, they introduce no image-specific inductive bias. They treat an image as a sequence of patches and process it with a standard Transformer encoder.

- __Why this strategy?__ It’s simple and scalable, and __works surprisingly well when paired with large-scale pretraining.__

- __How well does it do?__ It matches or beats the state of the art on many image classification datasets at a relatively low pretraining cost.

They then suggest three directions for future work.

1. __Extend ViT to other vision tasks such as detection and segmentation.__ The results from DETR (Carion et al., 2020) make this look promising.

2. __Explore self-supervised pretraining.__ Closing the current 4-point gap with supervised pretraining is important.

3. __Scale up further.__ ViT hasn’t yet plateaued, so going bigger could bring more gains.

What’s interesting is that __these three directions became a roadmap for subsequent vision research.__ Detection gave us Swin Transformer and the DETR family, self-supervision gave us MAE, DINO, and MoCo v3, and, crucially, __the contrastive branch of self-supervision led to CLIP and ushered in the era of VLMs.__

# Wrapping Up

Reading ViT closely again from the very beginning left me thinking that __good papers have a simple message.__ Here’s a paper you can sum up in one sentence, “Scale trumps inductive bias,” and it changed the entire course of vision and multimodal research.

Coming from audio processing, I find ViT’s __“pixels → patches”__ tokenization conceptually very similar to the __“samples → frames”__ step in audio. Every time I spot one of these connections between modalities, I’m struck all over again by how versatile the Transformer architecture is.

In my next post, I plan to cover __CLIP__, the natural next step after ViT. It picked up right where the ViT authors left off in their conclusion, with that point about the importance of closing the self-supervised learning gap. That’s it for today! Thanks for reading. 😊
