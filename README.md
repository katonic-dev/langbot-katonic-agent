# Katonic Agent for LangBot

Put an agent built on [Katonic](https://www.katonic.ai) into Slack, Telegram, Discord, LINE, Lark, DingTalk, WeCom, WeChat and the other chat apps [LangBot](https://github.com/langbot-app/LangBot) connects to.

LangBot owns the chat channel. Katonic owns the agent: its model, tools, knowledge and guardrails all run on your Katonic platform, on your own infrastructure. This plugin is the bridge between the two.

## What it does

- Adds **Katonic** as a Runner you can pick for any LangBot Agent or Chat.
- Sends each chat message to the Katonic agent you name and posts its answer back in the chat.
- Keeps one Katonic conversation per chat, so the agent remembers earlier messages.
- Fails the run with the reason when Katonic refuses a call (wrong key, unknown agent, no access, budget reached), so it shows in LangBot's run log.

## How it works

```
Chat app  ->  LangBot  ->  this plugin  ->  Katonic public API  ->  your agent
          <-           <-               <-                      <-
```

For each message the plugin makes one call:

```
POST {Katonic URL}/public/v1/chat
Authorization: Bearer <Katonic API key>

{"agent_id": "<agent id>",
 "messages": [{"role": "user", "content": "<the chat message>"}],
 "session_id": "<kept per chat>"}
```

Katonic runs the turn through the same governed path as its own chat, so model access rules, guardrails and usage records apply as they do inside Katonic.

## Before you start

| You need | Where to get it |
|---|---|
| LangBot 4.12.2 or later | [LangBot install guide](https://langbot.app/docs/en/insight/guide) |
| A published agent on Katonic | Katonic Studio |
| The agent's ID | The agent's page in Katonic Studio |
| A Katonic API key with the **Chat** scope | Katonic Developer Hub, API keys |
| Network path from LangBot to Katonic | LangBot must reach your Katonic address over HTTPS |

The agent must be one the key's owner is allowed to use.

## Set it up

1. Install **Katonic Agent** in LangBot under Extensions.
2. Create a Processor of type **Agent** (or **Chat**) and choose **Katonic** as the runner.
3. Fill in the settings below and save.
4. Bind the processor to a bot, or try it first in the processor's **Event Debug** panel.

## Settings

| Setting | Meaning | Default |
|---|---|---|
| Katonic URL | Address of your Katonic platform, for example `https://katonic.example.com` | none |
| Katonic API key | A key with the Chat scope. Stored as a secret | none |
| Agent ID | ID of the published Katonic agent that should answer | none |
| Keep one Katonic conversation per chat | On: the agent remembers earlier messages in the same chat. Off: every message starts fresh | On |
| Timeout (seconds) | How long to wait for the agent | 120 |
| Verify the Katonic TLS certificate | Turn off only for a test install with a self-signed certificate | On |

## What it does not do yet

- **Text only.** Images, voice and files sent in the chat are not passed to Katonic.
- **No streaming.** The answer arrives whole when the agent has finished.
- **One identity.** Every chat user reaches Katonic as the owner of the API key. Katonic's per-user access rules and audit see that one identity, not the chat user.
- **No Microsoft Teams.** LangBot does not connect to Teams, so neither does this plugin.

## When something goes wrong

| What the run log shows | What it means |
|---|---|
| `Katonic refused the call (401): Invalid or expired API key` | The key is wrong, revoked or expired |
| `Katonic refused the call (403)` | The key lacks the Chat scope, or its owner may not use this agent |
| `Katonic refused the call (404): Agent not found` | The agent ID is wrong, or the agent is not published |
| `Katonic refused the call (429)` | A usage budget on Katonic has been reached |
| `Katonic did not answer in time` | The agent took longer than the timeout; raise it or check the agent |
| `Could not reach Katonic` | LangBot has no network path to the Katonic URL |

## Questions

**Does the model run in LangBot?** No. LangBot passes the message on. The model, tools and knowledge all run on Katonic.

**Does chat content leave my environment?** Only if your LangBot or your chat app is outside it. LangBot and Katonic can both be self-hosted side by side; the chat app itself (Slack, Telegram and so on) is the vendor's service.

**Can one LangBot serve several Katonic agents?** Yes. Create one processor per agent, each with its own agent ID, and bind each to a bot.

**Which Katonic agents work?** Any published agent the key's owner may use, including agents that call tools.

## Build from source

```
pip install -U langbot_plugin
lbp build
```

The package is written to `dist/`.

## Tests

```
pip install pytest pytest-asyncio httpx
pytest
```

## Licence

Apache License 2.0. See [LICENSE](LICENSE).
