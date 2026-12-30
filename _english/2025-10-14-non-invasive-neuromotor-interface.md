---
layout: post
lang: en
title: "Paper Review — A Generic Non-Invasive Neuromotor Interface for Human-Computer Interaction"
date:   2025-10-14T13:22:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "I review a wrist EMG interface paper and focus on gesture alignment, Conformers and learning features that transfer across users."
categories:
  - 인공지능-분야-공부
  - 논문-리뷰
cover:  "/assets/post/metaemg.png"
translation_key: '2025-10-14'
permalink: /en/posts/non-invasive-neuromotor-interface/
---

It’s been way too long again. I keep telling myself how important consistency is, and lately I’ve been thinking about how badly I’ve been keeping up with it. If I had to make excuses, between writing papers, meeting milestones for a government-funded research project, and doing the work my professor assigns me, the blog keeps taking a back seat... I posted a lot in 2024, and I’m pretty disappointed I haven’t managed to do the same in 2025.

Today I’d like to review a paper I came across while working on something my professor asked me to do for that research project. I’m only going to cover the parts I needed for the project, so this will be a selective review.

The paper is fresh out of Meta, “A Generic Non-Invasive Neuromotor Interface for Human-Computer Interaction” (2025). As you read, it might help to think of it as a paper about using surface electromyography (sEMG) to understand the neural signals involved in handwriting.

The project I’m working on involves extracting EMG signals from people with limb loss and training models on those signals, so that’s what guided my reading.

# Discrete-gesture time alignment

In the experiment, the researchers only record when participants are prompted to perform a gesture. That means the labels don’t line up exactly with the sEMG signals, making it difficult for the model to infer when the gesture actually happened.

Reaction times also vary from person to person, so the prompt time and the actual gesture time don’t match.

The authors propose using an MPF-based generative model to search for the gesture times that best explain the observed signal.

Here’s the problem in a nutshell.

	Prompt given at 3 seconds — “Pinch your index finger now.”

	Actual gesture at 3.2 seconds — a 0.2-second reaction delay throws off training.

1. __Step 1 — Cut out and average EMG segments centered on the prompt time (3 seconds)__

	Assume the index pinch happened at 3 seconds → collect EMG patterns from 2.9 to 3.1 seconds → average them to get the index pinch template φ(t).

2. __Step 2 — Find the actual time__

	- The observed EMG signal x(t) is a sum of time-shifted templates plus noise.

	- Adjust t_k to move each template left or right.

	- The best-fitting position gives us the estimated time of the gesture.

	$$
	x(t) = \sum_{k=0}^{K} \phi_k(t - t_k) + n(t)
	$$


3. __Step 3 — Slide the templates around until they match the actual signal as closely as possible__

	- Prompts go [index pinch at 1 s] → [thumb tap at 2 s] → [middle finger pinch at 3 s].

	- In the actual signal, the EMG patterns overlap, making it hard to tell where each gesture starts and ends.

	- The generative model has a template φ for each gesture.

	- Slide the templates along the time axis and combine them. Find the combination of t_k values that brings the sum closest to the observed signal.


	$$
	\min_{t_k,\; k=0,\dots,K}
	\int_t \left(
	x(t) - \sum_{k=0}^{K} \phi_k(t - t_k)
	\right)^2 dt
	$$


	x(t) denotes the 384-dimensional MPF features.

	ϕₖ(t) is the prototype spatiotemporal waveform for gesture k.

	t_k is the time the event occurred.

	n(t) is noise.


4. __The paper separates the E and M steps because optimizing both sets of variables at once would make this nonlinear problem prohibitively expensive.__

	- In the E-step (finding templates), fix t_k. Solving for φ_k becomes a linear problem (easy!).

	- In the M-step (finding times), fix φ_k. Solving for t_k becomes a search problem, handled with beam search.

# Conformer

Now let’s look at how the researchers handle long-range temporal dependencies. They use Conformer, a model Google developed for speech recognition in 2020. It combines self-attention with convolution.

Conformer lets them tackle two things at once, long-range temporal dependencies and local patterns.

1. __Handling long-range temporal dependencies__

	- Handwriting forms long sequences of characters → words → sentences. Self-attention is good at capturing dependencies over those distances.

2. __Recognizing local patterns__

	- Convolution extracts local features from neighboring EMG patterns.

	- It picks up the stroke patterns of individual characters.

The authors adapt Conformer for streaming. Causal masking enables real-time processing, so the decoder uses only the information available up to the current time without looking ahead.

They limit the attention window to 16 time steps in layers 1–10 and 8 time steps in layers 11–15. For downsampling, they use strided convolutions with stride 2 in layer 5 and another stride of 2 in layer 10.

Finally, they combine this with connectionist temporal classification (CTC) loss.

Here’s why Conformer is a good fit for handwriting recognition from EMG.

