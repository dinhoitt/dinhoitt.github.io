---
layout: post
lang: en
title: "Fixing Google Sign-In Error 10 in Flutter and Firebase"
date:   2024-01-23T14:03:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "Here’s how I tracked down Google Sign-In error 10 in a Flutter app and added the debug APK’s SHA-1 fingerprint to Firebase."
categories: "Flutter"
cover:  "/assets/post/flutter.jpg"
translation_key: '2024-01-23'
permalink: /en/posts/flutter-firebase-google-sign-in/
---

Let’s get this fixed once and for all!! `PlatformException (PlatformException(sign_in_failed, com.google.android.gms.common.api.ApiException: 10: , null, null))`

Ever run into this error developing in Flutter? It usually shows up when you’re using Firebase for Google Sign-In. Long story short, in my case the problem was the SHA-1 fingerprint.

Google turned up all kinds of solutions, but nothing I did worked 😭 So I tried a little bit of everything and finally found a fix that worked every time! A few people I work with had the same error and I managed to fix it for all of them 😁😁 I’ll walk you through it step by step. Let’s GO!!

1. Open the `build/app/outputs/apk/debug` folder!

    <img src="/assets/post/flt.jpg">

2. Launch Command Prompt (cmd) in that folder!

    <img src="/assets/post/fffff.png">

3. Run the following command!!

    ```cmd
    keytool -printcert -jarfile app-debug.apk
    ```

    If your file has a different name, substitute it for `app-debug.apk`!!

4. Copy the SHA-1 fingerprint when it appears, as shown in the screenshot!!!

    <img src="/assets/post/debug.png">

5. Go to the Firebase console, click **Add fingerprint**, paste it in, and you’re done!!!

<img src="/assets/post/sha.png">

Those five steps should take care of it!!! Hope this helps.

If you have any other questions, leave me a comment!!
