"""Outcome-blind within-condition subgroup screen; all outputs are private.

No archive loading, outcomes, model fitting, diagnosis assignment or release
authorization. Policies and eligible identifiers must be verified externally.
"""
from collections import Counter
from collections.abc import Iterable, Mapping

from src.metadata_audit import FieldPolicy


def assess_diagnosis_contrast(
    rows: Iterable[Mapping[str, str]], *,
    membership: Mapping[str, str],
    eligible_condition_ids: frozenset[str],
    policy: FieldPolicy,
    control_placeholders: frozenset[str],
    target_codes: tuple[str, str],
    minimum_per_target: int,
) -> dict:
    """Screen two prespecified, distinct categories within the condition cohort.

    The caller supplies verified coding and outcome-blind recording eligibility.
    The minimum is a sample-support rule, not a power or disclosure threshold.
    All source metadata rows must link exactly once, including excluded rows.
    Controls are checked against a separate placeholder policy, never assigned
    a diagnosis. No automatic pooling, recoding, or alternative contrast.
    """
    if not membership or set(membership.values()) != {"condition", "control"}:
        raise ValueError("Both cohorts must be represented")
    if any(not isinstance(key, str) or not key or key != key.strip()
           for key in membership):
        raise ValueError("Invalid membership identifier")
    if not isinstance(policy, FieldPolicy):
        raise ValueError("Expected verified condition FieldPolicy")
    if (type(control_placeholders) is not frozenset or not control_placeholders
            or any(not isinstance(code, str) or code != code.strip()
                   for code in control_placeholders)
            or control_placeholders & policy.allowed):
        raise ValueError("Invalid or ambiguous control placeholder policy")
    if (type(target_codes) is not tuple or len(target_codes) != 2
            or any(not isinstance(code, str) or code not in policy.allowed
                   for code in target_codes)
            or target_codes[0] == target_codes[1]):
        raise ValueError("Specify two distinct verified condition categories")
    if type(minimum_per_target) is not int or minimum_per_target < 2:
        raise ValueError("Minimum per target must be an integer of at least two")
    condition = {key for key, group in membership.items() if group == "condition"}
    if (type(eligible_condition_ids) is not frozenset
            or not eligible_condition_ids <= condition):
        raise ValueError("Eligibility must contain only linked condition identifiers")
    seen = set()
    counts = Counter()
    for row in rows:
        key = row.get("number")
        if not isinstance(key, str) or key not in membership or key in seen:
            raise ValueError("Invalid or duplicate metadata linkage")
        seen.add(key)
        raw = row.get("afftype")
        if not isinstance(raw, str):
            raise ValueError("Missing or non-string diagnosis field")
        code = raw.strip()
        if membership[key] == "control":
            if code not in control_placeholders:
                raise ValueError("Unexpected control diagnosis field")
            continue
        if code in policy.allowed:
            category = "target_a" if code == target_codes[0] else (
                "target_b" if code == target_codes[1] else "other")
        elif code in policy.missing:
            category = "missing"
        elif code in policy.not_applicable:
            category = "not_applicable"
        else:
            raise ValueError("Unrecognized condition diagnosis code")
        if key in eligible_condition_ids:
            counts[category] += 1
    if seen != set(membership):
        raise ValueError("Incomplete metadata linkage")
    reasons = []
    if min(counts["target_a"], counts["target_b"]) < minimum_per_target:
        reasons.append("insufficient_target_support")
    if counts["not_applicable"]:
        reasons.append("eligible_condition_not_applicable")
    # Counts themselves can be sensitive; do not emit IDs or literal codes.
    return {
        "classification": "private_diagnosis_feasibility",
        "condition_received": len(condition),
        "condition_eligible": len(eligible_condition_ids),
        "condition_ineligible": len(condition - eligible_condition_ids),
        "eligible_target_a": counts["target_a"],
        "eligible_target_b": counts["target_b"],
        "eligible_other": counts["other"],
        "eligible_missing": counts["missing"],
        "eligible_not_applicable": counts["not_applicable"],
        "minimum_per_target": minimum_per_target,
        "passes_screening": not reasons,
        "reasons": reasons,
        "publication_authorized": False,
    }
