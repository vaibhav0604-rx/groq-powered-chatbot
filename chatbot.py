from groq import Groq
import os
import time
from datetime import datetime

# ── PUT YOUR GROQ API KEY HERE ──
# get free key from: https://console.groq.com → API Keys → Create Key
API_KEY = "Enter_Your_API_Key"

TOKEN_LIMIT = 1000
HISTORY_FILE = "chat_history.txt"
MODEL = "llama-3.3-70b-versatile"  # fast, free, works great

class Color:
    CYAN    = '\033[96m'
    GREEN   = '\033[92m'
    YELLOW  = '\033[93m'
    RED     = '\033[91m'
    MAGENTA = '\033[95m'
    WHITE   = '\033[97m'
    GRAY    = '\033[90m'
    BOLD    = '\033[1m'
    RESET   = '\033[0m'

def print_colored(text, color):
    print(f"{color}{text}{Color.RESET}")
    
def typing_effect(text, color=Color.CYAN, delay=0.012):
    print(f"{color}", end="", flush=True)
    for word in text.split(' '):
        print(word + ' ', end="", flush=True)
        time.sleep(delay)
    print(f"{Color.RESET}")

def print_banner():
    print(f"""
{Color.CYAN}{Color.BOLD}╔══════════════════════════════════════════════════╗
║           AI CHATBOT                             ║
║           Powered by Groq + LLaMA 3             ║
╚══════════════════════════════════════════════════╝{Color.RESET}
""")

def print_token_bar(used, limit):
    pct = used / limit
    filled = int(pct * 30)
    bar = "█" * filled + "░" * (30 - filled)
    color = Color.RED if pct >= 0.8 else Color.YELLOW if pct >= 0.6 else Color.GREEN
    print(f"\n{color}  Tokens: [{bar}] {used}/{limit} used{Color.RESET}")

def print_commands():
    print(f"""{Color.GRAY}
  Commands:
  !topic <subject>  — focus on a topic (e.g. !topic DSA)
  !clear            — clear conversation
  !tokens           — check token budget
  !summary          — summarize this conversation
  !save             — save chat to file
  !exit             — quit
{Color.RESET}""")

def save_to_file(log, topic):
    with open(HISTORY_FILE, "a", encoding="utf-8") as f:
        f.write(f"\n{'='*60}\n")
        f.write(f"Session: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        if topic:
            f.write(f"Topic: {topic}\n")
        f.write(f"{'='*60}\n")
        for e in log:
            f.write(f"\n{e['role'].upper()}: {e['content']}\n")
    print_colored(f"\n  Chat saved to {HISTORY_FILE}", Color.GREEN)

def estimate_tokens(text):
    return len(text) // 4

def main():
    client = Groq(api_key=API_KEY)

    print_banner()
    print_colored("  Welcome! I'm your AI assistant powered by Groq + LLaMA 3.", Color.WHITE)
    print_colored("  Ask me anything or use the commands below.\n", Color.GRAY)
    print_commands()

    # conversation history — groq uses openai style messages
    history = []
    log = []
    total_tokens = 0
    topic = None

    # system message — sets the bot's behavior
    system_msg = "You are a helpful, friendly AI assistant. Give clear and concise answers."

    print_colored(f"  Session started at {datetime.now().strftime('%H:%M:%S')}\n", Color.GRAY)
    print("─" * 52)

    while True:
        try:
            label = f"{Color.GREEN}  You [{topic}] › {Color.RESET}" if topic else f"{Color.GREEN}  You › {Color.RESET}"
            user_input = input(f"\n{label}").strip()

            if not user_input:
                continue

            # commands
            if user_input.lower() == "!exit":
                print_colored("\n  Saving chat...", Color.YELLOW)
                if log:
                    save_to_file(log, topic)
                print_colored("  Goodbye!\n", Color.CYAN)
                break

            elif user_input.lower() == "!clear":
                history, log, total_tokens, topic = [], [], 0, None
                os.system('cls' if os.name == 'nt' else 'clear')
                print_banner()
                print_colored("  Cleared! Starting fresh.\n", Color.GREEN)
                print_commands()
                continue

            elif user_input.lower() == "!tokens":
                print_token_bar(total_tokens, TOKEN_LIMIT)
                print_colored(f"  {TOKEN_LIMIT - total_tokens} tokens remaining.", Color.YELLOW)
                continue

            elif user_input.lower() == "!save":
                save_to_file(log, topic) if log else print_colored("\n  Nothing to save.", Color.YELLOW)
                continue

            elif user_input.lower().startswith("!topic"):
                parts = user_input.split(" ", 1)
                if len(parts) > 1 and parts[1].strip():
                    topic = parts[1].strip()
                    print_colored(f"\n  Topic set: {topic}", Color.MAGENTA)
                    print_colored(f"  I'll focus on {topic} but can still answer anything.", Color.GRAY)
                else:
                    topic = None
                    print_colored("\n  Topic cleared.", Color.YELLOW)
                continue

            elif user_input.lower() == "!summary":
                if not log:
                    print_colored("\n  No conversation yet.", Color.YELLOW)
                    continue
                try:
                    convo = "\n".join([f"{e['role']}: {e['content']}" for e in log[-10:]])
                    r = client.chat.completions.create(
                        model=MODEL,
                        messages=[
                            {"role": "system", "content": "Summarize the conversation in 3-4 bullet points."},
                            {"role": "user", "content": convo}
                        ],
                        max_tokens=200
                    )
                    print_colored("\n  Summary:", Color.MAGENTA)
                    typing_effect("  " + r.choices[0].message.content, Color.MAGENTA, delay=0.008)
                except Exception as e:
                    print_colored(f"\n  Summary failed: {e}", Color.RED)
                continue

            # token check
            if total_tokens >= TOKEN_LIMIT:
                print_colored(f"\n  Token limit reached! Use !clear to start fresh.", Color.RED)
                continue
            if total_tokens >= TOKEN_LIMIT * 0.8:
                print_colored(f"\n  Warning: {TOKEN_LIMIT - total_tokens} tokens left!", Color.YELLOW)

            # build message with topic context
            msg = f"[Topic: {topic}. Focus on this if relevant.]\n{user_input}" if topic else user_input

            # add to history
            history.append({"role": "user", "content": msg})

            print(f"\n{Color.CYAN}  Bot › {Color.RESET}", end="", flush=True)

            try:
                response = client.chat.completions.create(
                    model=MODEL,
                    messages=[{"role": "system", "content": system_msg}] + history,
                    max_tokens=500,
                    temperature=0.7
                )
                reply = response.choices[0].message.content

                typing_effect(reply, Color.CYAN)

                # add reply to history
                history.append({"role": "assistant", "content": reply})

                log.append({"role": "user", "content": user_input})
                log.append({"role": "bot", "content": reply})
                total_tokens += estimate_tokens(user_input + reply)
                print_token_bar(total_tokens, TOKEN_LIMIT)

            except Exception as e:
                err = str(e)
                if "429" in err or "rate" in err.lower():
                    print_colored("\n  Rate limit hit. Wait 60 seconds and try again.", Color.RED)
                elif "401" in err or "invalid" in err.lower() or "api_key" in err.lower():
                    print_colored("\n  Invalid API key. Check line 8 in chatbot.py", Color.RED)
                else:
                    print_colored(f"\n  Error: {err}", Color.RED)

            print("─" * 52)

        except KeyboardInterrupt:
            print_colored("\n\n  Saving and exiting...", Color.YELLOW)
            if log:
                save_to_file(log, topic)
            print_colored("  Goodbye!\n", Color.CYAN)
            break

if __name__ == "__main__":
    main()
