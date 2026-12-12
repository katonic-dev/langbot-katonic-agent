from langbot_plugin.api.definition.components.runner import (
    Runner,
    RunnerContext,
    RunnerResult,
)
from langbot_plugin.api.entities.builtin.provider.message import Message

from .katonic_client import KatonicError, chat

# Conversation-scoped state key holding the Katonic session for this chat.
SESSION_KEY = "external.katonic_session_id"


class Katonic(Runner):
    """Hands each chat message to an agent built on Katonic and relays its answer.

    LangBot owns the channel (Slack, Telegram, ...). Katonic owns the agent:
    its model, tools, knowledge and guardrails all run on the Katonic side.
    """

    async def run(self, ctx: RunnerContext):
        text = (ctx.input.to_text() or "").strip()
        if not text:
            yield RunnerResult.run_completed(
                ctx.run_id,
                message=Message(role="assistant", content="Please send a text message."),
            )
            return

        cfg = ctx.config or {}
        session_id = None
        if cfg.get("keep-conversation", True):
            session_id = (ctx.state.conversation or {}).get(SESSION_KEY)

        try:
            reply = await chat(
                base_url=cfg.get("base-url", ""),
                api_key=cfg.get("api-key", ""),
                agent_id=cfg.get("agent-id", ""),
                text=text,
                session_id=session_id,
                context={"channel": "langbot"},
                timeout=float(cfg.get("timeout-seconds", 120) or 120),
                verify_tls=bool(cfg.get("verify-tls", True)),
            )
        except KatonicError as exc:
            # A stale session (deleted on the Katonic side) should not lock the
            # chat forever: forget it so the next message starts a new one.
            if session_id and exc.status == 404:
                yield RunnerResult.state_updated(ctx.run_id, SESSION_KEY, None, "conversation")
            yield RunnerResult.run_failed(
                ctx.run_id,
                error=str(exc),
                code="katonic.error",
                retryable=exc.retryable,
            )
            return

        if cfg.get("keep-conversation", True) and reply.session_id and reply.session_id != session_id:
            yield RunnerResult.state_updated(
                ctx.run_id, SESSION_KEY, reply.session_id, "conversation"
            )

        answer = reply.text or "The agent returned an empty answer."
        yield RunnerResult.run_completed(
            ctx.run_id, message=Message(role="assistant", content=answer)
        )
