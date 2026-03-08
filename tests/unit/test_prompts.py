from __future__ import annotations

from calldesk.extraction.prompts import build_user_prompt


class TestBuildUserPrompt:
    def test_with_roster(self) -> None:
        result = build_user_prompt("Hello world", ("Alice", "Bob"))
        assert "Hello world" in result
        assert "Alice" in result
        assert "Bob" in result
        assert "Known team members" in result

    def test_without_roster(self) -> None:
        result = build_user_prompt("Some transcript")
        assert "Some transcript" in result
        assert "No employee roster" in result

    def test_empty_roster(self) -> None:
        result = build_user_prompt("Test", ())
        assert "No employee roster" in result

    def test_special_characters_in_transcript(self) -> None:
        transcript = 'He said "do it now!" & get \'results\''
        result = build_user_prompt(transcript)
        assert transcript in result
