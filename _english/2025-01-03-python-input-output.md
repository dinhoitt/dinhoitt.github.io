---
layout: post
lang: en
title: "Input and Output in Python"
date:   2025-01-03T20:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "I go over Python input and output with examples of splitting, converting and formatting values, then solve a multiplication problem."
categories:
  - Python
cover:  "/assets/post/python.png"
translation_key: '2025-01-03'
permalink: /en/posts/python-input-output/
---

It’s been a while! Between finals and everything that came up after the semester ended, I’ve been neglecting the blog a bit. It really isn’t easy to keep writing while you’re in school.
Consistency is what counts, though. Now that I’ve graduated, I’m going to try to keep it up 😎

Today’s post will be a quick look at the basics of Python. Let’s go over input and output functions with a few examples.

Python’s built-in `input()` function reads input from the user. By default, it returns a string (`str`). You can chain all sorts of methods onto `input()` to process that string. Here are a few common ones and how to use them.

1. __strip()__

    Removes whitespace (spaces, tabs, line breaks, etc.) from both ends of the input.

    ```Python
    # Example 1

    data = input().strip()

    """
    If you enter " hello ", data becomes "hello".
    """
    ```

2. __split()__

    Splits the input string on whitespace or a delimiter you specify and returns a list.

    ```Python
    # Example 2

    data = input().split()

    """
    If you enter "1 2 3", data becomes ['1', '2', '3']. The brackets indicate a list.
    """
    ```

3. __int()/float()__

    Here’s how to convert a string to an integer or a floating-point number.

    ```Python
    # Example 3

    a = int(input())
    b = float(input())

    """
    If you enter "25", a becomes 25 (an integer).
    If you enter "3.14", b becomes 3.14 (a float).
    """
    ```

4. __join__

    Combines several input values into one string using a delimiter of your choice.

    ```Python
    # Example 4

    data = "-".join(input().split())

    """
    If you enter "hello world", data becomes "hello-world".
    """
    ```

5. __replace(old, new)__

    Replaces a particular substring in the input with another one.

    ```Python
    # Example 5

    data = input().replace(" ", "_")

    """
    If you enter "hello world", data becomes "hello_world".
    """
    ```

6. __upper()/lower()__

    Converts the input to uppercase or lowercase.

    ```Python
    # Example 6

    upper_data = input().upper()  # Convert to uppercase
    lower_data = input().lower()  # Convert to lowercase

    """
    If you enter "Hello" both times, upper_data becomes "HELLO" and lower_data becomes "hello".
    """
    ```

7. __count(substring)__

    Counts how many times a substring appears in the input.

    ```Python
    # Example 7

    count = input().count("a")

    """
    If you enter "banana", count becomes 3.
    """
    ```

8. __map(function, iterable)__

    The first argument is the function you want to apply. The second is an iterable, such as a list, tuple, string, or range. You can also pass in several sequences to supply multiple arguments to the function.

    ```Python
    # Example 8

    a, b = map(int, input().split())

    """
    If you enter "2 3", a and b become the integers 2 and 3, respectively.
    """

    numbers = [1, 2, 3, 4, 5]
    squared = list(map(lambda x: x**2, numbers))
    print(squared)  # [1, 4, 9, 16, 25]
    ```

I’ll wrap up today’s post with a problem from Baekjoon and my solution.

# Problem

Here’s how we multiply two three-digit numbers.


Given the three-digit positive integers at (1) and (2), write a program that finds the values at (3), (4), (5), and (6).


$$
\begin{array}{r}
\phantom{+} 472 \quad \text{...(1)} \\
\times\phantom{+} 385 \quad \text{...(2)} \\
\hline
\phantom{+} 2360 \quad \text{...(3)} \\
+ 3776\phantom{0} \quad \text{...(4)} \\
+ 1416\phantom{00} \quad \text{...(5)} \\
\hline
181720 \quad \text{...(6)} \\
\end{array}
$$

# Input

The first line contains the three-digit positive integer at (1). The second line contains the one at (2).

# Output

Print the values at (3), (4), (5), and (6), in that order, one per line.

# Sample Input 1

```
472
385
```

# Sample Output 1

```
2360
3776
1416
181720
```

```Python
# Solution
a = int(input())
b = input()

re2 = a * int(b[2])
re1 = a * int(b[1])
re0 = a * int(b[0])

res = a * int(b)

print(re2)
print(re1)
print(re0)
print(res)
```
