---
layout: post
lang: en
title: "Data Structures in Python — Linked Lists"
date:   2024-06-24T14:22:00+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "I work through how nodes, links and a dummy head make insertion, deletion and search work in a Python linked list."
categories:
  - 자료 구조
cover:  "/assets/post/리스트.png"
translation_key: '2024-06-24'
permalink: /en/posts/linked-lists/
---

A whole semester has flown by already. My first-semester senior capstone project wrapped up smoothly, and now that classes are over, it’s suddenly the sort of weather where just standing in the sun makes you break a sweat. At least I can post more often during the break!! Today we’re picking up where we left off last time (a whole two months ago...) with linked lists. (I typed the code out from the textbook by hand, so there might be typos, haha.)

1. Linked lists

    __How a linked list object is structured__

    A linked list uses <span style="color:red">dynamic allocation</span>. Each time we add an element, we allocate space for it. This helps avoid wasting space. Here’s what the structure looks like.

    <img src="/assets/post/연결리스트객체구조1.png">

    Two things you’ll see in a linked list are `__head` and `__numItems`. The first is a reference to the first node, and the second is the total number of elements in the list. Basically, think of the head as pointing you to the next item.

    To understand a linked list, you also need to know what a node is. The links between nodes are what distinguish this structure from a plain array list. Take insertion, for example. Remember how we had to shift the elements of an array list one position at a time? In a linked list, once we’ve found the right spot, we just change the links between nodes. That’s much more efficient. It’ll make more sense once we see how the objects fit together and how the operations work.

    <img src="/assets/post/연결리스트객체구조2.png">

    __Linked list operations__

    Let’s focus on inserting and deleting elements, getting the element at index i, and finding the index of x.

    - Inserting elements

    (1) Inserting an element

    <img src="/assets/post/연결리스트원소삽입1.png">

    Suppose we want to insert a new element in the linked list above. As the next picture shows, all we have to do is change the links between nodes.

    <img src="/assets/post/연결리스트원소삽입2.png">

    What if we want to insert after the last element or before the first one instead of somewhere in the middle? Here’s how that works.

    (2) Inserting at the end

    <img src="/assets/post/연결리스트원소삽입3.png">

    (3) Inserting at the beginning

    <img src="/assets/post/연결리스트원소삽입4.png">

    Here’s how we can implement (1), (2), and (3) in code.

    ```python
    def insert(i,x): # Insert x at index i
        if i == 0: # Insert at the beginning
            newNode.item = x # New element
            newNode.next = __head # Point newNode.next to __head, the current first node
            __head = newNode # Update __head so newNode is now the first node
            __numItems += 1 # Increase the list size by one
        else: # Insert at a position other than the first
            newNode.item = x # New element
            newNode.next = prev.next # Point newNode.next to the node that prev used to point to
            prev.next = newNode # Make prev point to newNode
            __numItems += 1 # Increase the list size by one
    ```

    That’s how we do it without a dummy head. How does the process change if we use one?

    (4) Inserting with a dummy head

    A dummy head is a special node at the start of a linked list. It holds no actual data, but it simplifies the structure and makes a number of operations easier. It helps us keep the code consistent and reduces the number of special cases when we insert or delete nodes, _especially when we work with the first node_. Here are the benefits in a nutshell.

    * We can insert at the beginning or end of the list without special handling.
    * The code gets shorter, and operations involving the first node become simpler.

    This time, let’s start with the code.

    ```python
    def insert(i,x): # Using a dummy head
        newNode.item = x
        newNode.next = prev.next
        prev.next = newNode
        __numItems += 1
    ```

    At first glance, it looks exactly like our earlier insertion code with the special case for inserting at the beginning (i = 0) taken out. How does that work?

    <img src="/assets/post/연결리스트원소삽입5.png">

    The picture above shows what happens when we insert at the beginning with a dummy head.

    Since the dummy head can serve as prev even when we insert at the very beginning, we can use the same code we’d use at any other index i.

    - Deleting elements

    (1) Deleting an element

    <img src="/assets/post/연결리스트원소삭제1.png">

    (2) Deleting the last element

    <img src="/assets/post/연결리스트원소삭제2.png">

    It’s pretty simple. Set `prev.next` to `prev.next.next` and decrease the list size. That unlinks the element we want to remove.

    When we delete the last element, `prev.next.next` is simply `None`.

    (3) Deleting the first element

    <img src="/assets/post/연결리스트원소삭제3.png">

    Here’s the code for cases (1), (2), and (3).

    ```python
    if i == 0: # Delete the first element
        __head.next = __head.next.next # Set __head.next to __head.next.next
        __numItems -= 1 # Decrease the list size by one
    else:
        prev.next = prev.next.next # Set prev.next to prev.next.next
        __numItems -= 1 # Decrease the list size by one
    ```

    Once again, that’s without a dummy head. Can you guess what’ll happen if we have one?? If you understood how the dummy head worked for insertion, I think you’ll get deletion, too.

    (4) Deleting with a dummy head

    <img src="/assets/post/연결리스트원소삭제4.png">

    Just like with insertion, we can skip the special case for the first element. Here’s the code.

    ```python
    prev.next = prev.next.next # Set prev.next to prev.next.next
    __numItems -= 1 # Decrease the list size by one
    ```

    So, just as we saw for insertion, a dummy head lets us write the code without handling the first element separately.

    - Getting the element at index i with `get(i)`

    To understand `get(i)`, which returns the element at index i, we also need to look at `__getNode(i)`, which returns the node at that index. Let’s look at both functions first.

    ```python
    def get(i):
        if i >= 0 and i <= __numItems - 1: # Check that i is at least 0 and less than the list size
            return __getNode(i).item # If i is valid, find the corresponding node and return its item
        else:
            print(i, "is out of range.")

    def __getNode(i):
        curr = __head # curr is the current node. Start at the dummy head
        for index in range(i+1): # Loop from 0 through i, for a total of i+1 iterations
            curr = curr.next # Advance curr to the next node
        return curr # Return the node at index i
    ```

    The code is fairly straightforward on its own, but a diagram makes it even clearer. Let’s look at one.

    <img src="/assets/post/연결리스트원소알려주기1.png">

    For example, if you want the element at i = 3, call `get(3)`.

    If the index i is within the valid range, we call `__getNode(i)`. It starts by setting curr to the dummy head.

    <img src="/assets/post/연결리스트원소알려주기2.png">

    We update curr in a loop from 0 through i, so i+1 times in all. Then we return the item stored in curr (`__getNode(3).item` in this example). That’s the element at index i in the linked list. Since we’re looking for index 3, the result in the diagram is 40!!!

    - Finding the index of x with `index(x)`

    This time we’ll pass x to `index(x)` to find out where it sits in the list. Again, we’ll look at the code first and then walk through a diagram. My code might differ a little from the book.

    ```python
    def index(x):
        curr = __head # Start curr at the dummy head
        for index in range(__numItems): # Loop once for each item in the list
            curr = curr.next # Advance curr to the next node
            if curr.item == x: # Return the index if the current node contains x
                return index

        print("Value not found.") # Print a message if the loop finishes without finding x
        return -12345 # Return -12345 to indicate that x was not found
    ```

    <img src="/assets/post/연결리스트원소찾기1.png">

    Suppose we want to know where 35 is in the list. Let’s try `index(35)`.

    We update curr on each pass through the loop, checking for the value x.

    <img src="/assets/post/연결리스트원소찾기2.png">

    Once curr contains 35, we return its index. So `index(35) = 2`.

    What happens if we try `index(99)`?? The loop won’t find 99 anywhere in the list, so here’s what we’ll see.

    ```diff
    Value not found.
    -12345
    ```

    - Other operations

    Here are a few other functions. They’re simple enough that I’ll let the code speak for itself.

    ```python
    def isEmpty(): # Check whether the list is empty
        return __numItems == 0

    def size(): # Return the total number of elements
        return __numItems

    def clear(): # Clear the list
        newNode.next = None
        __head = newNode
        __numItems = 0
    ```

    __Implementing a linked list__

    We’ve looked at individual linked list functions. Now let’s put together an actual linked list in Python.

    - listNode.py

    ```python
    class ListNode:
        def __init__(self, newItem, nextNode: 'ListNode'): # Called when a new ListNode object is created
        self.item = newItem
        self.next = nextNode
    ```

    This class creates and links nodes. `newItem` is the data the node will hold, and `nextNode` is a reference to the next node. The type hint `'ListNode'` means an object of type ListNode. We put it in quotes because the class hasn’t finished being defined at that point.

    The instance variable `self.item` holds the node’s data. We assign `newItem` to it.

    The instance variable `self.next` holds a reference to the next node. We assign `nextNode` to it.

    - linkedListBasic.py

    ```python
    from DS.list.listNode import ListNode

    class LinkedListBasic:
        def __init__(self):
            self.__head = ListNode(‘dummy’, None)
            self.__numItems = 0

        def insert(self, i, newItem): …
        …
        def __getNode(self, i:int)->ListNode: …
        def printList(self): …
    ```

    I’ve gone on about the methods enough already, so I’ll skip their bodies here. You can find the full code in the textbook.

    The instance variable `self.__head` holds a reference to the first node of the linked list.

    We use `ListNode('dummy', None)` to create the dummy head node.

    The instance variable `self.__numItems` tracks how many items are in the list. We initialize it to 0 because the list starts out empty.

Finally, let’s compare linked lists with the array lists we covered last time (yes, a whole two months ago...).

__Array lists__

- Intuitive to use.
- Given an index, we can access the element immediately.
- Elements occupy contiguous memory, so insertion and deletion can require shifting elements.
- When we run out of capacity, we need a new array.
- Reallocating and shifting become more expensive as the array grows.

__Linked lists__

- Nodes can be stored in noncontiguous memory, so we need to manage the links.
- Given an index, we have to follow the links to get there.
- Inserting or deleting a node doesn’t require shifting elements.
- We allocate space dynamically as we add elements.
- There’s no fixed array capacity to overflow.

| Operation | Array list | Linked list |
|------------|-----------------------------|-----------------------------|
| insert(i) | Access Θ(1), insert O(n) | Access O(n), insert Θ(1) |
| pop(i) | Access Θ(1), delete O(n) | Access O(n), delete Θ(1) |
| remove(x) | Find O(n), delete O(n) | Find O(n), delete Θ(1) |
| get(i)     | Θ(1)                              | O(n)                             |

That’s it for linked lists. Next time I’ll be back with circular linked lists!! Thanks for reading 😊😊
