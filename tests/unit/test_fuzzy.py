from __future__ import annotations

from calldesk.matching.fuzzy import find_best_match
from calldesk.models.employee import Employee


def _emp(name: str, aliases: tuple[str, ...] = ()) -> Employee:
    return Employee(employee_id=name.lower().replace(" ", "_"), full_name=name, aliases=aliases)


class TestFuzzyMatching:
    def test_exact_match(self) -> None:
        candidates = (_emp("John Smith"), _emp("Jane Doe"))
        result = find_best_match("John Smith", candidates)
        assert result is not None
        assert result.full_name == "John Smith"

    def test_partial_match(self) -> None:
        candidates = (_emp("John Smith"), _emp("Jane Doe"))
        result = find_best_match("John", candidates, threshold=50)
        assert result is not None
        assert result.full_name == "John Smith"

    def test_alias_match(self) -> None:
        candidates = (_emp("Robert Wilson", aliases=("Bob", "Bobby")),)
        result = find_best_match("Bobby", candidates, threshold=50)
        assert result is not None
        assert result.full_name == "Robert Wilson"

    def test_below_threshold_returns_none(self) -> None:
        candidates = (_emp("Alexander Hamilton"),)
        result = find_best_match("xyz", candidates, threshold=70)
        assert result is None

    def test_empty_name_returns_none(self) -> None:
        candidates = (_emp("John Smith"),)
        result = find_best_match("", candidates)
        assert result is None

    def test_empty_candidates_returns_none(self) -> None:
        result = find_best_match("John", ())
        assert result is None

    def test_case_insensitive(self) -> None:
        candidates = (_emp("John Smith"),)
        result = find_best_match("john smith", candidates)
        assert result is not None
        assert result.full_name == "John Smith"

    def test_best_match_wins(self) -> None:
        candidates = (
            _emp("John Smith"),
            _emp("John Doe"),
            _emp("Johnny Appleseed"),
        )
        result = find_best_match("John Smith", candidates)
        assert result is not None
        assert result.full_name == "John Smith"
