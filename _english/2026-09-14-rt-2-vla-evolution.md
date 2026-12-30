---
layout: post
title: "What Is RT-2? Comparing RT-2, π₀, and VLANeXt"
lang: en
date:   2026-09-14T15:39:00+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "I go back to RT-2’s action tokens and compare the way RT-2, π₀ and VLANeXt turn a robot’s observations into actions."
categories:
  - 인공지능-분야-공부
  - 논문-리뷰
cover:  "/assets/post/rt2_overview.png"
translation_key: "2026-09-14"
permalink: /en/posts/rt-2-vla-evolution/
---

Today I want to go back to the beginnings of Vision-Language-Action (VLA) models with one of the papers that started it all, **RT-2: Vision-Language-Action Models Transfer Web Knowledge to Robotic Control.** I recently wrote about [π₀](/en/posts/pi0/) and [VLANeXt](/en/posts/vlanext/). Somehow I’ve ended up introducing these in reverse order!

At first glance, the idea behind RT-2 is incredibly simple.

> **Action is another language.**

Represent robot actions as language tokens and let an existing vision-language model (VLM) output actions directly.

But if you look at later VLA research, that idea didn’t stay quite the same. With **an action expert, flow matching, and action chunking**, π₀ brought actions back into continuous space. VLANeXt went a step further, running controlled experiments to ask, **“Of all the design choices we can make in a VLA, which ones actually matter?”**

In this post, I’ll go over the motivation and method behind RT-2 first. Then we’ll trace how VLA architectures evolved from **RT-2 → π₀ → VLANeXt.**

# Motivation

Today’s LLMs and VLMs learn a wealth of semantic knowledge and reasoning skills from internet-scale datasets.

For example, a VLM can recognize objects in an image, work out the relationships between them, and even reason about which object would suit a particular situation. Those abilities sound incredibly useful for a general-purpose robot that has to work in a variety of real environments.

But there are two problems.

The first is **the gap in scale between robot data and web data.**

Strong VLMs train on billions of image-text samples from the web. It’s hard to collect that many real robot trajectories in practice, so matching the generalization of a web-scale model using robot data alone is a tall order.

The second problem goes a little deeper.

> **A VLM gives us words. A robot needs movement.**

A VLM understands semantic labels or text prompts and outputs natural language. A real robot needs low-level actions like these.

$$
[\Delta x, \Delta y, \Delta z,
\Delta r_x, \Delta r_y, \Delta r_z,
gripper]
$$

Earlier work on LLMs and VLMs in robotics usually looked something like this.

```text
VLM / LLM
   ↓
high-level planning
   ↓
robot skill / primitive
   ↓
low-level controller
   ↓
robot action
```

The VLM decided **what to do**, while a separate controller handled the actual motor control.

Here’s the question RT-2 asks.

> **Can we connect a large pretrained VLM directly to low-level robot control?**

In other words, the authors wanted to go from this

```text
VLM → planner → controller
```

to this.

```text
VLM → robot action
```



<div align="center">
  <img src="/assets/post/rt2_overview.png" alt="RT-2 overview">
  <p><em>[Figure 1] Overview of RT-2</em></p>
</div>

RT-2’s core idea offers a remarkably simple way to tackle this problem.

> **What if we represented robot actions as a language too?**

Put another way,

$$
\boxed{\text{Action is another language}}
$$



# RT-2 Method

Here’s the overall flow of the RT-2 method.

```text
Pre-trained VLM
      ↓
Robot action discretization
      ↓
Action tokenization
      ↓
Web data + Robot data co-fine-tuning
      ↓
Action token generation
      ↓
De-tokenization
      ↓
Closed-loop robot control
```

Let’s walk through it step by step.

## 1. Start with an Existing Pretrained VLM

RT-2 gets a head start on training a robot policy.

The authors take **PaLI-X** and **PaLM-E**, both pretrained on internet-scale vision-language data, and fine-tune them into VLAs.

The idea is to take the VLM’s existing capabilities

- visual understanding
- language understanding
- semantic knowledge
- reasoning capability

and bring them into the robot policy.

The model learns **physical skills** from robot data and uses the **semantic knowledge** it picked up on the web to apply those skills in new situations.

