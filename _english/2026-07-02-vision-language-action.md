---
layout: post
title: "What Is a Vision-Language-Action Model (VLA)?"
lang: en
date:   2026-07-02T15:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "How do vision-language-action models turn images and instructions into robot movements? I follow the development of VLA models and their uses."
categories:
  - 인공지능-분야-공부
  - 논문-리뷰
cover:  "/assets/post/vla.png"
translation_key: "2026-07-02"
permalink: /en/posts/vision-language-action/
---

Today I’d like to talk about **Vision-Language-Action (VLA)** models. If you’ve been studying robotics lately, I’m sure you’ve been seeing this term all the time, right alongside VLM (Vision-Language Model)!! Simply put, a VLA is a **model that sees (Vision), understands instructions (Language), and generates actual behavior (Action).**

I’ll be using Sapkota, Ranjan, et al.’s paper **“Vision-Language-Action (VLA) Models: Concepts, Progress, Applications and Challenges”** as my guide for this post. It’s a survey of over 80 VLA models published in the past three years, which makes it a great starting point if you’re new to VLAs and want to get a sense of the field.

There’s a lot in this paper, so I’ll focus on what I found most important and leave the model-by-model walkthrough for another time. We’ll look at **what VLAs are, how they’ve evolved, how they learn, their architectures, their limitations, and where the field is headed.** 😄

# Introduction

Let’s start with why VLAs came about.

Before VLAs, **vision, language, and action largely developed independently** in AI.

- A vision model can detect or classify objects in an image.

- A language model can understand and generate text.

- An action model can move a robot and carry out a specific action.

Each field made tremendous progress on its own. The hard part was **getting all three to work together naturally in a single system.**

For example, a vision model can see an apple and recognize it as an “apple.” A language model can understand the sentence “Pick up the apple.” A robot control system can move a gripper in a predefined way.

Now think about how a person actually does this.

**See the apple → Understand the instruction → Figure out where the apple is → Move your arm → Grasp the apple**

Getting a single, flexible system to do all of that is a whole different problem.

<div align="center">
	<img src="/assets/post/vla2.png" alt="Evolution from isolated modalities to unified VLA models">
	<p><em>[Figure 1] From vision, language, and action to VLAs</em></p>
</div>

Figure 1 illustrates this really well. In traditional systems, the vision, language, and action models each did their own job, with separate pipelines to connect them.

This setup can work well in a particular environment but easily fall apart when it encounters a new object, instruction, or setting. Robot control in particular has relied heavily on hand-crafted policies or reinforcement learning, making it difficult to **generalize beyond the situations a system was trained or designed for.**

The arrival of vision-language models (VLMs) brought major advances in understanding images and language together. But at heart, a VLM is still a **model that sees and understands.** There was still a gap between that understanding and directly moving a real robot’s joints or gripper.

VLAs emerged to close this gap.

According to the paper, the concept of a VLA took shape around 2021–2022. Work like Google DeepMind’s **RT-2 (Robotic Transformer 2)** then got the field moving in earnest.

If I had to sum it up in one sentence, I’d put it like this.

> **A VLM sees and speaks. A VLA sees, understands, and acts.**

# Concepts of VLA Models

So what exactly is a VLA?

## Defining a VLA

The paper defines a VLA as an **intelligent system that processes visual inputs, interprets natural language instructions, and generates representations of actions that real robot hardware can execute.**

<div align="center">
	<img src="/assets/post/vla.png" alt="Foundational Concept of VLA Models">
	<p><em>[Figure 2] Foundational Concept of VLA Models</em></p>
</div>

Figure 2 uses an apple-picking robot to illustrate the key steps in a VLA.

1. **Multimodal integration** lets the model process multiple sources of information, including images and language, together.

2. **Tokenization and representation** convert the inputs, robot state, and actions into a form the model can process.

3. **Learning paradigms** combine data from the web with robot action data for training.

4. **Adaptive control and real-time execution** let the robot act in the real world and adjust based on feedback.

