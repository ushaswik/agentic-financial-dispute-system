# Agentic AI System (OpenAI Agents SDK)

This project is a starter template for an **agentic AI system** built with the **OpenAI Agents SDK** (`agents`).

## Setup

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Create your `.env`:

```bash
cp .env.example .env
```

Then set `OPENAI_API_KEY` in `.env`.

## Run (CLI)

```bash
python3 -m agentic_system.cli --help
python3 -m agentic_system.cli "Write a short plan to organize my week"
```

## Notes on API keys

- Put your key in `.env` (git-ignored).
- Don’t paste secrets into git or chat logs.
