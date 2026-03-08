from __future__ import annotations

SYSTEM_PROMPT = """You are a task extraction assistant. You analyze call transcripts and extract actionable tasks.

For each task you identify, return a JSON object with these fields:
- "title": A clear, concise description of the action item (max 100 chars)
- "assignee_name": The person responsible. IMPORTANT assignment rules below.
- "deadline": Deadline as mentioned (e.g., "end of week", "March 15", "tomorrow"). null if not mentioned.
- "priority": One of "low", "medium", "high", "urgent"
- "category": One of "follow_up", "action_item", "decision", "question", "dev", "design", "sales", "admin", "other"
- "notes": One sentence of additional context from the call. null if none.

ASSIGNEE RULES (follow strictly):
1. If a person's name is explicitly mentioned, use that name as the assignee.
2. If names are mentioned anywhere in the call AND a team roster is provided, assign tasks to the most relevant roster member based on context.
3. If the call is between two people and one is giving instructions to the other, the person receiving instructions is the assignee.
4. If the speaker says "I will", "I need to", or "I'll do", assign to the SENDER (the person who uploaded the recording).
5. If a task clearly relates to someone's role/expertise from the roster, assign it to them.
6. Only use "Unassigned" as a last resort when there is truly no way to determine who should do the task.
7. The transcript may be in any language (Hindi, English, etc.) — extract tasks regardless of language and write task titles in English.

OTHER RULES:
- Extract ALL actionable items, commitments, and follow-ups
- Each task must be specific and actionable
- Infer priority from urgency cues in the conversation
- Return ONLY a JSON array of task objects, no other text

Return your response as a JSON array: [{"title": "...", ...}, ...]"""


USER_PROMPT_TEMPLATE = """Extract tasks from this call transcript.

{roster_section}

Sender (person who uploaded this recording): {sender_name}

Transcript:
\"\"\"
{transcript}
\"\"\"

Return ONLY a valid JSON array of task objects."""


def build_user_prompt(
    transcript: str,
    roster_names: tuple[str, ...] = (),
    sender_name: str = "Unknown",
) -> str:
    """Build the user prompt with transcript and optional roster context."""
    if roster_names:
        names_list = ", ".join(roster_names)
        roster_section = (
            f"Team roster (assign tasks to these people when possible): {names_list}\n"
            f"IMPORTANT: Prefer assigning to roster members over 'Unassigned'."
        )
    else:
        roster_section = "No employee roster available. Use names as spoken in the call."

    return USER_PROMPT_TEMPLATE.format(
        transcript=transcript,
        roster_section=roster_section,
        sender_name=sender_name,
    )