One important point here is that there’s more to a VLA than stringing together an image understanding model, a language model, and a robot control algorithm.

The central idea in modern VLA research is to **handle vision, language, and action together in a shared representation space or a tightly coupled architecture.**

Say we give the robot the instruction “Pick up the red apple.”

Find the apples in the camera feed
→ Figure out which of the apples is red
→ Interpret the instruction “pick up”
→ Check the current pose of the robot arm
→ Generate a path to the apple
→ Generate the action that closes the gripper

This whole sequence is the problem VLAs are trying to solve.

## How VLAs Have Evolved

The paper divides the development of VLAs from 2022 to 2025 into three broad stages.

<div align="center">
	<img src="/assets/post/vla3.png" alt="Timeline of VLA Models">
	<p><em>[Figure 3] How VLA models have evolved</em></p>
</div>

### 1. Foundational Integration (2022-2023)

Early on, **connecting vision-language representations to robot policies** was a major research question in itself.

We saw models like CLIPort, Gato, RT-1, and VIMA, followed by RT-2, VoxPoser, Diffusion Policy, and others.

The big question at the time was, “How can we translate the knowledge of a model that understands images and language into real robot actions?”

### 2. Specialization and Embodied Reasoning (2024)

In 2024, research moved beyond integration to tackle problems real robots encounter, including **3D spatial understanding, memory efficiency, partial observability, and object-centric representations.**

Alongside “What should the robot do?”, more and more researchers began asking, **“How should it act in an actual three-dimensional space?”**

### 3. Generalization and Safety-Critical Deployment (2025)

More recently, **generalization and safety** have become really important.

Researchers are exploring cross-embodiment transfer, sim-to-real transfer, human-in-the-loop systems, and safety verification to help models work well with new robots, environments, and objects.

So VLAs started out by connecting vision-language representations with robot policies. Their scope has gradually expanded to include **3D spatial understanding → memory → safety → generalization → interaction with humans.**

## Multimodal Integration

A traditional robot system typically looks something like this.

```text
Perception Module → Planner → Controller
```

For example, the perception module outputs the label “apple” from a camera image. The planner generates a path for grasping the apple, and the controller executes the actual motor commands.

The upside is that we can design each module independently. The downside is that we have to define the interfaces between modules by hand, and the system struggles to adapt when something unexpected happens.

A VLA uses large pretrained encoders and Transformers to **interpret visual observations and language instructions in the same computational space.**

Suppose the instruction is “Pick the ripe apple.”

- The vision encoder picks up visual features such as the fruit, leaves, background, and the texture and shape of the apple.

- The language model embeds the meaning of “ripe apple” and the command “pick.”

- Multimodal fusion combines the two through cross-attention or joint tokenization.

- The action policy uses that combined information to generate actual actions.

What matters here is **semantic grounding.** Connecting the word “apple” to pixels is just the first step. The model has to link the language to the actual object it refers to in this situation and to what the robot can do with it (its affordances).

## Tokenization and Representation

Personally, I think this is one of the most important pieces to get your head around when studying VLAs.

A conventional VLM represents images and text as tokens. A VLA **adds the robot’s state and actions as tokens or other representations the model can process.**

<div align="center">
	<img src="/assets/post/vla4.png" alt="Tokenization in VLA Models">
	<p><em>[Figure 4] Prefix, state, and action tokens in a VLA</em></p>
</div>

### Prefix Token

Prefix tokens encode images or video of the environment along with a natural language instruction.

For example, imagine the robot receives this instruction.

> “Stack the green block on the red tray.”

The vision and language encoders process an image of the table and this instruction to produce prefix tokens.

In simple terms, they tell the robot **what’s going on and what it needs to do.**

### State Token

State tokens represent the robot’s own current state.

Here are some common examples of the information they can contain.

- Joint Position

- Gripper State

- Force-Torque Sensor

- End-Effector Pose

- Odometry

- LiDAR

