#!/usr/bin/env python3
"""Fail if the public legal pages drift from the current NoMark app facts."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
PRIVACY = (ROOT / "privacy.html").read_text(encoding="utf-8")
SUPPORT = (ROOT / "support.html").read_text(encoding="utf-8")
TERMS = (ROOT / "terms.html").read_text(encoding="utf-8")
INDEX = (ROOT / "index.html").read_text(encoding="utf-8")
PAGES = {
    "privacy.html": PRIVACY,
    "support.html": SUPPORT,
    "terms.html": TERMS,
    "index.html": INDEX,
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
    ],
    "terms.html": [
        PUBLISHER,
        CONTACT,
        "does not add affiliate tracking parameters",
        "delete your account in the app",
        "December 23, 2026",
    ],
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

    if errors:
        sys.stderr.write("\n".join(errors) + "\n")
        return 1
    print("legal pages match the current app facts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
