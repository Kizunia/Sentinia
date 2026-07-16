"""``sentiniactl`` — inspect Sentinia's configuration and state.

Thin presentation over the engine (no business logic). Subcommands:

    sentiniactl status              # active provider/backend/lanes/detectors
    sentiniactl config show         # resolved configuration
    sentiniactl ledger show         # per-provider bit budgets
    sentiniactl session <id>        # turn count / provider for a session
"""

from __future__ import annotations

import argparse

from engine.config.loader import load_config
from engine.config.settings import get_settings
from engine.factories import build_engine
from engine.services import ledger


def _engine():
    settings = get_settings()
    return build_engine(settings, load_config(settings.config_path))


def cmd_status(_args: argparse.Namespace) -> None:
    engine = _engine()
    try:
        print("Sentinia status")
        print(f"  provider : {engine.provider.name}")
        print(f"  backend  : {engine.backend.name}")
        print(f"  detectors: {', '.join(d.name for d in engine.detectors)}")
        print(f"  lanes    : {', '.join(sorted(lane.value for lane in engine.enabled_lanes))}")
        print(f"  probers  : {len(engine.probers)}  sweep: {engine.sweep is not None}")
    finally:
        engine.close()


def cmd_config(_args: argparse.Namespace) -> None:
    settings = get_settings()
    print(load_config(settings.config_path).model_dump_json(indent=2))


def cmd_ledger(_args: argparse.Namespace) -> None:
    engine = _engine()
    try:
        budget = ledger.read_budget(engine.store, engine.provider.name, engine.config.ledger)
        print(
            f"{budget.provider}: {budget.bits_total:.2f} / {budget.budget_bits:.0f} bits "
            f"({budget.remaining_bits:.2f} remaining)"
        )
        print(
            "note: the CLI uses a fresh in-memory store; query the running proxy at "
            "GET /sentinia/ledger for live totals."
        )
    finally:
        engine.close()


def cmd_session(args: argparse.Namespace) -> None:
    engine = _engine()
    try:
        row = engine.store.get("sessions", args.session_id)
        print(row if row else f"session '{args.session_id}' not found")
    finally:
        engine.close()


def main() -> None:
    parser = argparse.ArgumentParser(prog="sentiniactl", description="Sentinia operator CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("status", help="show active configuration").set_defaults(func=cmd_status)

    config_p = sub.add_parser("config", help="show resolved config")
    config_sub = config_p.add_subparsers(dest="action", required=True)
    config_sub.add_parser("show").set_defaults(func=cmd_config)

    ledger_p = sub.add_parser("ledger", help="show bit budgets")
    ledger_sub = ledger_p.add_subparsers(dest="action", required=True)
    ledger_sub.add_parser("show").set_defaults(func=cmd_ledger)

    session_p = sub.add_parser("session", help="inspect a session")
    session_p.add_argument("session_id")
    session_p.set_defaults(func=cmd_session)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
