---
layout: post
lang: en
title: "What Is a Transformer?"
date:   2024-10-09T20:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "I revisit the original Transformer paper to understand self-attention, positional encoding and the encoder and decoder."
categories:
  - 인공지능-분야-공부
  - 논문-리뷰
cover:  "/assets/post/transformer.png"
translation_key: '2024-10-09'
permalink: /en/posts/transformer/
---

It’s been a while since my last paper review! Last time we talked about [MusicGen](/en/posts/musicgen/).
Today I’ll review “Attention Is All You Need” (2017), the paper that introduced the Transformer. It’s the foundation of the MusicGen decoder and something anyone studying AI absolutely has to know!!!

1. __Background__

    Earlier models based on recurrent neural networks (RNNs) and convolutional neural networks (CNNs) faced challenges with learning long-range context and, especially for RNNs, parallel processing. The Transformer was designed to tackle these problems.

    - __Removing recurrence.__ Getting rid of the RNN’s sequential computations lets us parallelize them and speed up training.

    - __Self-attention.__ Each word in the input can connect directly to every other word, making it easier to learn long-range dependencies.

2. __Model Architecture__

    <img src="/assets/post/transformer.png">
    _Figure 1. The Transformer architecture_

    The Transformer follows an encoder-decoder architecture designed for general sequence-to-sequence tasks. As you can see on the left and right of the diagram, both the encoder and the decoder use stacks of self-attention and pointwise, fully connected layers.

    __2.1 Encoder and Decoder Stacks__

    - **Encoder.** The encoder is a stack of identical layers (typically N = 6). Each layer has two sublayers. First comes __multi-head self-attention__, followed by a __position-wise fully connected feed-forward network__. Each sublayer has a residual connection followed by layer normalization. We can express the result as $$\text{Sublayer output} = \text{LayerNorm}(x + \text{Sublayer}(x))$$. Here x is the input and $$\text{Sublayer}(x)$$ is the output of the sublayer. We add the two and then apply layer normalization. To make those residual connections work, all the sublayers and embedding layers produce 512-dimensional outputs.

    - **Decoder.** The decoder is also a stack of identical layers, but each has three sublayers. The extra one performs multi-head attention over the output of the encoder stack. The rest of the structure is much the same, with one important change to self-attention. At each position, the decoder can look only at that position and the ones before it. Why? Because it makes __autoregressive predictions__. It predicts the next word one at a time, using only words it’s already seen. We have to keep each position from peeking at future words. The technique we use for that is called __masking__.

    __2.2 Attention__

    <img src="/assets/post/attention.png">
    _Figure 2. Scaled dot-product attention on the left. On the right, multi-head attention consists of several attention layers running in parallel._

    An attention function maps a query and a set of key-value pairs to an output. The query Q, keys K, and values V are all vectors. We calculate the output as a weighted sum of the values. A compatibility function between Q and each K determines how much weight its corresponding value gets.

    - __Scaled dot-product attention.__ The keys and values have dimensions $$d_k$$ and $$d_v$$, respectively. Here’s the equation.

    $$
    \text{Attention}(Q, K, V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right) V
    $$

    We use the dot product of Q and K to judge how closely they’re related. The larger the result, the stronger the connection. If the scores get too large, though, they push softmax into a region with very small gradients. So we divide by $$\sqrt{d_k}$$.

      Let me give you an example. Suppose a Transformer is trying to understand the sentence “I love cats.” Here’s the role each word might play.

      - “I” is the subject (a person).
      - “love” is the verb (an action).
      - “cats” is the object (the target of the action).

      As the model learns what these three words mean, it also needs to figure out what each word does in the sentence and how they connect. Let’s walk through the attention equation with that in mind.

      #### What do the query (Q), key (K), and value (V) do?

      - __Query (Q)__ represents the word I want to focus on right now. If I want to see how “love” relates to the other words in the sentence, “love” supplies the query.

      - __Key (K)__ represents the information each word in the sentence has to offer. It helps express what that word means.

      - __Value (V)__ is the actual information we pass along. We use it to incorporate each word’s meaning into the final output.

      So our query from “love” is trying to figure out how it relates to the words (keys) in “I love cats.”

      #### Taking the dot product of queries and keys to measure similarity

      - As I mentioned earlier, the dot product of Q and K gives us a similarity score for the two vectors.

      - Here we’ll calculate the scores between the query from “love” and the keys from “I,” “love,” and “cats.”

      - A larger dot product suggests a stronger connection between two words. For instance, “love” and “I” might get a high score because they’re the verb and subject. “Love” and “cats” could also score highly because they’re the verb and object.

      #### Calculating weights with scaling and softmax

      - We scale each dot product by dividing by the square root of the dimension of K. This brings large scores down so softmax doesn’t give us overly extreme results.

      - We pass the scaled scores through softmax to get weights representing each word’s importance to this query.

      - For instance, given the query from “love,” the words “I” and “cats” might get higher weights, and “love” itself might get a lower one. (It depends on the situation.)

      #### Calculating the final output

      - Finally, we multiply each value vector V by its weight and sum the results. This weighted sum gives the query from “love” information about the sentence as a whole.

      - In other words, by attending to “I” and “cats” and their roles as subject and object, “love” can learn its own role in the sentence.

    - __Multi-head attention.__ The authors found an advantage to projecting Q, K, and V multiple times. They start with $$d_{\text{model}}$$-dimensional vectors and use different learned linear projections for each head. (Think back to the idea of projection from high school math.)
    They project Q, K, and V a total of h times and run the attention function on all those projections in parallel. Each head produces a $$d_v$$-dimensional output.
    They concatenate those outputs and project the result once more to get the final output, as shown in Figure 2.

    For example, with a model dimension of 512 and h = 8 parallel attention heads, we can use $$d_k = d_v = d_{\text{model}}/h = 64$$.
    Since each head works in fewer dimensions, the overall cost is similar to computing a single attention function at the full model dimension. Let’s look at the equations.

    $$
    \text{MultiHead}(Q, K, V) = \text{Concat}(\text{head}_1, \ldots, \text{head}_h)W^O
    $$

    $$
    \text{where } \text{head}_i = \text{Attention}(QW_i^Q, KW_i^K, VW_i^V)
    $$

    We feed the linearly projected versions of Q, K, and V to the attention function, concatenate the heads, and multiply by a learned weight matrix to map the final output to the dimension we want.
    Here’s one way to picture it.

    - The first attention head might focus on the subject-verb relationship between “I” and “love.”

    - The second might learn the verb-object relationship between “love” and “cats.”

    - The third might use the relationship between “I” and “cats” to help make sense of the sentence as a whole.

    Putting those perspectives together lets the model process the sentence all at once and build a richer understanding and representation of it.

    __Position-wise Feed-Forward Networks__

    This network takes the output of the self-attention layer at each position and processes it separately, letting the model perform more complex transformations on each word’s features.
    Because the operation runs independently at each position, the encoder or decoder can apply a complex nonlinear transformation to the information at a particular point in the sequence.
    Here’s the equation.

    $$
    FFN(x) = \text{max}(0, xW_1 + b_1)W_2 + b_2
    $$

    Here x is the output of the self-attention layer. We multiply x by the first learnable weight matrix, add a bias, and apply the ReLU activation function.
    That nonlinear transformation lets the model learn more complex features. We then multiply by the second weight matrix and add another bias to get the final output, bringing us back to the original model dimension.
    Again, we do this independently at each position in the sequence, so the encoder or decoder can transform the information at each position nonlinearly.

    __Embeddings and Softmax__

    As in other sequence transduction models, learned embeddings turn the input and output tokens into vectors of dimension $$d_{\text{model}}$$.
    An ordinary learned linear transformation followed by softmax turns the decoder output into probabilities for the next token.

    __Positional Encoding (PE)__

    Positional encoding is how the Transformer represents position information.
    An RNN processes the sequence in order. A Transformer doesn’t inherently know the position of a word because it processes words in parallel.
    To make up for that, positional encoding adds position information to each word vector so the model can learn the order of the words and the distances between them.
    Words close together have similar values in the periodic functions, giving the model a way to learn that they’re near each other.
    Words farther apart have more distinct patterns across the different periods, so the model can tell they’re separated.

    $$
    PE_{(pos, 2i)} = \sin\left(\frac{pos}{10000^{\frac{2i}{d_{model}}}}\right)
    $$

    $$
    PE_{(pos, 2i+1)} = \cos\left(\frac{pos}{10000^{\frac{2i}{d_{model}}}}\right)
    $$

3. Why Self-Attention

    So why is self-attention so useful?! What makes the Transformer so good?! Let’s sum up what we’ve seen.


    - Long-Term Dependencies

        An RNN has to go through many steps to learn a relationship between a word near the beginning of a sentence and a word near the end. That’s inefficient.
        With self-attention, every word can connect directly to every other word. We can compute dependencies among all the words in one attention operation.

    - Computational efficiency and parallelism

        An RNN has to work through a sequence in order, which makes parallelization difficult.
        Self-attention lets us calculate relationships between words simultaneously. That’s especially efficient on parallel hardware like GPUs.

    - Handling variable-length inputs

        Self-attention can process sequences of different lengths without requiring a single fixed input length.

    - Interpretability

        Attention weights let us inspect which words the model attended to when predicting a particular word.


    In fact, the authors use algorithmic complexity to make their case in Table 1 of the paper. (I’ll skip the table here.)

That covers the motivation, the architecture, and the main advantages of the model. Hope it helped 😁
