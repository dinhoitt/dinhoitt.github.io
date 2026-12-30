---
layout: post
lang: en
title: "RNNs with Python"
date:   2025-11-03T20:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "I work through recurrent neural networks, hidden states and a Python exercise that predicts the next character in a sequence."
categories:
  - Python
  - 딥러닝-기초
translation_key: '2025-11-03'
permalink: /en/posts/rnn-python/
---

Today I’m going to brush up on RNNs in Python. If you’re studying AI, you’re bound to come across them. I’ll use an assignment I did as an undergrad.

This was an assignment for the Applications of Artificial Intelligence course in the Department of Electrical Engineering at Kwangwoon University. If any of my juniors happen to find this post, keep it between us and get to work on that assignment.

# Understanding Recurrent Neural Networks (RNNs)

## 1. The core idea

A recurrent neural network (RNN) is a neural network designed to process sequential data.

Here’s the key idea.

> Remember what came before while processing the current input.

A conventional feedforward network treats inputs as independent.

An RNN takes their order and temporal relationships into account.

---

## 2. Why do we need RNNs?

Order matters for data like this.

- Sentences in natural language processing

- Speech signals

- Time series such as stock prices or sensor readings

Take these two sentences, for example.

“I am happy” and “I am not happy”

differ by just one word, “not,” but it completely changes the meaning.

That’s why we use RNNs when earlier information matters.

---

## 3. Basic RNN architecture

Here’s how an RNN is structured.

$$h_t = f(W_x x_t + W_h h_{t-1} + b)$$

$$y_t = W_y h_t$$

- $$x_t$$ is the current input.
- $$h_t$$ is the current hidden state.
- $$h_{t-1}$$ is the previous hidden state.
- $$y_t$$ is the output.
- $$f$$ is the activation function (tanh, ReLU, etc.).

---

## 4. How it works

An RNN repeats the same computation as we move forward in time.

### Step by step

1. Initialize the hidden state, usually to zero.

2. Process the first input $$x_1$$ → $$h_1$$.

3. Process the second input $$x_2$$ → $$h_2$$.

4. Keep passing the previous hidden state forward.

5. Repeat until the end of the sequence.

In other words, the hidden state acts as a kind of memory.

---

## 5. Unrolling

Internally, an RNN repeats the same structure along the time axis.

Laying out those steps in sequence is called “unrolling.” Here’s what it looks like.

$$h_1 \rightarrow h_2 \rightarrow h_3 \rightarrow \cdots \rightarrow h_T$$

Every step uses the same weights.

---

## 6. Key properties

### (1) Memory

The hidden state stores information from earlier steps so we can use it later.

---

### (2) Weight Sharing

We use the same weights at every time step.<br>
→ Fewer parameters

---

### (3) Sequence Modeling

RNNs can capture input order and temporal dependencies.

---

## 7. Limitations

### (1) Vanishing Gradient

As the sequence gets longer, gradients can shrink, making it hard for the model to retain information from early steps.

---

### (2) Long-term dependencies

It’s difficult to learn relationships between pieces of information that are far apart in the sequence.

---

### (3) Slow computation

Each step depends on the previous one, so it’s difficult to parallelize the computation.

---

## 8. Improved models

Researchers developed the following models to address some of the limitations of RNNs.

### LSTM (Long Short-Term Memory)

- Helps with long-term dependencies

- Uses input, forget, and output gates

---

### GRU (Gated Recurrent Unit)

- Simpler architecture than an LSTM

- Similar performance with faster training

---

## 9. Applications

- Natural language processing (translation, sentiment analysis)

- Speech recognition

- Time series forecasting

- Music generation

---

## 10. Summary

An RNN is a neural network that uses previous information in a sequence to make a prediction at the current step.

It has limitations with long sequences, though, which is why we also use LSTMs, GRUs, and Transformers.

### Exercise

### Let’s use the following starter code to train on a longer sentence

* Sample sentences

  + "if you want to build a ship, don't drum up people together to "

  + "collect wood and don't assign them tasks and work, but rather "

  + "teach them to long for the endless immensity of the sea."

* Training data sentence

  + Shape: (N, S, E)

* Hidden

  + Shape: (N, S, E *2)

* Output

  + Shape: (N, S, E)