- Proprioception

<div align="center">
	<img src="/assets/post/vla5.png" alt="State Tokens in real-world scenarios">
	<p><em>[Figure 5] The role of state tokens in real-world manipulation and navigation</em></p>
</div>

At the top of Figure 5, a robot arm has come close to a fragile object. By combining the camera feed and language input with state information like the current joint angles and end-effector position, the robot can assess the risk of a collision and adjust its path.

For a mobile robot, LiDAR and odometry readings can serve as state information.

Think of a state token as the answer to the robot’s question, **“What state is my body in right now?”**

### Action Token

Finally, we have action tokens.

An action token represents the next action the robot will take. It can be a low-level control signal like a joint angle update, torque, or wheel velocity, or a high-level action primitive like “grasp,” “move,” or “rotate.”

<div align="center">
	<img src="/assets/post/vla6.png" alt="How VLAs encode the world">
	<p><em>[Figure 6] A VLA pipeline that translates vision, language, and state into action</em></p>
</div>

Here’s where things get really interesting.

An LLM looks at the words so far and predicts the next word, building up a sentence one word at a time, right? In much the same way, a VLA can **look at the preceding vision, language, and state information along with previous actions and predict the next action.**

For an apple-picking task, for example, we might get something like this.

```text
Move arm toward apple → Rotate wrist → Bring gripper closer → Close gripper → Lift apple
```

That’s a generated sequence of actions.

From the Transformer’s point of view, **what used to be sentence generation has become motion generation.**

> The sentence itself is the motion!!

This idea is really important for understanding VLAs like RT-2.

## Learning Paradigms

So what do these models learn from?

Broadly speaking, training a VLA takes two kinds of data.

<div align="center">
	<img src="/assets/post/vla7.png" alt="Learning Paradigms for VLA Models">
	<p><em>[Figure 7] Training data and co-fine-tuning for VLAs</em></p>
</div>

### 1. Web-Scale Vision-Language Data

First, we have vision-language data at the scale of the internet.

- Image-Caption Pair

- Visual Question Answering(VQA)

- Instruction-Following Data

- Video-Text Data

These data give the model **semantic knowledge about the world (semantic priors)** for concepts like “cup,” “apple,” “door,” “pick up,” “left,” and “on top of.”

This also includes aligning images and text in a shared embedding space, as CLIP does.

### 2. Robot Trajectory Data

But the internet alone won’t teach a robot how to move.

That’s why we need robot trajectory data collected from real robots or simulators.

Along with camera footage, a trajectory can include joint states, end-effector poses, gripper states, action commands, and so on.

These data answer the question, **“Given this scene and this instruction, how should I actually move?”**

The paper gives RoboNet, BridgeData, and RT-X as examples of robot datasets. It explains that demonstrations can be collected through teleoperation, kinesthetic teaching, scripted policies, and other methods.

Training methods include supervised learning, behavior cloning, imitation learning, and reinforcement learning.

A common approach these days looks like this.

```text
Vision-Language Pretraining → Robot Demonstration Fine-tuning
```

This is a form of multi-stage training.

The paper also describes how RT-2 learned from web-scale multimodal data and robot demonstrations together, gaining the ability to generalize to new objects and instructions zero-shot.

The simplest way to think about it is that **the model learns about the world from the web and learns to act from robot data.**

## Adaptive Control and Real-Time Execution

Another important goal of VLAs is **real-time adaptive control.**

Traditional approaches often plan a path once and follow it all the way through. But the real world keeps changing.

Someone might suddenly walk by, an apple might sway in the wind, the lighting might change, or an object might disappear behind something else.

A VLA can keep taking in new camera and sensor data during execution, updating its state and adjusting its actions as it goes.

So imagine the robot starts with this goal.

> “Plan what to do.”

What we really want from a VLA is closer to this.

> **“As I act, look again at what’s changed around me and keep revising my plan.”**

That’s the idea behind adaptive control.

# Progress in VLA Models

