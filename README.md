# Bookly Customer Support Agent

An AI-powered customer support agent for Bookly, a fictional online bookstore. Built with Python and the Anthropic Claude API.

## What It Does

The agent handles four types of support requests:

- Order tracking — looks up order status and details by order ID
- Return requests — validates eligibility and submits returns
- Policy questions — shipping times, return windows, cancellation rules
- Password resets — triggers a reset email by customer email address

It handles multi-turn conversations, uses tool calls to fetch data (no hallucinations), and asks one clarifying question at a time before taking any action. At startup it collects the customer's name and zip code, fetches live weather from wttr.in, and uses both in a personalized greeting.

## Setup

### 1. Get an Anthropic API Key

Sign up at [console.anthropic.com](https://console.anthropic.com), go to API Keys, and create a key. You will need to add a small credit balance to make API calls.

### 2. Set Your API Key

```bash
export ANTHROPIC_API_KEY="sk-ant-your-key-here"
```

Add this to your `~/.zshrc` or `~/.bashrc` to make it permanent.

### 3. Create a Virtual Environment and Install Dependencies

```bash
cd bookly-agent
python3 -m venv .venv
source .venv/bin/activate
pip install anthropic flask
```

You need to run `source .venv/bin/activate` once each time you open a new terminal window before starting the agent.

## Running the Agent

### Option A: CLI (Terminal Chat)

```bash
source .venv/bin/activate
python3 agent.py
```

Type your message and press Enter. Type `quit` to exit.

### Option B: Web Chat (Browser UI)

```bash
source .venv/bin/activate
python3 web_app.py
```

Open your browser and go to: **http://127.0.0.1:5000**

You will see a chat interface with suggestion chips for common requests.

## Demo Scenarios

### 1. Order Status (multi-turn + tool use)
```
You:  Where is my order?
Bot:  Could you share your order ID?
You:  BK-1001
Bot:  Your copy of "The Midnight Library" was delivered on April 7, 2026...
```

### 2. Return Request (clarifying question then action)
```
You:  I want to return something
Bot:  I'd be happy to help. Could you share your order ID?
You:  BK-1001 — the book arrived damaged
Bot:  [calls submit_return tool]
      Your return has been submitted! Return ID: RET-BK-1001-20260414...
```

### 3. Non-delivered Order Return (tool-level validation)
```
You:  I want to return order BK-1002
You:  I changed my mind
Bot:  [looks up order, status is Shipped]
      I can only start a return once your order has been delivered...
```

### 4. Policy Question (direct tool lookup)
```
You:  How long does shipping take?
Bot:  Standard shipping takes 5-7 business days and is free on orders over $25...
```

### 5. Out-of-scope Request (scope guardrail)
```
You:  What's the capital of France?
Bot:  I'm only set up to help with Bookly orders and policies...
```

### 6. Frustrated Customer (empathy before solution)
```
You:  This is ridiculous, I've been waiting two weeks
Bot:  [acknowledges frustration first, then looks up the order]
```

## Test Order IDs

| Order ID | Item | Status |
|----------|------|--------|
| BK-1001 | The Midnight Library by Matt Haig | Delivered |
| BK-1002 | Atomic Habits by James Clear | Shipped |
| BK-1003 | Dune by Frank Herbert | Processing |
| BK-1004 | 1984 by George Orwell | Delivered |
| BK-1005 | The Psychology of Money by Morgan Housel | Delivered |

## File Structure

```
bookly-agent/
    agent.py           CLI chat interface and agentic loop
    web_app.py         Flask web server and browser chat UI
    tools.py           Mock database and tool functions
    design_document.md Architecture and design decisions
    README.md          This file
```

## How It Works

```
User message
     |
     v
System prompt + full conversation history + tool definitions sent to Claude
     |
     v
Claude decides: answer directly, ask a clarifying question, or call a tool
     |
     v (if tool call)
Execute tool (get_order_status, submit_return_request, etc.)
     |
     v
Tool result appended to conversation, loop back to Claude
     |
     v
Claude formulates final response
     |
     v
Response shown to user, added to conversation history
```

The conversation history is passed in full on every API call. All factual data (orders, policies) must come through tool calls — Claude cannot invent it.

## Requirements

- Python 3.8 or higher
- anthropic Python library
- flask (web UI only)
- Anthropic API key with purchased credits