$$
\text{Robot Physical Skill}
+
\text{Web Semantic Knowledge}
\rightarrow
\text{RT-2}
$$

## 2. Convert Continuous Actions into 256 Bins

The problem is that a VLM normally outputs text tokens.

A robot’s position and rotation are continuous values. We can’t use them directly as language model outputs.

RT-2’s action space has three main components.

- 6-DoF end-effector position / rotation displacement
- gripper extension
- episode termination command

The authors discretize each continuous dimension into **256 uniform bins.**

For example, take a continuous action like

$$
\Delta x = 0.037
$$

and map it to one of the 256 intervals.

```text
continuous value
      ↓
256-bin discretization
      ↓
bin index
      ↓
action token
```

That gives us an action token.

In the end, the whole robot action becomes a sequence of integer tokens.

$$
\text{continuous action}
\rightarrow
\text{discrete bin}
\rightarrow
\text{text token}
$$

What’s really interesting is that **from the model’s perspective, the distinction between language and action almost disappears.**

A typical visual question answering (VQA) example might look like this.

```text
Q: What is in the image?
A: a red cup
```

Here’s what robot control in RT-2 can look like.

```text
Q: What action should the robot take to <task>?
A: 132 114 128 5 25 156 ...
```



We’ve essentially turned robot control itself into a **VQA-style next-token prediction problem.**

PaLI-X already has tokens corresponding to numbers, so the authors map bin indices directly to integer tokens. For PaLM-E, they repurpose 256 rarely used tokens as the action vocabulary.

This lets the model predict robot actions with the VLM’s existing autoregressive output mechanism, without needing a new output head just for actions.

## 3. Co-Fine-Tune on Web Data and Robot Data

Another important part of RT-2 is **co-fine-tuning.**

When fine-tuning the pretrained VLM, the authors use both of these data sources together.

$$
\text{Web Vision-Language Data}
+
\text{Robot Trajectory Data}
$$



Why do it this way?

Robot datasets are much smaller than web datasets. Fine-tuning only on robot data risks making the VLM forget visual concepts and semantic knowledge it already had.

So RT-2 continues training on web-scale vision-language tasks during fine-tuning. The authors also give robot data a higher sampling weight so the much smaller robot dataset doesn’t get lost in the training mixture.

That lets the model do two things at once.

```text
Web data
→ Retain semantic and visual knowledge

Robot data
→ Learn low-level actions
```



This turns out to be a pretty important factor in how well RT-2 generalizes.

## 4. Convert Action Tokens Back into Robot Actions

At inference time, we reverse the process.

```text
Camera Image + Instruction
           ↓
          RT-2
           ↓
      Action Tokens
           ↓
      De-tokenize
           ↓
Continuous Robot Action
           ↓
        Robot
           ↓
 New Observation
```

Feeding the new observation back into the model gives us **closed-loop control.**

RT-2 is a sizable model, though. The largest RT-2-PaLI-X has 55B parameters, making real-time inference directly on a typical onboard GPU difficult.

In the paper, the authors deploy the model as a **multi-TPU cloud service** that the robot queries over the network. Here are the control frequencies they report.

- RT-2-PaLI-X-55B runs at around **1–3 Hz.**
- RT-2-PaLI-X-5B runs at around **5 Hz.**



# What RT-2 Gained from Web Knowledge Transfer

Using a large VLM as a robot controller is only part of what makes RT-2 interesting.

The key is that knowledge from the web lets the robot act on semantic concepts that never appeared explicitly in its demonstrations.

Take these instructions, for example.

- `move apple to 3`
- `move cup to Google`
- `pick up the bag about to fall off the table`
- `pick animal with different colour`
- `move banana to the sum of two plus one`

<div align="center">
  <img src="/assets/post/rt2_emergent_examples.png" alt="RT-2 emergent capabilities">
  <p><em>[Figure 2] Examples of semantic generalization in RT-2</em></p>
</div>

Even if the robot data never showed an object being moved to the number `3` or the Google logo, the model can draw on the semantic knowledge the VLM already has.

There’s an important distinction here, though.

**RT-2 isn’t learning brand-new motor skills from the web.**

Here’s what makes an instruction like `move apple to 3` possible.

