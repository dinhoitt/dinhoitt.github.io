---
layout: post
lang: en
title: "Measuring Hypernasality with Deep Learning, Part 1"
date:   2024-01-18T05:25:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "How can we tell whether speech sounds too nasal? I start with cleft palate, articulation and the four sound classes in a deep learning paper."
categories: "논문-리뷰"
cover:  "/assets/post_논문리뷰1.png"
translation_key: '2024-01-19'
permalink: /en/posts/deep-learning-hypernasality-1/
---

Before I get to the paper, I have to say I’m so excited and nervous to be writing my very first blog post!
I’m sure I’ll miss a few things, so please bear with me!!! Feedback is always welcome!!

The paper I read this time was Mathad, Vikram C., et al. “A deep learning algorithm for objective assessment of hypernasality in children with cleft palate.” *IEEE Transactions on Biomedical Engineering* 68.10 (2021), 2986–2996. It proposes a deep learning model for measuring hypernasality in people with a cleft palate.

As I was reading, I realized I needed some medical background and quite a bit of knowledge about pronunciation, too. So I’m going to split this review into two parts.

In Part 1, I’ll go over the medical and linguistic basics you’ll need to read the paper. In Part 2, we’ll dive into the model itself!! (Though I have a feeling I might not finish in two parts...)

# What’s a cleft palate (CP)?

In Korean you’ll hear the terms *gusunyeol* (cleft lip), *gugaeyeol* (cleft palate), and *gusungugaeyeol* (cleft lip and palate). A cleft lip and a cleft palate are slightly different, though I’ve seen them grouped together in English.

![Cleft lip and palate, Asan Medical Center](https://www.amc.seoul.kr/healthinfo/health/attach/img/30167/20111222092331_1_30167.jpg)
<figcaption>Image from Asan Medical Center</figcaption>

The palate separates the nasal cavity (the space inside your nose) from the oral cavity (the space inside your mouth).

(Random aside! If you took Korean grammar in high school, do you remember learning about palatalization??!!
Take the Korean word 굳이. You pronounce it “guji,” even though you might expect “gudi” from the spelling, right? That’s palatalization.)

To put it simply, with a cleft palate there’s an opening between the oral and nasal cavities where they should be separate. This can cause hypernasality, which means your voice sounds excessively nasal. It can affect pronunciation and make it difficult to communicate.

A cleft lip is easy to spot from the outside, but you can’t necessarily tell someone has a cleft inside their mouth just by looking at them. That’s where assessing the degree of hypernasality can help!!

# NC, OC, NV, OV?

Every language has consonants and vowels. So what on earth are the NC, OC, NV, and OV in the paper??? Here’s my quick breakdown!!

- Nasal consonants (NC). You produce these consonants with sound coming through your nose.
- Oral consonants (OC). The sound comes through your mouth.
- Nasal vowels (NV). When you say these vowels, sound comes through your nose.
- Oral vowels (OV). These are vowels you sound out through your mouth.

![The organs of speech](https://i.imgur.com/oKrqW5Y.jpg "Image from ratsgo.github.io")
<figcaption>Image from ratsgo.github.io</figcaption>

Does that make sense?? Here’s an easier way to tell. **Nasal sounds are hard to make when you pinch your nose shut.** Try saying the name of the popular Korean influencer 냥뇽녕냥 (“Nyangnyongnyeongnyang”) with your nose pinched. It’s *really* hard hahaha. **Oral sounds are easy to make with your nose pinched.** Try saying “축구를 하고 풋살해서 졸려” (*chukgureul hago putsalhaeseo jollyeo*, “I’m sleepy after playing soccer and futsal”). Much easier, right?

Now, what if you sound very nasal when you say a sentence like that one, with no nasal sounds in it??!! That’s hypernasality, and it can be a clue that someone has a cleft lip and palate or a problem with articulation!! (Articulation is how you position and move your speech organs to make sounds.)

![Nasometer](https://www.somnotec.net/wp-content/uploads/2014/01/jaredwithheadsetcloseup1.jpg "Image from Somnotec")
<figcaption>Image from Somnotec</figcaption>


One of the best-known ways to measure nasality when assessing speech problems is to use a Nasometer, like the one in the photo. But it takes quite a bit of time and money.

What I’m researching is how to save time and money with a deep learning model!! In Part 2, we’ll take a closer look at how the authors put the data together, preprocessed it, and built the AI model. Thanks for reading my first attempt at a blog post 😁

![image](https://news.kw.ac.kr/mascot/img/uni_02.png)
