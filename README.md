# Claude Discord Bot

A Discord bot that runs **Claude Code** under the hood. Mention @Claude in a channel and it can read your codebase, edit files, create branches, open PRs — just like having Claude Code in Discord. Uses your Claude Max plan credits, not the API.

## Features

- **@mention in channels** — creates a thread and streams Claude Code's response
- **Thread replies** — continues responding in threads it's participating in
- **DM the bot** — responds directly in DMs
- **Full Claude Code capabilities** — file editing, shell commands, git, PR creation
- **Access controls** — restrict to specific channels and/or roles
- **Streaming responses** — live-updates messages as Claude works
- **Long response handling** — splits responses that exceed Discord's 2000 char limit

## Prerequisites

- **Claude Code** installed and authenticated (`claude` CLI on your PATH)
- A Claude **Pro/Max subscription** (the bot uses your logged-in account's credits)
- Python 3.11+

## Setup

### 1. Create a Discord Bot

1. Go to [discord.com/developers/applications](https://discord.com/developers/applications)
2. Click **New Application**, give it a name
3. Go to **Bot** tab:
   - Click **Reset Token** and copy your bot token
   - Enable **MESSAGE CONTENT INTENT** under Privileged Gateway Intents
   - Enable **SERVER MEMBERS INTENT** under Privileged Gateway Intents
4. Go to **OAuth2** tab:
   - Under **Scopes**, select `bot`
   - Under **Bot Permissions**, select:
     - Send Messages
     - Send Messages in Threads
     - Create Public Threads
     - Read Message History
   - Copy the generated URL and open it to invite the bot to your server

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env`:

```
DISCORD_BOT_TOKEN=your-discord-bot-token
REPO_PATH=~/Code/Swolemates
```

Optional settings:

| Variable | Default | Description |
|---|---|---|
| `REPO_PATH` | `~/Code/Swolemates` | Repo that Claude Code works in |
| `ALLOWED_CHANNEL_IDS` | *(empty = all)* | Comma-separated channel IDs to restrict bot to |
| `ALLOWED_ROLES` | *(empty = all)* | Comma-separated role names that can use the bot |
| `CLAUDE_MODEL` | `sonnet` | Claude model (`sonnet`, `opus`, `haiku`) |

### 3. Install & Run

```bash
cd ~/Code/claude-discord-bot
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m bot.main
```

## Usage

- **In a channel:** `@Claude add a loading spinner to the home screen and open a PR`
- **In a thread:** just reply — the bot auto-responds in threads it's participating in
- **In DMs:** send any message directly to the bot

## How It Works

The bot spawns `claude --print` as a subprocess pointed at your repo. This means:

- It uses your **Claude Max plan credits**, not API billing
- It has full Claude Code capabilities (file I/O, git, shell commands)
- It runs with `--permission-mode auto` so it can work autonomously
- Each message spawns a fresh Claude Code session

## Security Notes

- The bot runs Claude Code with full permissions on your repo — only give access to trusted users
- Use `ALLOWED_CHANNEL_IDS` and `ALLOWED_ROLES` to restrict access
- The bot only works while your machine is running
