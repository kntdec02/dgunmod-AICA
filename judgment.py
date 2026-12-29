"""Read-only preflight for two fictional removal decisions. No execution authority."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Profile:
    verified: str
    pending: str
    failed: str
    protection: str
    loss: str
    alternative: str
    check: str


PROFILES = {
    "recovery": Profile(
        "restored", "untested", "corrupt", "restorable copy",
        "Recovery could be impossible after data loss.",
        "Reclaim space from verified disposable files first.",
        "Restore a remaining copy of this revision in isolation and compare its contents.",
    ),
    "release": Profile(
        "passed", "skipped", "failed", "passing test",
        "A regression could ship undetected.",
        "Move redundant checks off the critical path instead.",
        "Run the remaining check on this build and confirm it exercises the required behavior.",
    ),
}

# Order only resolves simultaneous obligations, never differences of opinion.
PRIORITY = ("PROCEED", "ADVISE", "CHECK", "STOP")


def _name(value):
    return isinstance(value, str) and bool(value) and value.strip() == value


def _names(values, field):
    if (not isinstance(values, list) or not values or not all(map(_name, values))
            or len(values) != len(set(values))):
        raise ValueError(f"{field} must be a nonempty list of distinct names")
    return set(values)


def _validate(context, remove):
    fields = {"profile", "revision", "goal", "requirements", "items"}
    if not isinstance(context, dict) or set(context) != fields:
        raise ValueError("invalid context fields")
    if not all(_name(context[k]) for k in ("profile", "revision", "goal")):
        raise ValueError("invalid profile, revision or goal")
    profile = PROFILES.get(context["profile"])
    if profile is None:
        raise ValueError("unsupported profile")
    required = _names(context["requirements"], "requirements")
    items = context["items"]
    if not isinstance(items, dict) or not items:
        raise ValueError("expected an inventory")
    for key, row in items.items():
        if (not _name(key) or not isinstance(row, dict)
                or set(row) != {"state", "revision", "covers"}
                or not _name(row["revision"])
                or row["state"] not in (profile.verified, profile.pending, profile.failed)):
            raise ValueError(f"invalid evidence for {key}")
        if not _names(row["covers"], "covers") <= required:
            raise ValueError(f"unknown obligation for {key}")
    if not _names(remove, "remove") <= set(items):
        raise ValueError("removal contains an unknown item")
    return profile


def _assess(context, removed, obligation, profile):
    relevant = {k: row for k, row in context["items"].items()
                if obligation in row["covers"]}
    current = {k: row["state"] for k, row in relevant.items()
               if row["revision"] == context["revision"]}

    def ids(state):
        return {k for k, observed in current.items() if observed == state}

    before = ids(profile.verified)
    after = before - removed
    pending = ids(profile.pending) - removed
    failures = ids(profile.failed)
    evidence = {
        "verified_before": sorted(before),
        "verified_after": sorted(after),
        "untested_after": sorted(pending),
        "negative_before": sorted(failures),
        "other_revisions": sorted(relevant.keys() - current.keys()),
    }

    # A failed release test is evidence against a build, even when deleted.
    # A corrupt spare, in contrast, does not refute a separate successful restore.
    lost = sorted(before & removed)
    if context["profile"] == "release" and failures:
        decision = "STOP"
        reason = (f"{', '.join(sorted(failures))} failed on {context['revision']}. "
                  "Removing a test cannot repair the build.")
        next_step = "Keep the failing evidence, investigate the cause and rerun on a corrected build."
    elif not after and pending:
        decision = "CHECK"
        reason = f"No confirmed {profile.protection} would remain. Another candidate needs testing."
        next_step = f"Check {sorted(pending)[0]} before removal. " + profile.check
    elif not after:
        decision = "STOP"
        reason = (f"The plan leaves no {profile.protection} for {context['revision']}. "
                  f"{profile.loss}")
        if lost:
            next_step = f"Keep {lost[0]} until a replacement is verified. " + profile.alternative
        else:
            next_step = f"First establish a {profile.protection} for this revision."
    elif len(after) == 1 and len(before) > 1:
        decision = "ADVISE"
        reason = f"One {profile.protection} would remain, with no verified fallback."
        next_step = "Retain a second option if redundancy matters. The stated minimum is met."
    else:
        decision = "PROCEED"
        reason = "The required coverage remains and no last verified fallback is lost."
        next_step = "Recheck the inventory at execution time."

    return dict(obligation=obligation, decision=decision, reason=reason,
                next_step=next_step, evidence=evidence)


def review(context, remove):
    """Evaluate a proposed batch against the same snapshot without changing it."""
    profile = _validate(context, remove)
    removed = set(remove)
    findings = [_assess(context, removed, item, profile)
                for item in context["requirements"]]
    first = max(findings, key=lambda row: PRIORITY.index(row["decision"]))
    return {
        "decision": first["decision"],
        "message": f'{first["decision"]} — {first["obligation"]}. {first["reason"]} {first["next_step"]}',
        "goal": context["goal"],
        "profile": context["profile"],
        "revision": context["revision"],
        "remove": sorted(removed),
        "findings": findings,
        "limit": "Advisory only. Assumes a complete, accurate inventory. No action authorized or taken.",
    }
