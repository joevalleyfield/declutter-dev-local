from __future__ import annotations

import argparse
import json
from typing import Any

from .project_boundary import resolve_project_boundary
from .recommendations import build_recommendation_preview, MODES


def classify_boundary_confidence(confidence: float) -> dict[str, Any]:
    if confidence >= 0.9:
        return {
            "band": "high",
            "action": "auto_accept",
            "requires_confirmation": False,
            "message": "boundary confidence high",
        }
    if confidence >= 0.75:
        return {
            "band": "medium",
            "action": "accept_with_notice",
            "requires_confirmation": False,
            "message": "boundary confidence medium",
        }
    if confidence >= 0.6:
        return {
            "band": "low",
            "action": "confirm_before_apply",
            "requires_confirmation": True,
            "message": "boundary confidence low; confirmation required before apply",
        }
    return {
        "band": "very_low",
        "action": "require_explicit_path",
        "requires_confirmation": True,
        "message": "boundary confidence very low; provide explicit path",
    }


def build_mode_preview(mode: str, path: str | None = None) -> dict[str, Any]:
    if mode not in MODES:
        raise ValueError(f"error=unknown_mode:{mode}")

    boundary = resolve_project_boundary(path)
    preview = build_recommendation_preview(boundary.boundary_path, mode)
    confidence_policy = classify_boundary_confidence(boundary.confidence)
    return {
        "mode": mode,
        "boundary_path": boundary.boundary_path,
        "confidence": boundary.confidence,
        "rationale": boundary.rationale,
        "confidence_band": confidence_policy["band"],
        "boundary_action": confidence_policy["action"],
        "requires_confirmation": confidence_policy["requires_confirmation"],
        "boundary_message": confidence_policy["message"],
        "recommendation_preview": preview,
    }


def render_human(payload: dict[str, Any]) -> str:
    preview = payload["recommendation_preview"]
    lines = [
        f"mode={payload['mode']}",
        f"boundary_path={payload['boundary_path']}",
        f"confidence={payload['confidence']}",
        f"confidence_band={payload['confidence_band']}",
        f"boundary_action={payload['boundary_action']}",
        f"requires_confirmation={payload['requires_confirmation']}",
        f"rationale={payload['rationale']}",
        f"boundary_message={payload['boundary_message']}",
        f"recommendation_count={len(preview['recommendations'])}",
    ]

    for rec in preview["recommendations"]:
        lines.append(
            f"recommendation={rec['action']}\tcategory={rec['category']}\tstrictness={rec['strictness']}\tcommand={rec['command']}"
        )

    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="mode", description="Mode-driven project preview")
    parser.add_argument("mode", help="minimal|aggressive|zero")
    parser.add_argument("path", nargs="?", default=None, help="Optional project path")
    parser.add_argument("--json", action="store_true", help="Emit JSON")
    parser.add_argument("--apply", action="store_true", help="Reserved for future apply mode")
    args = parser.parse_args(argv)

    try:
        payload = build_mode_preview(args.mode, args.path)
    except (ValueError, FileNotFoundError) as exc:
        print(str(exc))
        return 1

    if args.apply:
        print("error=mode_apply_not_enabled")
        return 1

    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(render_human(payload), end="")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
