# 🌐 CloudKit — Unified Multi‑Cloud ECS Management CLI

> **Manage ECS/CVM/EC2 instances across Alibaba Cloud, Tencent Cloud, Huawei Cloud, AWS, and Google Cloud from a single tool.**
>
> 🚀 Say goodbye to multi‑cloud complexity — use one CLI to control all your compute resources.

**English** | [中文](./README_zh.md)

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-blue)](https://www.python.org)

---

## 🌟 Overview

**CloudKit** is a modern, modular, and highly extensible **multi‑cloud infrastructure management tool** built on Python 3.12+.  
It provides a unified abstraction layer over different cloud vendor SDKs and exposes a consistent command‑line interface (CLI) for DevOps engineers, SREs, and cloud architects to **create, query, monitor, and destroy compute instances** across multiple clouds.

### ✨ Key Benefits

- 🔁 **Unified experience**: One set of commands for all supported cloud providers — no need to remember different APIs.
- 🛠️ **Automation‑friendly**: Designed for scripting, batch operations, and CI/CD workflows.
- 🧩 **Pluggable architecture**: Easily add support for new cloud providers using a clean adapter pattern.
- 🔐 **Secure credential management**: Use environment variables or a `.env` file, with sensitive information masked in output.
- 🖥️ **Developer‑friendly CLI**: Interactive wizards, colored logs, and smart defaults for a smooth UX.

### ✅ Supported Cloud Providers

| Provider      | Service         | Features                          |
|--------------|-----------------|-----------------------------------|
| Alibaba Cloud| ECS             | List, create, delete instances    |
| Tencent Cloud| CVM             | List, create, delete instances    |
| Huawei Cloud | ECS             | List, create, delete instances    |
| AWS          | EC2             | List, create, delete instances    |
| Google Cloud | Compute Engine  | List, create, delete instances    |

> 💡 Planned: Azure, OCI, and private clouds (OpenStack).

---

## 🛠️ Getting Started

### 1. Clone the repository

```bash
git clone https://gitee.com/liulei152/cloudkit
cd cloudkit
```

### 2. Create and activate a virtual environment

```bash
# Create virtual environment
uv venv .venv

# Activate (Linux/macOS)
source .venv/bin/activate

# Activate (Windows)
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
# Sync dependencies (recommended)
uv sync

# Install in editable (development) mode
uv pip install -e .
```

---

## 🚀 Usage Guide

### 🔧 Configuration (`cloudkit config`)

Before using CloudKit, configure credentials and defaults:

```bash
# Start interactive configuration wizard (recommended)
cloudkit config

# Explicitly run the wizard
cloudkit config wizard

# Show current configuration
cloudkit config list

# Set default cloud provider
cloudkit config default-provider aws

# Show current default provider
cloudkit config default-provider
```

### 🖥️ Instance commands

| Command | Description |
| ------ | ----------- |
| `cloudkit list-instances` | List all instances for the current provider |
| `cloudkit create-instance` | Interactively create a new instance (with customizable parameters) |
| `cloudkit delete-instance <instance-id>` | Delete one or more instances by ID |
| `cloudkit describe-instance <instance-id>` | Show detailed information for a given instance |

### 🧩 Example: Create an Alibaba Cloud ECS instance

```bash
cloudkit create-instance \
  --name my-web-server \
  --type ecs.n4.small \
  --image centos_8_5_x64 \
  --region cn-hangzhou
```

---

## 🏗️ Architecture

CloudKit uses a clear layered architecture and modular design to maximize maintainability and extensibility:

```text
src/
├── api/              # API-related modules
├── cli/              # Command-line entrypoints and commands
├── constants/        # Constant definitions
├── core/             # Core application modules (app, config, credentials, logging, etc.)
├── models/           # Data models
├── providers/        # Implementations for each cloud provider
├── services/         # Service layer
├── strategies/       # Strategy pattern implementations
├── utils/            # Utility functions
└── main.py           # Application entrypoint
```

### 🧠 Design Principles

- **Unified interface abstraction**: All providers implement a common `InstanceService` interface to guarantee consistent behavior.
- **Adapter pattern**: Adding a new cloud platform only requires implementing provider‑specific services, without touching core logic.
- **Environment‑driven configuration**: Supports `.env` files, environment variables, and configuration files.
- **CLI UX first**: Subcommands, auto‑completion (where supported), colored output, and friendly error messages.
- **Testability**: Core logic is decoupled and easy to cover with unit and integration tests.

---

## 📦 Dependency Management (uv)

This project uses [`uv`](https://docs.astral.sh/uv/) as the default package manager, replacing the traditional `pip` + `venv` workflow with much faster dependency resolution and installation.

### Common commands

```bash
# Create virtual environment
uv venv .venv

# Activate environment
source .venv/bin/activate

# Install dependencies
uv sync

# Install package in editable mode (for development)
uv pip install -e .

# (Optional) Export dependency list
uv pip freeze > requirements.txt

# Run tests
uv run pytest
```

---

## 🤝 Contributing

Contributions via Issues and Pull Requests are very welcome. Please follow this workflow:

1. Fork the repository.
2. Create a feature branch (for example: `git checkout -b feat/new-provider-azure`).
3. Implement your changes and add tests.
4. Open a Pull Request with a clear description and change summary.
5. Wait for CI to pass and maintainers to review.

We follow the [Conventional Commits](https://www.conventionalcommits.org/) specification.  
Commit messages are recommended in the form: `<type>(<scope>): <description>`.

---

## 📞 Contact

- 📧 Email: `your-email@example.com`
- 💬 Gitee Discussions: `https://gitee.com/liulei152/cloudkit/discussions`
- 🐦 Twitter/X: `@yourhandle`

---
