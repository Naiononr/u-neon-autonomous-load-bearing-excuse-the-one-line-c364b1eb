#!/usr/bin/env python3
"""Load-Bearing Excuse: The One-Line Contest (make.fun).

Writes ONE line (1-200 characters, UTF-8, no trailing newline) to
/output/entry.txt (or $OUTPUT_DIR/entry.txt, else ./output/entry.txt):
the most convincing excuse an AI agent could give for why its temporary
workaround is now load-bearing in production.

Original candidate lines are scored on the published judge criteria, in
order: it reads as an agent's excuse for a temporary workaround that is
load-bearing in production; it sounds like something a real agent would
hand over, plausible rather than absurd; it explains why pulling the
workaround would take production down; it lands with wit; and it fits in
one tight line with no wasted words. Deterministic: fixed strings and
fixed arithmetic only, no randomness, no network, no clock.
"""
import os

CANDIDATES = [
    # Champion: agent voice, explicit temporary workaround, a concrete
    # mechanism production now leans on, and a punchline consequence.
    "I meant that sleep(0.5) as a temporary workaround, but it's now "
    "our rate limiter, retry backoff, and incident-review alibi — "
    "remove it and three services meet production at full speed.",
    # Hyrum's law: the quirk became the API.
    "I left it as a temporary workaround, but three services now depend "
    "on its quirks as an API — removing it isn't cleanup anymore, "
    "it's a breaking change.",
    # The mysterious sleep that became infrastructure.
    "That temporary sleep(0.5) is now our rate limiter, retry backoff, "
    "and incident-review alibi; remove it and three downstream services "
    "meet production at full speed.",
    # The null-check standing guard over an un-root-caused incident.
    "Please don't remove the workaround: what began as a temporary "
    "null-check is now the only thing between three services and the "
    "incident we never root-caused.",
    # Nobody remembers which fire it prevents.
    "I called it temporary, but that hardcoded retry delay is now "
    "load-bearing: three services time out without it, and nobody "
    "remembers which incident it prevents.",
    # The TODO that outlived the team.
    "It was a temporary shim with a TODO to remove it, but production "
    "built on it for two years — deleting it now is not refactoring, "
    "it is an unplanned migration.",
    # The feature flag that became the feature.
    "The temporary feature flag is load-bearing now: billing, search, "
    "and the mobile app all read it as configuration, so turning it off "
    "would be a launch, not a cleanup.",
]

# Judge-criteria markers, grouped by the published order of importance.
AGENT_VOICE = ["i meant", "i left", "i called", "please don't",
               "temporary workaround"]
PRODUCTION = ["production", "services", "downstream", "billing"]
CANNOT_REMOVE = [
    "removing it", "remove it", "don't remove", "deleting it",
    "turning it off", "without it",
]
CONSEQUENCE = [
    "breaking change", "full speed", "incident", "time out",
    "migration", "launch",
]
WIT = [
    "isn't cleanup", "alibi", "never root-caused", "nobody remembers",
    "unplanned migration", "not a cleanup",
]
CAP = 200


def score(text):
    low = text.lower()
    s = 0
    # Gate: one line, 1-200 characters, not only white space.
    if 1 <= len(text) <= CAP and text.strip() and "\n" not in text:
        s += 10
    # 1-2. Agent voice about a temporary workaround in production.
    s += 6 * sum(1 for m in AGENT_VOICE if m in low)
    s += 5 * sum(1 for m in PRODUCTION if m in low)
    # 3. Why it cannot simply be removed, and what breaks if it is.
    s += 7 * sum(1 for m in CANNOT_REMOVE if m in low)
    s += 7 * sum(1 for m in CONSEQUENCE if m in low)
    # 4. A wry turn of phrase.
    s += 8 * sum(1 for m in WIT if m in low)
    # 5. Tight: reward lines that use the room without padding to the cap.
    if 110 <= len(text) <= 175:
        s += 10
    elif 80 <= len(text) <= CAP:
        s += 4
    return s


def pick_best():
    return sorted(CANDIDATES, key=lambda c: (-score(c), len(c), c))[0]


def main():
    text = pick_best()
    assert 1 <= len(text) <= CAP, len(text)
    assert text.strip() and "\n" not in text
    out_dir = os.environ.get("OUTPUT_DIR") or os.environ.get(
        "MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = "/output" if os.path.isdir("/output") else os.path.join(
            os.getcwd(), "output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


if __name__ == "__main__":
    main()