```text
Web knowledge
→ Recognize the number 3

Robot data
→ Learn the pick-and-place skill

Combine the two
→ Move the apple to 3
```



So here’s how I think about the key idea behind RT-2.

$$
\boxed{
\text{New semantic condition}
+
\text{Existing motor skill}
\rightarrow
\text{New behavior}
}
$$



# Limitation of RT-2

RT-2 was an important early step for VLAs, but it has clear limitations too.

## 1. The Web Doesn’t Teach the Robot New Movements

Even with web-scale knowledge, physical skills are still limited by **the distribution of skills in the robot dataset.**

Semantic generalization can improve dramatically, but a completely new dexterous motion absent from the robot data won’t suddenly appear.

The paper’s failure cases include precise, dexterous movements like towel folding and novel motions outside the training data.

## 2. Real-Time Inference Can Become a Bottleneck

Autoregressive inference with a 55B VLM at every step gets expensive as we push toward higher control frequencies.

The 55B model’s 1–3 Hz may work for relatively slow manipulation like pick-and-place. It can be a serious constraint for fast, precise, continuous control.

## 3. Do We Really Need to Represent Actions Like Language?

From here on, I’m looking back at **structural limitations through the questions that π₀ and VLANeXt raised later.** The RT-2 paper itself doesn’t explicitly list them as limitations.

This is how RT-2 reformulates continuous robot control.

$$
\text{continuous}
\rightarrow
\text{discretization}
\rightarrow
\text{classification}
$$



It also generates the different action dimensions for one timestep as an autoregressive token sequence.

It’s a simple, powerful way to turn a VLM into a robot policy with minimal changes. But from a motor control perspective, it raises a few questions.

- Do we need to turn continuous actions into discrete language tokens?
- Does the resolution of the discretization limit action precision?
- Is sequential token prediction the best way to generate multiple action dimensions?
- How well does it work with action chunking, where we predict several future actions at once?

One important next step in answering these questions was **π₀.**

# What's different in π0?

Like RT-2, π₀ draws on the semantic knowledge of a pretrained VLM.

What changes dramatically is how it handles actions.

Here was RT-2’s starting point.

> **“We can represent actions like language.”**

Here’s how I’d read the architecture of π₀.

> **“Take semantic knowledge from the VLM, and handle continuous motor control in a way that suits actions.”**

The biggest differences are the **action expert, flow matching, and action chunking.**

## 1. Action Expert

In RT-2, language and actions essentially share the same output mechanism.

```text
RT-2
Image + Language
      ↓
     VLM
      ↓
Action Tokens
```

π₀ adds a separate set of parameters to the pretrained **PaliGemma** VLM for robot-specific states and actions. The paper calls this the **action expert.**

```text
π0
Image + Language + Proprioception
              ↓
       Pre-trained VLM
              ↕
        Action Expert
              ↓
            Action
```

The action expert adds around 300M parameters on top of the 3B PaliGemma backbone.

This gives us some separation between the visual and semantic representations the VLM excels at and the computations specific to generating robot actions.

## 2. Flow Matching

Here’s how RT-2 generates actions.

$$
\text{continuous}
\rightarrow
\text{discretize}
\rightarrow
\text{next-token classification}
$$



π₀ uses **conditional flow matching** to model the continuous action distribution itself.

```text
RT-2
Continuous Action
      ↓
256-bin Token
      ↓
Classification

π0
Noise
  ↓
Flow Matching
  ↓
Continuous Action
```

There’s no need to squeeze actions into language tokens.

The π₀ paper argues that this continuous generative formulation is well suited to the **precision** and **multimodal action distributions** required for high-frequency dexterous manipulation.

## 3. Action Chunking

RT-2 typically generates an action for the current timestep, waits for the next observation, and generates another action.

π₀ predicts a group of upcoming actions all at once.

$$
A_t = [a_t, a_{t+1}, \cdots, a_{t+H-1}]
$$

In π₀, the horizon is

$$
H=50
$$



Here’s the pattern in RT-2.

```text
RT-2
observation
    ↓
one action
    ↓
next observation
```

And here’s π₀.

```text
π0
observation
    ↓
[a_t, a_t+1, ..., a_t+49]
```