Now let’s look at where VLA research has been heading lately.

The paper traces the rise of VLAs back to the success of Transformer-based LLMs and VLMs. LLMs showed strong semantic reasoning skills, and models like GPT-4 started processing images and text together. Extending these foundation models into real-world robotics was a natural next step.

Large collections of robot demonstrations like the one behind RT-1 also gave researchers the data they needed to train jointly on vision, language, and action.

Out of this came RT-2, a classic VLA architecture that treats robot control as **autoregressive sequence prediction.** Open-source generalist robot policies like Octo also emerged.

## Architectural Innovation

The paper groups recent advances in VLA architecture into a few broad directions.

### Early Fusion Models

As the name suggests, early fusion **combines vision and language information early on.**

One example in the paper is EF-VLA. It uses CLIP’s frozen encoders to extract image and text features, then fuses the two representations before predicting actions.

The idea is to preserve the vision-language alignment CLIP has already learned and train only the robot action component. The goal is to reduce overfitting and improve generalization.

### Dual-System Architecture

The second approach is a **dual-system architecture**, like NVIDIA’s GR00T N1.

Inspired by how people think, it divides the work between two systems.

- **System 1** handles fast reactions and low-level control.

- **System 2** handles slower, more complex reasoning and high-level planning.

Suppose the instruction is “Clear the table.” System 2 might come up with this sequence.

```text
Put away the cups → Move the plates → Throw out the trash
```

It breaks one big job down into smaller subtasks.

System 1 handles the fast control needed to adjust the end-effector position, grasp objects, and avoid collisions.

Personally, I think this is a really natural direction for robotics. Real robots need complex reasoning and, at the same time, fast control on the order of a few to a few tens of milliseconds.

### Self-Correcting Framework

The third approach is an **architecture that detects and corrects its own failures.**

Architectures like SC-VLA normally use a fast inference path. If they detect a problem like a failed grasp or a collision, they activate a slower correction path.

The correction path reasons through what went wrong and generates a new action.

When we reach for a cup and miss, we don’t just repeat the same motion forever. We take another look, ask ourselves “Was my hand in the wrong place?” or “Was something blocking my view of the cup?”, and change what we do. VLAs are starting to develop this kind of **failure recovery** ability too.

### The VLA Design Space

When you start studying VLAs, it’s easy to get lost in how different the architectures are from one model to the next. The paper organizes them along a few axes.

#### End-to-End vs. Modular

An **end-to-end** approach learns everything from input to action in a single integrated model. It has a simple structure and allows you to optimize the whole system together, but it can be hard to pinpoint where something went wrong.

A **modular** architecture separates perception, reasoning, planning, control, and so on. Individual modules are easier to swap out or analyze, though you have to design the interfaces between them.

#### Hierarchical vs. Flat

A **flat policy** is a single policy that generates actions directly.

A **hierarchical policy** splits the work between a high-level planner and a low-level controller to handle long tasks.

For example, the high-level planner can break “Clean up the kitchen” down into several steps, and the low-level controller can handle the actual movements at each step.

#### Low-Level Policy vs. High-Level Planner

Low-level policies excel at precise physical control of things like joints, torques, and end-effector trajectories.

High-level planners are good at handling long-term goals, generating subgoals, and reasoning.

Recent VLA research is exploring **how to balance end-to-end integration, modularity, hierarchy, and real-time control**. We’ve yet to see a single architecture emerge as the clear answer.

## Training and Efficiency

For VLAs to work on real robots, training cost and inference speed matter just as much as model performance.

### Data-Efficient Learning

Collecting robot data is much harder than gathering images or text from the web. You have to physically move a robot to get the data, which makes it very expensive.

That’s why researchers are exploring approaches like these.

- **Co-fine-tuning** uses vision-language data and robot trajectory data together.

- **Synthetic data generation** uses simulators to fill in scenarios missing from the data.

- **Self-supervised pretraining** first learns representations from large amounts of unlabeled data.

