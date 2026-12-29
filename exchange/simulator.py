from __future__ import annotations
from typing import Any, Callable, List
from .matching_engine import ExchangeEngine


def run_session(
    exchange: ExchangeEngine,
    agents: List[Any],
    steps: int = 6000,
    max_messages_per_step: int = 5,
) -> List[dict]:
    """
    Deterministic discrete-step simulation loop.
    Each agent can be:
      - object with .generate_messages(step, snapshots) -> List[dict]
      - callable(step, snapshots) -> List[dict]
    At most max_messages_per_step messages are processed per step, in agent/sequence order.
    """
    log: List[dict] = []

    for step in range(steps):
        snapshots = exchange.snapshot_all()
        queued = []

        for agent_idx, agent in enumerate(agents):
            if hasattr(agent, "generate_messages"):
                msgs = agent.generate_messages(step, snapshots) or []
            elif callable(agent):
                msgs = agent(step, snapshots) or []
            else:
                msgs = []

            for seq_idx, msg in enumerate(msgs):
                queued.append((agent_idx, seq_idx, msg))

        queued.sort(key=lambda x: (x[0], x[1]))
        for agent_idx, seq_idx, msg in queued[:max_messages_per_step]:
            responses = exchange.process_message(msg)
            log.append({
                "step": step,
                "agent_idx": agent_idx,
                "seq_idx": seq_idx,
                "message": msg,
                "responses": responses,
            })

    return log
