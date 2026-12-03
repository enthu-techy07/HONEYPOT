"""Deterministic session-level feature extraction for Cowrie-format logs."""
from __future__ import annotations

from datetime import datetime
from typing import Any
import pandas as pd

RECON_TOKENS = ("whoami", "uname", "id", "/etc/passwd", "lscpu", "ip a", "ps aux", "df -h")
DOWNLOAD_TOKENS = ("wget", "curl", "tftp", "http://", "https://")
PERSIST_TOKENS = ("cron", "authorized_keys", "systemctl", "@reboot", ".service")

FEATURE_COLUMNS = [
    "total_events",
    "failed_logins",
    "login_success",
    "failed_to_total_ratio",
    "command_count",
    "unique_command_count",
    "unique_command_ratio",
    "recon_cmd_count",
    "download_cmd_count",
    "persistence_cmd_count",
    "has_url_indicator",
    "duration_seconds",
    "events_per_second",
]


def _parse_ts(ts_str: str) -> datetime | None:
    if not ts_str:
        return None
    try:
        return datetime.fromisoformat(str(ts_str).replace("Z", "+00:00"))
    except ValueError:
        return None


def group_events_to_sessions(events: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Group flat Cowrie-format event records (raw or anonymized) by session ID."""
    grouped: dict[str, list[dict[str, Any]]] = {}
    for ev in events:
        sid = str(ev.get("session") or ev.get("session_id") or "unknown")
        grouped.setdefault(sid, []).append(ev)

    sessions: list[dict[str, Any]] = []
    for sid, evs in grouped.items():
        evs_sorted = sorted(evs, key=lambda e: str(e.get("timestamp", "")))
        sessions.append({"session_id": sid, "events": evs_sorted})
    return sessions


def extract_session_features(session: dict[str, Any]) -> dict[str, float]:
    events = session.get("events", [])
    total_events = len(events)
    failed_logins = sum(1 for e in events if e.get("eventid") == "cowrie.login.failed")
    login_success = 1.0 if any(e.get("eventid") == "cowrie.login.success" for e in events) else 0.0

    commands = [
        str(e.get("input", "")).strip().lower()
        for e in events
        if e.get("eventid") == "cowrie.command.input" and e.get("input")
    ]
    command_count = len(commands)
    unique_command_count = len(set(commands))
    unique_command_ratio = (unique_command_count / command_count) if command_count > 0 else 0.0

    recon_cmd_count = sum(1 for c in commands if any(tok in c for tok in RECON_TOKENS))
    download_cmd_count = sum(1 for c in commands if any(tok in c for tok in DOWNLOAD_TOKENS))
    persistence_cmd_count = sum(1 for c in commands if any(tok in c for tok in PERSIST_TOKENS))
    has_url_indicator = 1.0 if any(("http://" in c or "https://" in c) for c in commands) else 0.0

    if total_events >= 2:
        t0 = _parse_ts(events[0].get("timestamp", ""))
        t1 = _parse_ts(events[-1].get("timestamp", ""))
        duration_seconds = max((t1 - t0).total_seconds(), 0.1) if (t0 and t1) else 0.1
    else:
        duration_seconds = 0.1

    return {
        "total_events": float(total_events),
        "failed_logins": float(failed_logins),
        "login_success": float(login_success),
        "failed_to_total_ratio": float(failed_logins / max(total_events, 1)),
        "command_count": float(command_count),
        "unique_command_count": float(unique_command_count),
        "unique_command_ratio": float(unique_command_ratio),
        "recon_cmd_count": float(recon_cmd_count),
        "download_cmd_count": float(download_cmd_count),
        "persistence_cmd_count": float(persistence_cmd_count),
        "has_url_indicator": float(has_url_indicator),
        "duration_seconds": float(duration_seconds),
        "events_per_second": float(total_events / duration_seconds),
    }


def sessions_to_dataframe(sessions: list[dict[str, Any]]) -> tuple[pd.DataFrame, pd.Series | None]:
    rows = [extract_session_features(s) for s in sessions]
    X = pd.DataFrame(rows, columns=FEATURE_COLUMNS)
    y = pd.Series([s["label"] for s in sessions], name="label") if sessions and "label" in sessions[0] else None
    return X, y