- **Sim-to-real transfer** takes a policy learned in simulation and applies it to a real robot.

The paper also describes using UniSim to synthesize rare edge cases such as occlusions and dynamic lighting.

### Parameter-Efficient Adaptation

A well-known example is **LoRA (Low-Rank Adaptation).**

You can adapt a huge VLA to a new domain or robot by training just a small adapter while leaving the rest of the parameters alone.

When you consider how much the hardware and sensors vary from one robot to another, this becomes really important. Retraining billions of parameters from scratch every time you switch robots would be a huge burden in practice.

### Inference Acceleration

Real robots have to move in real time, so inference speed matters a great deal.

The paper covers **compressed action tokenization** methods like FAST, along with parallel decoding, action chunking, quantization, pruning, and hardware-aware optimization.

For example, a standard autoregressive approach generates actions one at a time, so latency adds up as sequences get longer. Action chunking groups several steps into one chunk and generates them together, reducing the number of inference calls.

For a VLA, **generating actions quickly is just as important as generating them accurately.**

# Applications of VLA Models

VLAs are finding their way into a wide range of areas in robotics.

## Humanoid Robotics

Humanoid robots are a natural application for VLAs because they have to move much like humans do in the same kinds of environments we live in.

They need to make sense of their surroundings through cameras, interpret human instructions in natural language, and act using both arms or their whole body.

They also need long-horizon task planning and fast whole-body control at the same time. That’s a good fit for the hierarchical or dual-system architectures we discussed earlier.

## Autonomous Vehicle

Autonomous driving also requires interpreting camera feeds and other sensor data, understanding the situation, and generating actions.

Beyond lane detection, there’s potential for VLAs to connect language and semantic judgments like “There’s construction ahead, so take a slow detour” to actual driving behavior.

## Industrial Robotics

In industrial robotics, possible applications include assembly, inspection, and collaborative work.

Conventional industrial robots excel at repetitive tasks in fixed settings, but they often need reprogramming when the object they work on or the process itself changes.

Researchers are looking at how VLAs can combine natural language instructions with visual information to adapt more flexibly to new tasks.

## Healthcare and Medical Robotics

The paper describes medical robotics as a **high-stakes domain.**

In medicine, a high success rate alone won’t cut it. Even tiny positioning errors can matter, and safety, reliability, and explainability are critical.

The strong semantic reasoning of VLAs is appealing here, but there are still challenges around **submillimeter precision, safety assurance, and real-time control.**

## Precision Agriculture

Agricultural applications include harvesting fruit, monitoring crops, detecting anomalies, and selective spraying.

Consider the instruction “Pick only the ripe apples.” Object detection gets you only so far. The robot needs to assess each apple’s ripeness, avoid obstacles, plan a path for its arm, and grasp the fruit with the right amount of force.

I think the paper keeps coming back to apple picking because it’s such an intuitive example of how all these problems come together. 🍎

## Interactive AR Navigation

One application I found particularly interesting in the paper was AR navigation.

<div align="center">
	<img src="/assets/post/vla9.png" alt="Interactive AR Navigation with VLA">
	<p><em>[Figure 9] Interactive AR Navigation with VLA</em></p>
</div>

The idea is to process a continuous video stream from smart glasses or a smartphone alongside a natural language query, then overlay directions on the scene the user is actually looking at.

Imagine you’re at an airport and you ask,

> “How do I get to Gate 22 without taking the stairs?”

The system uses the camera to figure out where you are and what facilities are nearby. It then shows you a route that meets your needs, right in your field of view.

Here too, we have a combination of **Vision + Language + Action/Navigation.**

# Challenges and Limitations of VLA Models

At this point, it might sound like VLAs are going to solve every problem in robotics. In reality, there’s still a lot to figure out.

The paper devotes quite a bit of space to these limitations.

## Real-Time Inference

The first issue is **inference speed.**

A VLA feeds a huge amount of information into a Transformer, including images, language, and robot state. An autoregressive model also has to generate its actions sequentially.