1. __Feature extraction at multiple scales__

	- Convolution captures short character strokes.

	- Attention captures longer word and sentence patterns.

2. __No manual time alignment required__

	- CTC automatically learns the alignment between EMG and characters, so there’s no need to label individual frames.

3. __Real-time processing__. Causal masking lets us decode online with minimal streaming latency.


# Representation Invariance Learning

Let’s talk about training now. This part is actually why I picked up the paper in the first place.

EMG signals vary a lot. Several factors are at play.

First, muscle mass, subcutaneous fat, and anatomy vary from person to person.

Second, the electrode positions shift slightly each time you put on the band.

Third, changes in posture, like your arm angle or wrist rotation, affect the signal.

Fourth, even the same gesture can produce different EMG power levels.

Plenty of other biological factors contribute to the variability too. The authors point out that **the differences between repetitions of the same gesture can be as large as the differences between distinct gestures**.

So how do we train a model that generalizes? The idea is to learn invariance across the layers of an LSTM. I’ll explain using an experiment from the paper.

1. __Experimental design__

	- 50 participants × 3 sessions = 150 recordings

	- Extract a 500 ms EMG snippet for each gesture.

	- Analyze the hidden states of three LSTM layers.

2. __Analysis__

	- Calculate how much of the variance in each LSTM layer’s representations each factor explains.

	$$
	\frac{\operatorname{Var}_{\xi}\!\left[ \mathbb{E}_{X}[\,X \mid \xi\,] \right]}{\operatorname{Var}_{X}[X]}
	$$

	X is the LSTM representation vector.

	ξ is a particular factor (gesture, user, position, or power).

	The numerator is the variance of the means grouped by that factor.

	The denominator is the total variance.

<div align="center">
	<img src="/assets/post/metaemg.png" alt="How gesture and user representations change across LSTM layers">
</div>

3. __Layer-by-layer analysis__

	__Layer 1 (shallow)__

	- Gesture clusters are hard to distinguish.

	- The same gesture is spread out across users and sessions.

	- Shapes (users) stand out more clearly than colors (gestures).

	__Layer 3 (deep)__

	- The gesture clusters are clearly separated.

	- User and session effects are much smaller.

	- The same gesture lands in a similar place regardless of who performs it.

Data diversity also helps the LSTM handle variability. Training on data from 4,900 different users lets the network naturally pick up common patterns. The following isn’t in the paper. I wrote a little pseudocode to show how I picture the training process.

```python

# Training in pseudocode
for batch in training_data:
    user1_index_pinch = [EMG_pattern_A]
    user2_index_pinch = [EMG_pattern_B]  # Very different from A
    user3_index_pinch = [EMG_pattern_C]  # Different again

    # The network has to find what A, B, and C have in common.
    # → Ignore superficial differences and learn the underlying pattern.

```

Here’s how I’d sum up the role of the LSTM.

1. __Hierarchical abstraction — Each LSTM layer learns a more abstract representation.__

	- Layer 1 captures raw EMG features and retains user-specific characteristics.

	- Layer 2 captures intermediate patterns with some abstraction.

	- Layer 3 represents the gesture as an abstract concept independent of the user.

2. __The information bottleneck principle__

	- The limited size of the LSTM hidden state (512 dimensions) naturally encourages the network to discard unnecessary information.

3. __What we gain by learning invariance__

	- Generalization across users lets new users get started without calibration.

	- Stability across sessions means performance holds up after you take the band off and put it back on.

	- Robustness to posture means the model can still recognize gestures when your arm angle changes.

Ultimately, the whole point of this process, and its most important result, is **a general-purpose EMG decoder that works without tuning it for each person**.

--------

That’s it for the paper. **But!!** Today I thought I’d do something a little different and share what goes through my head when I read a paper.

I’m in charge of one main project and one side project in the lab. Whenever I finish reading a paper, I always ask myself, “How could I apply this to my own project??!!”

I mentioned earlier that I read this paper for a government-funded project. Basically, we’re developing a prosthetic leg for people with limb loss. Here’s how I thought through applying the ideas in this paper to our project.

1. __Where we stand and the key differences__

	- Meta’s study had data from over 6,000 healthy participants.

	- Our project has data from a limited number of participants with limb loss.

	- EMG patterns from residual muscles vary from person to person.

2. __Ways to handle limited data__

	- Step 1. Pretrain on gait EMG from healthy participants.

	- Step 2. Fine-tune on data from participants with limb loss.

	- Try contrastive learning.

	- Use a hierarchical LSTM to learn invariance.

	- Fine-tune for individual participants. (The paper says fine-tuning adds little when the training set is large but can help when data is scarce.)


3. __Try MPF features__

	The authors write, “MPF features offer clear advantages on the wrist classification task over RMS power.”

That’s how I try to connect the papers I read to my own projects. 😊😊 I’ll wrap up here for today.
