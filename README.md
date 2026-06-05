# AI Chatbot — Groq + LLaMA 3

A terminal-based AI chatbot built with Python and Groq API using the LLaMA 3 model. Runs directly in your VS Code terminal — no browser, no UI, just a clean command line chat experience.

I built this to understand how LLMs actually work under the hood — specifically how context windows and token limits affect conversations. Most chatbot tutorials just call an API and print the response. I wanted to go deeper than that.

---

## What it does

Connects to Groq API (LLaMA 3.3 70B model) and lets you have a full conversation in your terminal. It remembers everything you said in the session so follow-up questions work naturally.

**Token budget system** — tracks how many tokens you've used out of a 1000 token limit with a visual progress bar. Shows a warning at 800 tokens and stops at 1000. This was the most interesting part to build because it made me understand why token management matters in real AI applications.

**Topic mode** — set a focus topic and the bot will lean its answers toward that context. Good for study sessions where you want to stay focused on one subject.

**Typing animation** — bot responses appear word by word instead of all at once, same feeling as ChatGPT.

**Chat history** — every conversation gets saved to `chat_history.txt` automatically on exit.

---

## Commands

| Command | What it does |
|---|---|
| `!topic <subject>` | Set a focus topic (e.g. `!topic DSA`) |
| `!clear` | Clear conversation and start fresh |
| `!tokens` | Check your token budget |
| `!summary` | Get a bullet point summary of the conversation |
| `!save` | Save chat to file manually |
| `!exit` | Quit and save |

---

## Setup

**Step 1 — Get a free Groq API key**

Go to https://console.groq.com, sign up, click API Keys and create a new key. It's completely free.

**Step 2 — Install dependencies**

```bash
pip install -r requirements.txt
```

**Step 3 — Add your API key**

Open `chatbot.py` and replace line 8:
```python
API_KEY = "your_groq_api_key_here"
```

**Step 4 — Run it**

```bash
python chatbot.py
```

---

## Example session

```
╔══════════════════════════════════════════════════╗
║           AI CHATBOT                             ║
║           Powered by Groq + LLaMA 3             ║
╚══════════════════════════════════════════════════╝

  You › !topic DSA
  Topic set to: DSA

  You [DSA] › explain binary search simply
  Bot › Binary search works by repeatedly dividing a sorted
  array in half until the target is found...

  Tokens: [████░░░░░░░░░░░░░░░░░░░░░░░░░░] 120/1000 used
```

---

## File structure

```
groq-chatbot/
├── chatbot.py          # main chatbot code
├── requirements.txt    # dependencies (just groq)
├── .env.example        # API key template
├── .gitignore          # keeps API key and history out of git
└── README.md
```

Note: `chat_history.txt` gets created automatically when you first save or exit. It's in .gitignore so it won't get pushed to GitHub.

---

## Tech Stack

- Python 3.x
- Groq API — ultra fast AI inference
- LLaMA 3.3 70B — Meta's open source language model
- Vanilla terminal UI with ANSI color codes

---

## What i learned

The token tracking part was honestly more interesting than the chat itself. I learned that tokens aren't the same as words — roughly 1 token equals 4 characters. I also learned how conversation history is passed to the API on every request, which is why longer conversations use more tokens even for short new messages.

Also learned the difference between different LLM providers — Groq uses the same models as others but their custom hardware (LPU) makes inference much faster than standard GPU setups.

The typing animation was a small thing but it made the whole experience feel much more natural. Sometimes UX details matter more than features.

---

## Things i'd add with more time

- load API key from .env file instead of hardcoding
- multiple named chat sessions
- export conversation as PDF
- voice input using SpeechRecognition library
- stream the response in real time using Groq streaming API
- web interface using Flask

---

Built as part of my college projects. B.Tech CSE - AI/ML, GD Goenka University, Faridabad.
