# Council message shapes

Every participant returns JSON only, with no prose before or after it. Keep each answer to roughly 600–1,000 words of content.

## Round 1 instruction (send to every participant)

```text
You are panelist {ID}, giving your opening proposal to a panel of AI models. Work independently: do not guess what
other participants will say. Refer to participants only as M1, M2, ... Return JSON only,
matching the shape below. Restate the problem, give your best approach, and be explicit
about assumptions, trade-offs, risks and what a summariser could easily miss.

{contents of packet.md}
```

```json
{
  "id": "M2",
  "problem_restated": "string",
  "proposal": {
    "summary": "string",
    "steps": ["string"],
    "why_this_over_alternatives": "string"
  },
  "alternatives_rejected": [{ "option": "string", "reason": "string" }],
  "assumptions": ["string"],
  "risks": [{ "risk": "string", "likelihood": "low|medium|high", "mitigation": "string" }],
  "open_questions": ["string"],
  "easy_to_miss": ["string"]
}
```

## Moderator state (written by M1 after round 1)

```json
{
  "approaches": [{ "name": "string", "summary": "string", "proposed_by": ["M1"] }],
  "agreements": ["string"],
  "disagreements": [
    { "topic": "string", "positions": [{ "held_by": ["M2"], "position": "string" }] }
  ],
  "open_questions": ["string"],
  "flagged_as_easy_to_miss": [{ "by": "M3", "item": "string" }]
}
```

## Round 2 instruction

```text
You are {ID} in round 2. Below are the task packet, a neutral moderator state, and your
own round-1 answer. Critique the state: which approaches survive, which fail and why, what
the state misrepresents or omits, and whether your own position changed. JSON only.
```

```json
{
  "id": "M2",
  "assessments": [{ "approach": "string", "verdict": "strong|viable|weak|fails", "reason": "string" }],
  "state_errors_or_omissions": ["string"],
  "position_changed": { "changed": true, "how": "string", "why": "string" },
  "new_risks": ["string"],
  "what_the_state_might_still_be_missing": ["string"]
}
```

## Round 3 (convergence, optional)

```json
{
  "id": "M2",
  "ranked_recommendations": [{ "rank": 1, "option": "string", "conditions": "string" }],
  "remaining_disagreements": [{ "with": "M3", "topic": "string", "what_would_settle_it": "string" }],
  "failure_modes_to_watch": ["string"]
}
```