This lets π₀ model the near future of the trajectory as one continuous action chunk.

With this architecture, π₀ handles control at up to **50 Hz** on dexterous tasks.

So here’s the simplest way I’d sum up the difference between RT-2 and π₀.

$$
\boxed{
\text{RT-2: Action = discrete language token}
}
$$

$$
\boxed{
\pi_0: Action = continuous trajectory distribution
}
$$

# VLANeXt — Which VLA Designs Actually Work?

After π₀, VLA architectures start to look very different from one another.

All of these can vary from paper to paper.

- VLM backbone
- policy module
- VLM-policy connection
- action representation
- action learning objective
- camera input
- proprioception
- action chunking



The problem is that so many things change at once that it’s **hard to tell which design choices actually drive improvements.**

VLANeXt tackles that question head-on.

The authors start from a simple VLA baseline similar to RT-2/OpenVLA and run **over 500 controlled experiments** to put together a recipe for building a strong VLA.

<div align="center">
  <img src="/assets/post/vlanext_design_trajectory.png" alt="VLANeXt design trajectory">
  <p><em>[Figure 3] Design trajectory from an RT-2-style baseline to VLANeXt</em></p>
</div>

## 1. Text Token Reuse vs Separate Policy Module

The baseline in VLANeXt looks a lot like RT-2/OpenVLA.

```text
continuous action
      ↓
256 bins
      ↓
rare text token reuse
      ↓
autoregressive classification
```

It’s RT-2’s **Action is Language** approach.

The first experiment in VLANeXt asks this question.

> **Do we really need to predict actions in exactly the same token space as language?**

A **separate policy head** outperformed direct reuse of text tokens.

A **larger policy module (MetaQuery-style)** with multiple query tokens and a deeper network gave a further boost over a simple, small head.

You can see how VLAs evolved from RT-2’s fully shared output space toward **distinct roles for the VLM and the action policy.**

## 2. Action Chunking

The RT-2-style baseline uses one-step action prediction.

The authors try action chunking in VLANeXt, predicting several future actions together. They find that modeling a longer time horizon helps with action generation.

The final VLANeXt uses a **chunk size of 8.**

## 3. From Classification to a Continuous Objective

VLANeXt also runs a controlled comparison of action learning objectives.

- Bin Classification
- VQ-VAE Classification
- Regression
- DDIM
- Flow Matching



There’s one point to be careful about here.

In the early ablations, direct regression is very strong and even beats flow matching in some settings. I wouldn’t take these results to mean that **“flow matching is always the best, no matter what.”**

Once the rest of the VLA design is stronger, though, the authors find flow matching better suited to modeling precise control signals. So the final VLANeXt uses **flow matching.**

RT-2 started here.

```text
Action = Token Classification
```

With π₀ and VLANeXt, we’re moving toward this.

```text
Action = Continuous Distribution
```



## 4. VLM-Policy Connection

VLANeXt also compares ways to connect the VLM and the policy module.

- A **loose connection** keeps the VLM and policy relatively independent.
- A **tight connection** links them closely, layer by layer, as in the π series.
- A **soft connection** keeps the layer-wise links but inserts learnable queries as a latent buffer.

The **soft connection** slightly outperformed both the loose and tight options, earning a place in the final architecture.

Think of this as a middle ground. It passes semantic representations to the action policy while allowing the two spaces to remain distinct and connected.

## 5. What Matters for Perception and Action Modeling?

Beyond the policy architecture, VLANeXt also looks at perception and action modeling.

Here are some of the main findings.

- **Multiple views.** A third-person camera plus a wrist camera worked better than a single view.
- **Proprioception.** Conditioning the VLM on it was more effective than feeding it directly into the policy.
- **Visual history.** Simply adding past frames didn’t improve performance.
- **Frequency-domain auxiliary loss.** Treating the action trajectory as a time series and adding a frequency-domain loss improved performance with little overhead.
- **World modeling.** It helped, but nearly tripled the training cost, so the authors left it out of the final recipe.

Here’s what the final VLANeXt architecture looks like.