```Python
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim

# for reproducibility
torch.manual_seed(100)

# Dictionary
sample_sentence_1 = "if you want to build a ship, don't drum up people together to "
sample_sentence_2 = "collect wood and don't assign them tasks and work, but rather "
sample_sentence_3 = "teach them to long for the endless immensity of the sea."
sample_sentence = sample_sentence_1 + sample_sentence_2 + sample_sentence_3
char_set = list(set(sample_sentence))
dic = {c: i for i, c in enumerate(char_set)}

# Parameters
dic_size = len(dic)
input_size = dic_size
hidden_size = dic_size * 2
output_size = dic_size
unit_sequence_length = 20

input_batch = []
target_batch = []

for i in range(0, len(sample_sentence) - unit_sequence_length):
    input_sequence = sample_sentence[i:i + unit_sequence_length]
    target_sequence = sample_sentence[i + 1:i + unit_sequence_length + 1]
    input_batch.append([dic[char] for char in input_sequence])
    target_batch.append([dic[char] for char in target_sequence])

# Check the sizes of input_batch and target_batch
print(f"Input Batch Size: {len(input_batch)} x {len(input_batch[0])}")
print(f"Target Batch Size: {len(target_batch)} x {len(target_batch[0])}")

batch_size = len(input_batch)
sequence_length = len(input_batch[0])  # unit_sequence_length
input_size = len(dic)

# Create one-hot encoded input
X = torch.zeros(batch_size, sequence_length, input_size)  # Initialize with zeros
for i, seq in enumerate(input_batch):
    for j, char_index in enumerate(seq):
        X[i, j, char_index] = 1  # Set the corresponding element to 1

# Convert target to LongTensor
Y = torch.LongTensor(target_batch)  # (batch_size, sequence_length)

# Train and Evaluate
rnn_types = ["RNN", "LSTM", "GRU"]
learning_rate = 0.05
training_epochs = 100
criterion = nn.CrossEntropyLoss()


class Custom_RNN(nn.Module):
    def __init__(self, input_size, hidden_size, output_size, num_layers=1, rnn_type="RNN"):
        super(Custom_RNN, self).__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.rnn_type = rnn_type

        if rnn_type == "RNN":
            self.rnn = nn.RNN(input_size, hidden_size, num_layers, batch_first=True)
        elif rnn_type == "LSTM":
            self.rnn = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True)
        elif rnn_type == "GRU":
            self.rnn = nn.GRU(input_size, hidden_size, num_layers, batch_first=True)
        else:
            raise ValueError("Invalid RNN type")

        self.fc = nn.Linear(hidden_size, output_size)

    def forward(self, x, hidden_state):
        if self.rnn_type == "LSTM":
            h, c = hidden_state
            out, (h, c) = self.rnn(x, (h, c))
            hidden_state = (h, c)
        else:
            out, h = self.rnn(x, hidden_state)
            hidden_state = h

        out = self.fc(out)
        return out, hidden_state


# Initialize Model, Optimizer, Loss
model = Custom_RNN(input_size, hidden_size, output_size, num_layers=1, rnn_type="LSTM")
optimizer = optim.Adam(model.parameters(), lr=learning_rate)
criterion = nn.CrossEntropyLoss()
# Training Loop
for rnn_type in rnn_types:
    print(f"\nTraining with {rnn_type}...")
    model = Custom_RNN(input_size, hidden_size, output_size, num_layers=1, rnn_type=rnn_type)
    optimizer = optim.Adam(model.parameters(), lr=learning_rate)

    hidden_state = None  # Initialize hidden state
    for epoch in range(training_epochs):
        optimizer.zero_grad()

        # Forward Pass
        if hidden_state is None:
            if rnn_type == "LSTM":
                hidden_state = (
                    torch.zeros(1, X.size(0), hidden_size),
                    torch.zeros(1, X.size(0), hidden_size),
                )
            else:
                hidden_state = torch.zeros(1, X.size(0), hidden_size)
        else:
            if rnn_type == "LSTM":
                hidden_state = (hidden_state[0].detach(), hidden_state[1].detach())
            else:
                hidden_state = hidden_state.detach()

        outputs, hidden_state = model(X, hidden_state)  # Use hidden_state for continuity

        # Backward and Optimize
        loss = criterion(outputs.view(-1, dic_size), Y.view(-1))
        loss.backward()
        optimizer.step()

        if epoch % 10 == 9:
            print(f"Epoch: {epoch+1}, Loss: {loss.item()}")

    # Generate Text
    print("\nGenerating text...")
    with torch.no_grad():
        input_char = sample_sentence[:unit_sequence_length]
        input_data = [dic[char] for char in input_char]
        input_tensor = torch.zeros(1, unit_sequence_length, dic_size)
        for i, char_index in enumerate(input_data):
            input_tensor[0, i, char_index] = 1

        result = input_char
        hidden_state = None  # Initialize hidden_state
        for _ in range(len(sample_sentence) - unit_sequence_length):
            if hidden_state is None:  # Initialize hidden_state for the first time
                if rnn_type == "LSTM":
                    hidden_state = (
                        torch.zeros(1, 1, hidden_size),  # h_0
                        torch.zeros(1, 1, hidden_size),  # c_0
                    )
                else:
                    hidden_state = torch.zeros(1, 1, hidden_size)

            outputs, hidden_state = model(input_tensor, hidden_state)
            pred_char_index = outputs[0, -1, :].argmax().item()
            result += char_set[pred_char_index]

            # Update input_tensor
            input_tensor = torch.zeros(1, unit_sequence_length, dic_size)
            for i, char in enumerate(result[-unit_sequence_length:]):
                input_tensor[0, i, dic[char]] = 1

        print(f"Original: {sample_sentence}")
        print(f"Generated: {result}")

        # Accuracy
        correct = sum([1 for i in range(len(result)) if result[i] == sample_sentence[i]])
        accuracy = correct / len(result) * 100
        print(f"Accuracy: {accuracy:.2f}%")

```