The paper points out that in complex scenarios some VLA systems can be limited to **control frequencies of around 3–5 Hz.**

That might work for a slow-paced interaction with a person, but it may fall short when catching a fast-moving object or keeping a humanoid balanced.

In areas like medical robotics, where precision matters so much, there’s also the risk of losing accuracy when simplifying the model for speed.

Think of it this way.

> **Thinking carefully takes time. When you have to move fast, it’s hard to think things through.**

That’s the trade-off.

## Multimodal Action Representation

The second issue is how to represent actions.

Discretize actions into tokens too coarsely and precise control becomes difficult. A fully continuous distribution can bring problems of its own, like training instability or mode collapse.

A diffusion policy is good at representing complex, diverse action distributions, but sampling can slow down inference.

The key is to **balance precision, expressiveness, and speed.**

## Safety Assurance in Open Worlds

The real world is a lot messier than training data.

Someone could suddenly step in front of the robot, an object could move, or a sensor could give a bad reading.

Many robot systems today rely on hard-coded thresholds for force, torque, speed, and so on as safeguards. In an open world, it’s hard to define every dangerous situation in advance.

As VLAs gain more autonomy, one question becomes especially important. **How do we get the robot to stop safely when the model gets it wrong?**

## Dataset Bias and Grounding

Many VLAs have a vision-language backbone trained on large datasets collected from the web.

They can inherit the biases in those datasets.

The paper gives the example of associating the word “doctor” too strongly with men.

Even if a model knows each word well, it can struggle with combinations it rarely saw during training. The paper uses the unusual pairing **“yellow horse”** as an example.

Knowing “yellow” and “horse” individually doesn’t guarantee that the model will always ground “yellow horse” correctly.

## Generalization to Unseen Tasks

A generalist robot is one of the big goals of VLA research. For now, performance can drop on tasks that differ substantially from the training setting.

The paper cites cases where performance **dropped by as much as 40%** on new tasks or under distribution shift.

The model may have overfit to a particular training distribution or seen too little variety in task representations.

This is particularly tricky in robotics, where even small changes to the camera position, lighting, shape of an object, or design of a robot arm can shift the input distribution.

## System Complexity and Computational Demands

A VLA can include a vision encoder, language model, multimodal fusion module, memory, planner, action decoder, controller, and more.

As the model grows, so do the training and inference costs.

Building a demo that runs on a server GPU and fitting that model onto a battery-powered robot are two very different problems.

That’s why research on parameter efficiency, quantization, pruning, and edge deployment matters.

## Robustness and Ethics

Finally, deploying these systems in real-world services means addressing privacy, bias, accountability, and human oversight along with robustness.

A mistake in a sentence is one thing. A robot **takes physical actions**, so the consequences of safety failures can be much more direct than with an LLM or VLM.

# Discussion

The paper suggests several ways to tackle the issues we’ve just discussed.

<div align="center">
	<img src="/assets/post/vla10.png" alt="Future Roadmap for VLA Models">
	<p><em>[Figure 10] Future roadmap for VLAs</em></p>
</div>

For real-time inference, the authors suggest ways to make models lighter, including pruning, quantization, LoRA, early exits, and efficient tokenization.

They highlight **hybrid policy architectures** as a promising direction for action generation and safety. For example, an autoregressive VLA can handle high-level planning while a diffusion policy or conventional controller takes care of precise low-level motion.

Meta-learning, transfer learning, domain randomization, and sim-to-real transfer can help address dataset bias and generalization.

There’s one point here that I think is particularly important.

**As VLAs advance, there’s still a place for classical robot control theory.**

The paper notes that VLA-based planners excel at flexible, language-conditioned decision-making. For now, their trajectory accuracy and control stability may fall short of traditional methods like model predictive control (MPC) or sampling-based motion planning.

So looking ahead, I can imagine a system like this.

```text
VLA: semantic understanding + reasoning + high-level planning
        ↓
Classical/learned controller: precise, stable low-level control
```

