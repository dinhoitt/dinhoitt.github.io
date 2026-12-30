---
layout: post
lang: en
title: "Measuring Information"
date:   2024-04-03T17:22:00+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "How much information does a message contain? I compare Hartley’s measure with Shannon’s approach using probability."
categories:
  - 정보이론
cover:  "/assets/post/shannon_measure.png"
translation_key: '2024-04-03'
permalink: /en/posts/measuring-information/
---

I’m back, a little over a month after my February 28 post... 😶😶 Between the start of the semester, writing my capstone proposal, giving presentations, and doing research, it’s been a little hectic. I’m only just getting around to posting again 😊😊

Today I thought we’d talk about information theory. It’s a course I’m taking right now, in the first semester of my senior year. It’s often a graduate course, but lately more universities have been offering it to fourth-year undergrads, including mine 😁😁 Information theory comes up in communications, signal processing, and even business. It’s also one of the more influential areas in electronic engineering, in the sense that papers in a lot of other journals build on it!! I’m currently an undergraduate researcher in a signal processing and deep learning lab. I keep running into these concepts in equations for loss functions, Kullback–Leibler (KL) divergence, and so on 😲😲 So I figured I’d start writing about information theory both to study and to review what I’ve learned. That was a long intro, haha. Let’s get started.

# Motivation

__What is information, and how do we measure the amount of information?__

Think about these two questions.

  - Is it over 30°C in Seoul right now?
  - Who was the first student to get to school today?

  The first question has just two possible answers, yes or no. The second has as many possible answers as there are students in the school. So the answer to the second question can give us more information than the answer to the first.

  => The number of possible answers r should be linked to "information"

Here’s another example.

  - Suppose you roll a fair die once, with each outcome in {1, 2, 3, 4, 5, 6} equally likely, and tell a friend what you got. You’ve just passed on a certain amount of information.
  - Now roll that die three times and tell your friend all three results. Naturally, you’ve passed on three times as much information as before.

  => "Information" should be additive in some sense.

  In the first example there are 6 possible outcomes, and in the second there are 216 ($$6^{3}$$). But we’ve already seen that the amount of information triples (it doesn’t go up by a factor of 36!!). So how do we account for both the number of possible outcomes and the *additivity* of information?

  __Use a logarithm!!__ The power rule does just what we need. $$\log_{b}{6^{3}} = 3\cdot \log_{b}{6}$$

That idea leads us to Hartley’s measure of information.

# Hartley’s information measure

  __Definition 1.1.__

  $$\tilde{I}(U) \triangleq \log_b r,$$

  Hartley’s measure captures the additive property nicely. If $$U_{1},U_{2},\ldots,U_{n}$$ are independent random messages, each with the same number of possible outcomes, then we get the following.

  $$\tilde{I}(U_{1},U_{2},...,U_{n}) = \log_{b}{r^{n}} = n\cdot log_{b}{r} = n\tilde{I}(U_{1})$$

  The base b simply sets the unit of information. It doesn’t change the underlying properties.

  - Common choices of b

    b = 2 -> bit
    b = e -> nat(natural logarithm)
    b = 10 → hartley (rarely used)

  Let’s try an example.

  - Suppose the world population is 7,716,600,000. How many bits would we need to distinguish everyone?

  <img src="/assets/post/hartely_ex.png">

  So we need 33 bits.

# Where Hartley’s measure falls short

  If we measure information just by counting possible outcomes, the smallest nonzero amount is 1 bit. But as we just saw, even 33 of those bits can distinguish over 7.7 billion possibilities. A bit is quite a lot of information!

  Let’s look at another example.

  <img src="/assets/post/hartely_error_ex.png">

  - Suppose we draw one ball from each hat. Let the colors of the balls be our messages $$U_{A}, U_{B}$$.
  - Hat A gives us two possibilities, white or black, so we have 1 bit.
  - Hat B also gives us two possibilities, white or black, so again we have 1 bit.

  _But if we draw a black ball from B, we kind of saw that coming. Black is much more likely, so the result tells us less than drawing a black ball from A. (Imagine the extreme case where all 100 balls are black. It’s a bit easier to see then.)_

  To measure information properly, we need to consider both the number of possibilities and __the probability of the event__.

And that brings us to Shannon’s measure of information!!

# Shannon's information measure

  __A proper measure of information needs to take into account the probabilities of the various possible events.__

  Before Shannon, communications researchers were interested in generating and transmitting deterministic sinusoidal signals. But if the receiver already knows exactly what signal the transmitter will send, there’s no new information in it. Wouldn’t it be simpler and more accurate for the receiver to generate it on the spot and skip the transmission altogether? That’s why Shannon argued that we should consider random messages when studying information.

  Let’s go back to those hats.

  <img src="/assets/post/hartely_error_ex.png">

  If we draw one ball from B, the probability of getting white is 1/4 (one of four equally likely outcomes).

  -> $$\log_{2}{4} = 2bits$$

  The probability of drawing black is 3/4 (three of four outcomes). To put that in Hartley’s “one out of so many possibilities” form, it’s <span style="color:red">one out of 4/3 possibilities</span>.

  -> $$\log_{2}{\frac{4}{3}} = 0.415 bits$$

  Now we can see that the amount of information differs depending on the color of the ball, __in other words, on the probability of the event__.

  To express the information in a single number, we can take an average weighted by each event’s probability.

  $$\frac{1}{4}\cdot \log_{2}{4} + \frac{3}{4}\cdot \log_{2}{\frac{4}{3}} = 0.811 bits$$

  <img src="/assets/post/shannon_measure.png">

## Wrapping up

Here’s what we covered today.

- Information is related to the number of possible outcomes.
- Information should be additive.
- To measure information properly, we need to consider both the number of possible outcomes and their probabilities.

Next time I’ll talk about entropy in information theory. Thanks for reading 😊😊
