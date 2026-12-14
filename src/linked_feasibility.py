"""Combine private timestamp coverage and primary design screening."""
from collections.abc import Mapping

from src.feasibility_coverage import assess_coverage
from src.feasibility_input import validate_metadata_input
from src.design_feasibility import assess_design


def assess_linked_feasibility(recordings, rows, *, membership: Mapping,
                              policies: Mapping, references: Mapping,
                              window_days: int, minimum_per_group: int,
                              minimum_residual_df: int,
                              minimum_per_shared_stratum: int):
    """Validate all linked inputs before screening the primary eligible subset.

    Recordings is an iterable of (identifier, timestamp-only stream) pairs,
    rather than a mapping that could silently collapse duplicate identifiers.
    All results are private; no outcome model or automatic selection.
    """
    if not policies or not set(policies) <= {"age", "gender"}:
        raise ValueError("Only primary covariate policies supported")
    if any(type(n) is not int or n < 1 for n in
           (window_days, minimum_per_group, minimum_residual_df,
            minimum_per_shared_stratum)):
        raise ValueError("Explicit positive integer thresholds required")
    rows = list(rows)
    validate_metadata_input(rows, membership=membership, policies=policies)
    if set(references) != set(policies) or any(
        references[f] not in p.allowed for f, p in policies.items()
    ):
        raise ValueError("Invalid reference categories")
    coverage = {}
    for key, stream in recordings:
        if not isinstance(key, str) or key not in membership or key in coverage:
            raise ValueError("Invalid or duplicate recording linkage")
        coverage[key] = assess_coverage(stream, window_days=window_days)
    if set(coverage) != set(membership):
        raise ValueError("Incomplete recording linkage")
    groups = ("condition", "control")
    summary = {}
    for group in groups:
        items = [c for key, c in coverage.items() if membership[key] == group]
        summary[group] = {
            "recordings": len(items),
            "primary_eligible": sum(c.primary_eligible for c in items),
            "relaxed_eligible": sum(c.relaxed_eligible_dates > 0 for c in items),
            "seven_day_eligible": sum(c.seven_day_eligible for c in items),
            "window_eligible": sum(c.window_eligible for c in items),
        }
    eligible = {key: membership[key] for key, c in coverage.items()
                if c.primary_eligible}
    reasons = []
    design = None
    if set(eligible.values()) != set(groups):
        reasons.append("missing_eligible_cohort")
    else:
        subset = [row for row in rows if row["number"] in eligible]
        design = assess_design(
            subset, membership=eligible, policies=policies,
            references=references, minimum_per_group=minimum_per_group,
            minimum_residual_df=minimum_residual_df,
            minimum_per_shared_stratum=minimum_per_shared_stratum)
        reasons.extend(design["reasons"])
    return {
        "classification": "private_linked_feasibility",
        "coverage": summary,
        "window_days": window_days,
        "design": design,
        "passes_screening": not reasons,
        "reasons": reasons,
        "publication_authorized": False,
    }