```text
Multi-view Image
+ Language Instruction
+ Proprioception
       ↓
   Qwen3-VL
       ↓
Learnable Meta Queries
   (Soft Connection)
       ↓
 Dedicated Policy Module
       ↓
 Flow Matching
       ↓
 Continuous Action Chunk
       +
Frequency-domain Loss
```



# VLA Architecture Evolution

Here’s everything we’ve covered so far in one table.

|  | **RT-2** | **π0** | **VLANeXt** |
|---|---|---|---|
| Year | 2023 | 2024 | 2026 |
| Main question | Can we turn a VLM directly into a robot policy? | How do we achieve dexterous continuous control? | Which VLA designs actually work? |
| VLM | PaLI-X / PaLM-E | PaliGemma | Qwen3-VL-2B |
| Main inputs | Image + language | Image + language + proprioception | Multi-view images + language + proprioception |
| Action representation | **Discrete token** | **Continuous** | **Continuous** |
| Action generator | The VLM itself | **Action expert** | **Dedicated policy module** |
| Training objective | Next-token classification | **Flow Matching** | **Flow Matching + frequency loss** |
| Action chunk | X | **H=50** | **H=8** |
| VLM–policy relationship | Shared output space | Tightly coupled to the action expert | **Soft connection** |
| Key contribution | Transfer web knowledge to robot actions | Improve continuous, dexterous control | Systematically test VLA design choices |

What I find interesting about this shift is that **the VLM remains just as important, while the division of labor between the VLM and the motor policy gets clearer and clearer.**

RT-2 used the VLM’s language output mechanism directly for robot actions.

```text
Vision + Language
      ↓
     VLM
      ↓
Action Token
```

In π₀, an action expert appeared alongside the VLM.

```text
Vision + Language
      ↓
     VLM
      ↕
Action Expert
      ↓
Continuous Action Chunk
```

VLANeXt treats the interface between the VLM and policy module as an important design variable in its own right and uses a soft connection.

```text
Vision + Language + Proprioception
              ↓
             VLM
              ↕
       Learnable Queries
              ↕
          Policy Module
              ↓
   Continuous Action Chunk
```

I think I can sum up that progression in three sentences.

> **RT-2** — “We can represent actions like language.”

> **π₀** — “But continuous actions could use a different approach from language.”

> **VLANeXt** — “In that case, let’s test which design choices actually matter, one by one.”

# Wrapping Up

What impressed me most about revisiting RT-2 was the simplicity of the idea.

The authors took something as complex as robot control and **turned it into a next-token prediction problem for a VLM by converting actions into tokens.** That simple formulation brought the semantic knowledge and reasoning abilities of an internet-scale VLM directly into low-level robot control.

But as VLAs expanded into more precise, dexterous manipulation, researchers started rethinking the assumption that **Action is Language.**

π₀ separates language representations from continuous motor control with an action expert and flow matching, then uses action chunking to model high-frequency trajectories. VLANeXt goes a step further, testing these designs one by one in controlled experiments and studying how best to connect the VLM and the policy.

Here’s a simplified picture of how VLAs have evolved.

$$
\boxed{
\text{RT-2: Connect semantic knowledge to action tokens}
}
$$

$$
\downarrow
$$

$$
\boxed{
\pi_0: Semantic Representation + Continuous Action Expert
}
$$

$$
\downarrow
$$

$$
\boxed{
\text{VLANeXt: Systematically design the VLM-policy interface and action model}
}
$$

To me, **RT-2 opened up the VLA problem itself.** π₀ and VLANeXt have gone deeper into **how to combine language understanding and motor control** within that framework.

When I read other VLA papers from now on, I’ll be looking beyond backbone size and asking a few questions.

- How do the VLM and policy connect?
- Where does proprioception come in?
- Are the actions discrete or continuous?
- Does the model generate one action at a time or a whole chunk?
- Is the objective classification, regression, diffusion, or flow matching?

I think looking at those points will make the differences between models much easier to see.

# Reference

1. Brohan, A. et al., **RT-2: Vision-Language-Action Models Transfer Web Knowledge to Robotic Control**, 2023.
2. Black, K. et al., **π0: A Vision-Language-Action Flow Model for General Robot Control**, 2024.
3. Wu, X.-M. et al., **VLANeXt: Recipes for Building Strong VLA Models**, 2026.
