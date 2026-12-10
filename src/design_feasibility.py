"""Private, outcome-blind categorical design feasibility checks."""
from collections import Counter
from collections.abc import Iterable, Mapping
from fractions import Fraction

from src.metadata_audit import FieldPolicy, audit_metadata


def _rank(matrix):
    """Exact elimination for a small integer indicator design."""
    if not matrix:
        return 0
    a = [[Fraction(x) for x in row] for row in matrix]
    rank = 0
    for col in range(len(a[0])):
        pivot = next((i for i in range(rank, len(a)) if a[i][col]), None)
        if pivot is None:
            continue
        a[rank], a[pivot] = a[pivot], a[rank]
        divisor = a[rank][col]
        a[rank] = [x / divisor for x in a[rank]]
        for i in range(rank + 1, len(a)):
            factor = a[i][col]
            if factor:
                a[i] = [x - factor * y for x, y in zip(a[i], a[rank])]
        rank += 1
        if rank == len(a):
            break
    return rank


def assess_design(rows: Iterable[Mapping[str, str]], *,
                  membership: Mapping[str, str],
                  policies: Mapping[str, FieldPolicy],
                  references: Mapping[str, str],
                  minimum_per_group: int = 10,
                  minimum_residual_df: int = 10,
                  minimum_per_shared_stratum: int = 1) -> dict:
    """Check a proposed additive indicator design, without reading outcomes.

    Thresholds are provisional screening rules, not power or privacy guarantees.
    minimum_per_shared_stratum applies separately to each cohort in every
    occupied shared joint category; 1 preserves the exact-overlap-only rule.
    Results are private. Passing checks does not justify causal interpretation.
    """
    if not policies or not set(policies) <= {"age", "gender"}:
        raise ValueError("Only candidate primary covariates are supported")
    if set(references) != set(policies) or any(
        references[f] not in p.allowed for f, p in policies.items()
    ):
        raise ValueError("Specify a valid reference for every covariate")
    if any(type(n) is not int or n < 1
           for n in (minimum_per_group, minimum_residual_df, minimum_per_shared_stratum)):
        raise ValueError("Thresholds must be positive integers")
    # Retain only the explicit metadata inputs, never the outcome.
    fields = sorted(policies)
    projected = [{f: row.get(f) for f in ["number", *fields]} for row in rows]
    audit_metadata(projected, membership=membership, policies=policies)
    groups = ("condition", "control")
    strata = {g: Counter() for g in groups}
    complete = Counter()
    matrix = []
    levels = [(f, code) for f in fields
              for code in sorted(policies[f].allowed)
              if code != references[f]]
    for row in projected:
        codes = tuple(row[f].strip() for f in fields)
        if any(code not in policies[f].allowed for f, code in zip(fields, codes)):
            continue
        group = membership[row["number"]]
        complete[group] += 1
        strata[group][codes] += 1
        values = dict(zip(fields, codes))
        matrix.append([1, int(group == "condition"),
                       *(int(values[f] == code) for f, code in levels)])
    columns = 2 + len(levels)
    rank = _rank(matrix)
    shared = set(strata["condition"]) & set(strata["control"])
    supported = {g: sum(strata[g][s] for s in shared) for g in groups}
    sparse_shared = sum(
        any(strata[g][s] < minimum_per_shared_stratum for g in groups)
        for s in shared
    )
    residual_df = len(matrix) - rank
    reasons = []
    if any(complete[g] < minimum_per_group for g in groups):
        reasons.append("insufficient_complete_cases")
    if not shared:
        reasons.append("no_joint_overlap")
    elif any(supported[g] != complete[g] for g in groups):
        reasons.append("incomplete_joint_overlap")
    if sparse_shared:
        reasons.append("sparse_shared_strata")
    if rank != columns:
        reasons.append("rank_deficient_design")
    if residual_df < minimum_residual_df:
        reasons.append("insufficient_residual_df")
    return {
        "classification": "private_design_feasibility",
        "complete_cases": {g: complete[g] for g in groups},
        "excluded_cases": {g: sum(v == g for v in membership.values()) - complete[g]
                           for g in groups},
        "jointly_supported_cases": supported,
        "shared_strata_count": len(shared),
        "minimum_per_shared_stratum": minimum_per_shared_stratum,
        "sparse_shared_strata_count": sparse_shared,
        "design_columns": columns,
        "design_rank": rank,
        "residual_df": residual_df,
        "passes_screening": not reasons,
        "reasons": reasons,
    }
