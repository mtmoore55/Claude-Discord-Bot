# Claude Discord Bot

A Discord bot powered by Anthropic's Claude. Mention @Claude in any channel or DM it directly — just like the Claude Slack bot.

## Features

- **@mention in channels** — creates a thread and responds
- **DM the bot** — responds directly in DMs
- **Thread context** — remembers conversation history within threads
- **Image analysis** — analyze images and attachments via Claude's vision
- **Web search** — Claude can search the web to answer questions
- **Streaming responses** — live-updates messages as Claude generates text
- **Long response handling** — automatically splits responses that exceed Discord's 2000 character limit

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
     - Attach Files
     - Use External Emojis
   - Copy the generated URL and open it to invite the bot to your server

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` with your tokens:

```
DISCORD_BOT_TOKEN=your-discord-bot-token
ANTHROPIC_API_KEY=your-anthropic-api-key
```

### 3. Install & Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m bot.main
```

## Usage

- **In a channel:** `@Claude what is the meaning of life?`
- **In a thread:** just reply — the bot auto-responds in threads it's participating in
- **In DMs:** send any message directly to the bot
- **With images:** attach an image and ask a question about it

## Configuration

Optional environment variables:

| Variable | Default | Description |
|---|---|---|
| `CLAUDE_MODEL` | `claude-sonnet-4-20250514` | Claude model to use |
| `MAX_THREAD_MESSAGES` | `50` | Max thread messages for context |
| `SYSTEM_PROMPT` | *(built-in)* | Custom system prompt |
