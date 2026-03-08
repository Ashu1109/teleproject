from __future__ import annotations

from rapidfuzz import fuzz

from calldesk.models.employee import Employee


def find_best_match(
    name: str,
    candidates: tuple[Employee, ...],
    threshold: int = 70,
) -> Employee | None:
    """Find the best fuzzy match for a name against employee candidates.

    Returns the best matching employee above the threshold, or None.
    """
    if not name or not candidates:
        return None

    name_lower = name.lower().strip()
    best_match: Employee | None = None
    best_score: float = 0.0

    for employee in candidates:
        # Check full name
        score = fuzz.token_sort_ratio(name_lower, employee.full_name.lower())

        # Check aliases
        for alias in employee.aliases:
            alias_score = fuzz.token_sort_ratio(name_lower, alias.lower())
            score = max(score, alias_score)

        if score > best_score and score >= threshold:
            best_score = score
            best_match = employee

    return best_match
