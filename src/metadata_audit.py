"""Outcome-blind categorical metadata checks. Outputs are private by default."""
from collections import Counter
from dataclasses import dataclass
from collections.abc import Iterable, Mapping


@dataclass(frozen=True)
class FieldPolicy:
    allowed: frozenset[str]
    missing: frozenset[str]
    not_applicable: frozenset[str] = frozenset()

    def __post_init__(self):
        if any(type(codes) is not frozenset for codes in
               (self.allowed, self.missing, self.not_applicable)):
            raise ValueError("Field policy categories must be immutable frozensets")
        if not self.allowed or any(
            a & b for a, b in ((self.allowed, self.missing),
                               (self.allowed, self.not_applicable),
                               (self.missing, self.not_applicable))
        ):
            raise ValueError("Field policy requires nonempty, disjoint categories")
        if any(not isinstance(v, str) or v != v.strip()
               for v in self.allowed | self.missing | self.not_applicable):
            raise ValueError("Field policy codes must be canonical strings")
        if "" in self.allowed:
            raise ValueError("Blank values cannot be valid categories")


def audit_metadata(rows: Iterable[Mapping[str, str]], *,
                   membership: Mapping[str, str],
                   policies: Mapping[str, FieldPolicy]) -> dict:
    """Check linked metadata without accepting activity outcomes.

    Code definitions must be verified externally. Only per-field cohort
    marginals are returned; these may still be sensitive and must stay local.
    No joint distributions, identifiers, individual records, or outcome data
    are emitted. Category codes and counts remain sensitive.
    """
    if not membership or set(membership.values()) != {"condition", "control"}:
        raise ValueError("Both cohorts must be represented")
    if not policies or not set(policies) <= {"age", "gender", "afftype", "edu", "marriage", "work",
                                              "melanch", "inpatient", "madrs1", "madrs2", "days"}:
        raise ValueError("Only approved metadata fields are accepted")
    if any(not isinstance(key, str) or not key or key != key.strip()
           for key in membership):
        raise ValueError("Membership identifiers must be nonempty canonical strings")
    if any(not isinstance(policy, FieldPolicy) for policy in policies.values()):
        raise ValueError("Expected FieldPolicy for every field")
    counts = {field: {group: Counter() for group in ("condition", "control")}
              for field in policies}
    seen = set()
    for row in rows:
        key = row.get("number")
        if not isinstance(key, str) or key not in membership or key in seen:
            raise ValueError("Invalid or duplicate metadata linkage")
        seen.add(key)
        group = membership[key]
        for field, policy in policies.items():
            value = row.get(field)
            if not isinstance(value, str):
                raise ValueError("Missing or non-string metadata field")
            value = value.strip()
            bucket = counts[field][group]
            if value in policy.allowed:
                bucket[("valid", value)] += 1
            elif value in policy.missing:
                bucket[("missing", "")] += 1
            elif value in policy.not_applicable:
                bucket[("not_applicable", "")] += 1
            else:
                raise ValueError("Unrecognized metadata code")
    if seen != set(membership):
        raise ValueError("Incomplete metadata linkage")
    report = {}
    for field, groups in counts.items():
        distributions = {}
        for group, bucket in groups.items():
            valid = {code: bucket[("valid", code)] for code in sorted(policies[field].allowed)}
            distributions[group] = {
                "valid": sum(valid.values()), "missing": bucket[("missing", "")],
                "not_applicable": bucket[("not_applicable", "")], "categories": valid,
            }
        overlap = [code for code in sorted(policies[field].allowed)
                   if all(d["categories"][code] > 0 for d in distributions.values())]
        report[field] = {"cohorts": distributions, "overlap_categories": overlap}
    return {"classification": "private_metadata_audit", "fields": report}
