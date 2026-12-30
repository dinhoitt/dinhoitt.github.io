---
layout: post
lang: en
title: "Docker vs. Conda"
date:   2025-01-06T20:08:52+09:00
author: DINHO
last_modified_at: 2026-12-30
description: "After using Conda for Python projects, I wanted to understand what Docker adds. I compare environments and try common container commands."
categories:
  - Etc
cover:  "/assets/post/docker.png"
translation_key: '2025-01-06'
permalink: /en/posts/docker-vs-conda/
---

Today I’d like to talk about Docker. I’ve been using Conda virtual environments, so I thought it would be fun to compare the two. They seem pretty similar at first, but there are some interesting differences.

# What is Docker?

Docker is a platform that uses __containers__ to run and deploy applications in isolated environments.
Developers and operations teams can run an application in the same environment. That’s the idea behind __build once, run anywhere__.

# What Is a Container?

The short answer is that a container is a lightweight virtual environment that packages an application with everything it needs to run.

First, it helps to understand virtual machines (VMs). A VM abstracts physical hardware, turning one server into several virtual servers. Each VM has a full copy of its operating system, applications, binaries, and libraries, which can take up tens of gigabytes. A hypervisor lets multiple VMs run on one machine.

Containers abstract the application layer, packaging code together with its dependencies. Several containers can run on the same machine and share the OS kernel. Each runs as an isolated process in user space. Containers take up less room than VMs, so you can fit more applications on a machine. Container images can be as small as a few dozen megabytes.

- How do they compare with VMs? Sharing the operating system makes containers lighter and faster.
A VM carries both the OS and the application, so it uses more resources.

<div align="center">
  <img src="/assets/post/docker1.png" alt="Container and VM">
  <p><em>[Figure 1] Containers and VMs</em></p>
</div>

# The Main Parts of Docker

1. Image

    - A template for running a container.

    - It includes the application and the libraries it needs.

2. Container

    - An isolated environment that runs from a Docker image.

    - Each container can have its own file system and CPU and memory allocations, isolated from the host.

3. Dockerfile

    - A script for building a Docker image.

    - Write instructions in a Dockerfile to set up the application environment.

    ```dockerfile
    FROM python:3.8
    WORKDIR /app
    COPY . /app
    RUN pip install -r requirements.txt
    CMD ["python", "app.py"]
    ```

4. Docker Hub

    - The official registry for sharing Docker images.

    - You can pull images from Docker Hub or upload your own.

# Common Docker Commands

| Command | What it does |
|-----------------------|--------------------------------------------|
| `docker pull <image>` | Download an image from Docker Hub |
| `docker run <image>` | Create and start a container |
| `docker ps` | List running containers |
| `docker ps -a` | List all containers, including stopped ones |
| `docker stop <container>` | Stop a container |
| `docker rm <container>` | Remove a container |
| `docker images` | List images stored locally |
| `docker rmi <image>` | Remove an image |

# Docker vs. Conda Virtual Environments

Docker and Conda both provide isolated environments. The differences come down to __what they’re for, how much they isolate, and how they work__. Let’s take a closer look.

1. The basic idea

    | Feature | Conda | Docker |
    |------------|-------------------------------------------|-------------------------------------------------------|
    | Purpose | Primarily manages and isolates Python and its libraries | Isolates the entire application environment |
    | Contents | Python version, libraries, packages | The application, OS user space, libraries, and everything else it needs to run |
    | Isolation | Virtual environments within the same OS | OS-level isolation with a separate user space for each container |

2. Setup and usage

    - __Conda__

    - Install Python, its libraries, and their dependencies in the same virtual environment.

    - It shares the host OS’s resources while keeping your installations separate.

    ```bash
    conda create -n myenv python=3.8
    conda activate myenv
    ```
    - __Docker__

    - Run the environment for a particular application as a standalone container.

    - The container includes the OS components, libraries, and code needed to run the application.

    ```bash
    docker pull python:3.8
    docker run -it python:3.8
    ```

3. Level of isolation

    - __Conda__

    - Isolates Python and its libraries within the same OS.

    - Still interacts directly with the host OS while helping avoid library conflicts.

    - Installing libraries in separate environments prevents dependency conflicts between projects.

    - __Docker__

    - Isolates the application inside a container with its own OS user space.

    - Keeps the application separate from the host environment and other containers.

    - Each container can even use a different OS distribution.

4. Managing packages and environments

    - __Conda__

    - Particularly useful for managing Python and its libraries.

    - Specify the Python version and install the packages you need when you create the environment.

    - An `environment.yml` file makes it easy to recreate the environment elsewhere.

    - __Docker__

    - Works across languages and runtimes, including Python, Node.js, Java, and Ruby.

    - Define the base OS image, packages, libraries, and application startup command in a Dockerfile.

    - Share the image on a platform like Docker Hub.

5. Where you’d use them

    - __Conda__

    - Mainly for local work

        - Data science, machine learning, and Python application development.

        - A good fit for managing multiple projects on the same machine.

    - __Docker__

    - Deployment and production

        - Run the same application locally, in the cloud, or on a server.

        - Automate deployments with CI/CD (continuous integration and deployment).

6. Speed and performance

    - __Conda__

    - Creating environments and installing libraries is relatively quick.

    - Sharing the same OS and resources keeps things lightweight.

    - __Docker__

    - Containers start quickly, but building and downloading images can take time.

    - Bundling OS components can increase resource usage.

7. Pros and cons

    | Feature | Conda | Docker |
    |--------------|----------------------------------------|------------------------------------------------|
    | Pros | Python-focused, easy to install and use | OS-level isolation, supports many languages and environments |
    | Cons | Environments outside the Python ecosystem can be trickier to manage | Large images, learning curve for setup and use |
    | Typical uses | Data science and machine learning projects | Deploying applications and managing microservices |

# Wrapping Up

Conda is a great fit for Python and data science work, while Docker shines at OS-level isolation and deployment automation. You can choose one based on the goals and scope of your project, or even use both together. For example, you can deploy a Conda environment inside a Docker container!! That’s it for today. Thanks for reading 😎