I think this kind of **hybrid architecture** is going to be very important.

# Future Roadmap

The paper closes with a look at where VLAs might go next.

## Foundation Model as a "Cortex"

Many VLAs today connect a VLM backbone to a task-specific policy head.

The authors suggest that a large multimodal foundation model trained on interactions, affordances, and dynamics alongside images, video, and text could eventually serve as the robot’s **“cortex.”**

Think about what a robot needs to know beyond “This object is a cup.”

- You can pick it up.

- It can break.

- There could be liquid inside.

- Tilt it and the liquid might spill.

The model needs to represent this kind of physical common sense too.

## Agentic Self-Supervised Lifelong Learning

A robot keeps gathering experience in the real world long after its initial training is over.

Continual or lifelong learning, where the robot learns on its own from failures and new surroundings, will become important.

But learning the wrong lesson from experience can be dangerous on a real robot. Continual learning needs to be **safe and auditable.**

## Hierarchical Neuro-Symbolic Planning

This direction combines the flexibility of deep learning with the interpretability of symbolic planning.

Breaking a long task down into explicit subgoals and explaining the reasoning behind each step could make VLAs more interpretable and safer.

## World Model for Physical and Causal Reasoning

If a robot can ask “What would happen if I did this?” and predict the outcome before acting, it can plan much more safely.

A world model makes physical and causal reasoning possible by predicting internally how the environment will change.

## Efficiency and Scalability

Even the best model is hard to use if it can’t run in real time on an actual robot.

Parameter-efficient backbones, early exits, compact action tokenization, on-device caching, and hardware-aware compilation all matter here.

## Cross-Embodiment Transfer

Robot data today depends heavily on the robot’s physical form, or morphology.

Imagine being able to take a policy trained on a 7-DoF arm and use it as is on a different arm or even a humanoid. We could get much more out of the same data.

That’s why **morphology-agnostic skills**, which don’t depend on a particular robot’s shape, and cross-embodiment transfer are important research directions.

## Evaluation Beyond Task Success

So far, one of the biggest questions in robotics research has been “What’s the task success rate?”

But success alone is a pretty limited way to judge a real robot.

Going forward, we’ll need to evaluate factors like these as well.

- Safety

- Energy Consumption

- Failure Recovery

- Latency

- Human Intervention

- Robustness

Alongside **whether the robot succeeded**, we need to ask **how safely and efficiently it did so.**

## Safety, Ethics and Human-Centered Alignment

Finally, if VLAs are going to move through real spaces alongside people, safety and ethics need to be part of the design from the start.

We need systems that can refuse an action or ask a person for clarification in dangerous situations, log how they made decisions, and check for privacy issues and bias.

# Conclusion

In this post, we’ve used a survey paper to get an overview of VLAs.

To put it as simply as possible, here’s what a VLA does.

```text
Vision → See the world
Language → Understand the instruction and the situation
Action → Generate a physical action
```

That’s the basic idea.

When we look under the hood, though, there’s more to it than joining three models together. A VLA connects vision, language, robot state, and action in a shared representation space and extends the Transformer’s sequence modeling ability to generating physical movements.

I find **action tokens** the most intuitive way to understand a VLA. Just as an LLM generates a sentence one token at a time, a VLA generates robot actions one step at a time. The Transformer has gone from generating words to generating actions too.

There’s still a lot to solve, though. Real-time inference, precise low-level control, safety, dataset bias, generalization, and compute costs are all major issues on real robots.

I think one especially important path forward, alongside ever larger end-to-end models, will be finding the right combination of **VLM/VLA semantic reasoning + world models + hierarchical planners + stable conventional controllers.**

Foundation models, humanoids, and VLAs are all moving incredibly fast in robotics these days. Now that we’ve looked at the big picture, I think it’d be fun to dig into actual VLA models like OpenVLA, RT-2, π₀, and GR00T one by one next time. 😁😁

---
