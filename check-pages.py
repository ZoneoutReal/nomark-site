#!/usr/bin/env python3
"""Fail if the public legal pages drift from the current NoMark app facts."""

from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parent
PRIVACY = (ROOT / "privacy.html").read_text(encoding="utf-8")
SUPPORT = (ROOT / "support.html").read_text(encoding="utf-8")
TERMS = (ROOT / "terms.html").read_text(encoding="utf-8")
INDEX = (ROOT / "index.html").read_text(encoding="utf-8")
REQUESTS = (ROOT / "requests.html").read_text(encoding="utf-8")
BOARD = json.loads((ROOT / "store-requests.json").read_text(encoding="utf-8"))
PAGES = {
    "privacy.html": PRIVACY,
    "support.html": SUPPORT,
    "terms.html": TERMS,
    "index.html": INDEX,
    "requests.html": REQUESTS,
}

CONTACT = "totemworks@mail.grokbot.com"
PUBLISHER = "Totem Works Studio, LLC"
CATALOG_HOST = "nomark-catalog.totemworks.workers.dev"

REQUIRED = {
    "privacy.html": [
        PUBLISHER,
        CONTACT,
        CATALOG_HOST,
        "Cloudflare",
        "Supabase",
        "Scan uses the camera",
        "Delete Account",
        "does not add affiliate tracking parameters",
        "no third-party analytics",
        "Sign in with Apple",
        "size profiles",
        "December 23, 2026",
        "store request",
        "hashed account identifier",
        "never shows who asked",
    ],
    "support.html": [
        PUBLISHER,
        CONTACT,
        "Delete Account",
        "Scan tab uses the camera",
        "does not add affiliate tracking",
        "catalog host on Cloudflare",
        "Sign in with Apple",
        "does not send remote push notifications",
        "Request a store",
        "requests.html",
    ],
    "terms.html": [
        PUBLISHER,
        CONTACT,
        "does not add affiliate tracking parameters",
        "delete your account in the app",
        "December 23, 2026",
        "does not promise that a requested store will be added",
    ],
    "requests.html": [
        PUBLISHER,
        CONTACT,
        "store-requests.json",
        "never shows who asked",
        "Requested",
        "Reviewing",
        "Feasible",
        "In progress",
        "Live",
        "Not possible",
    ],
}

PUBLIC_BOARD_KEYS = {"domain", "status", "reason", "request_count", "updated_at"}
PUBLIC_BOARD_STATUSES = {
    "requested",
    "reviewing",
    "feasible",
    "in_progress",
    "live",
    "not_possible",
}
PERSONAL_BOARD_KEYS = {
    "email",
    "user_id",
    "requester_hash",
    "device",
    "phone",
}
HTML_PERSONAL_MARKERS = {
    "requester_hash",
    "user_id",
}

FORBIDDEN = {
    "privacy.html": [
        "does not access your contacts, location, photos, microphone, or camera",
        "product price data the app displays",
        "To delete your account and all data linked to it, email",
        "does not ask for your name",
    ],
    "support.html": [
        "Account:</strong> email",
        "using your email address and a password, keeps your watchlist",
    ],
}

PERSONAL_MARKERS = [
    "street",
    "avenue",
]


def main() -> int:
    errors: list[str] = []
    for name, html in PAGES.items():
        if PUBLISHER not in html:
            errors.append(f"{name} is missing the studio publisher")
        if name != "index.html" and CONTACT not in html:
            errors.append(f"{name} is missing the support contact")
        lowered = html.lower()
        for marker in PERSONAL_MARKERS:
            if marker in lowered:
                errors.append(f"{name} contains a street-address marker: {marker}")

    for name, needles in REQUIRED.items():
        html = PAGES[name]
        for needle in needles:
            if needle not in html:
                errors.append(f"{name} is missing required text: {needle}")

    for name, needles in FORBIDDEN.items():
        html = PAGES[name]
        for needle in needles:
            if needle in html:
                errors.append(f"{name} still contains stale text: {needle}")

    errors.extend(board_errors(BOARD, REQUESTS))

    if errors:
        sys.stderr.write("\n".join(errors) + "\n")
        return 1
    print("legal pages match the current app facts")
    return 0


def board_errors(board: object, html: str) -> list[str]:
    errors: list[str] = []
    lowered = html.lower()
    for key in HTML_PERSONAL_MARKERS:
        if key in lowered:
            errors.append(f"requests.html mentions a personal field: {key}")
    if not isinstance(board, dict) or set(board) != {"stores"}:
        errors.append("store-requests.json must be an object with only a stores array")
        return errors
    stores = board["stores"]
    if not isinstance(stores, list):
        errors.append("store-requests.json stores must be an array")
        return errors
    for index, row in enumerate(stores):
        if not isinstance(row, dict):
            errors.append(f"store-requests.json row {index} is not an object")
            continue
        keys = set(row)
        extra = keys - PUBLIC_BOARD_KEYS
        missing = PUBLIC_BOARD_KEYS - keys
        personal = keys & PERSONAL_BOARD_KEYS
        if extra:
            errors.append(f"store-requests.json row {index} has extra keys: {sorted(extra)}")
        if missing:
            errors.append(f"store-requests.json row {index} is missing keys: {sorted(missing)}")
        if personal:
            errors.append(f"store-requests.json row {index} has personal keys: {sorted(personal)}")
        status = row.get("status")
        if status not in PUBLIC_BOARD_STATUSES:
            errors.append(f"store-requests.json row {index} has invalid status: {status}")
        domain = row.get("domain")
        if not isinstance(domain, str) or domain != domain.strip().lower() or "." not in domain:
            errors.append(f"store-requests.json row {index} has an invalid domain")
        count = row.get("request_count")
        if not isinstance(count, int) or count < 0:
            errors.append(f"store-requests.json row {index} has an invalid request_count")
    return errors


if __name__ == "__main__":
    raise SystemExit(main())
