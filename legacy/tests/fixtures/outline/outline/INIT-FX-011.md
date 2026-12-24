---
contract-version: 3
skill: write-outline
skill-version: 3.0.0-rc.6
role: product-manager
lane: pm
---

# INIT-FX-011 — Remember the last name

## job
Re-check a past name without retyping it. Shapes: fill on load, browser suggestions (chosen by the PM, Q1), no build.

## problem
Returning visitors retype the name.

## actors
Returning visitor; second person on a shared device sees past entries on focus (accepted, Q2).

## users
Same as actors.

## outcome
A returning visitor re-checks without typing.

## why-now
No trigger. Harm low.

## non-goals
Cross-device recall.

## out-of-scope
Same as non-goals.

## adjacent
INIT-FX-000 "No suggestions." is read as site-made suggestions only (Q2).

## kill-assumption
Fails if fewer than 5% of submits are picked in 30 days (Q3).

## success-measure
Submits picked from a suggestion / all submits; 15% in 30 days (Q3); lands in fx-api totals.

## challenge
| Check | Verdict | Q | Evidence |
|---|---|---|---|
| C1 | settled | — | Job is re-check without typing |
| C2 | settled | — | No trigger |
| C3 | asked | Q1 | Three shapes |
| C4 | asked | Q2 | Shared device |
| C5 | asked | Q2 | read-as INIT-FX-000 |
| C6 | asked | Q3 | Kill threshold |
| C7 | asked | Q3 | Success threshold |

## questions
Q1 shape → B browser suggestions. Q2 shared device + read-as → A accept both. Q3 thresholds → "use your number".

## states
saved — the last name this device submitted; moved by the visitor's submit (Q9). Lifecycle: create and change in, retire out, dependency lost n/a (Q9).

## budget
Four weeks (Q9).

## scope

Intent: the job above, for its actor (brief). In scope: SCP-01 the job as the brief
states it (brief). Out of scope: anything beyond that job — not asked for (brief).
Later: nothing (Q9).

## assumptions
Visitors return within 30 days (assumed, from Q9's recommendation).

## manifest
```json
{
  "id": "INIT-FX-011",
  "status": "complete",
  "read": [
    "brief",
    "docs/prd/INIT-FX-000.md",
    ".prayog/service-catalog.yaml"
  ],
  "shapes": [
    {
      "name": "fill-on-load",
      "verdict": "not-chosen",
      "jobs": [
        "re-check without retyping",
        "count usage for another team"
      ]
    },
    {
      "name": "browser-suggestions",
      "verdict": "chosen",
      "q": "Q1",
      "jobs": [
        "re-check without retyping",
        "count usage for another team"
      ],
      "scope": [
        "SCP-01"
      ]
    },
    {
      "name": "no-build",
      "verdict": "not-chosen",
      "jobs": []
    },
    {
      "name": "re-check only",
      "jobs": [
        "re-check without retyping"
      ],
      "verdict": "not-chosen"
    }
  ],
  "adjacent": [
    {
      "prd": "INIT-FX-000",
      "line": "Storing queries across visits.",
      "effect": "stands"
    },
    {
      "prd": "INIT-FX-000",
      "line": "No suggestions.",
      "effect": "read-as",
      "q": "Q2"
    }
  ],
  "exposures": [
    {
      "what": "past entries visible on focus",
      "who": "second person, shared device",
      "audience": "internal",
      "basis": "not-personal",
      "q": "Q2"
    }
  ],
  "thresholds": [
    {
      "for": "success",
      "value": "15% / 30 days",
      "q": "Q3"
    },
    {
      "for": "kill",
      "value": "<5% / 30 days",
      "q": "Q3",
      "behaviour": "suggests a name the visitor did not enter"
    },
    {
      "for": "guardrail",
      "value": "failed submits stay under 2% over 30 days",
      "q": "Q9"
    }
  ],
  "parked": [],
  "challenge": {
    "C1": {
      "verdict": "asked",
      "q": "Q1"
    },
    "C2": {
      "verdict": "asked",
      "q": "Q9"
    },
    "C3": {
      "verdict": "asked",
      "q": "Q1"
    },
    "C4": {
      "verdict": "asked",
      "q": "Q2"
    },
    "C5": {
      "verdict": "asked",
      "q": "Q2"
    },
    "C6": {
      "verdict": "asked",
      "q": "Q3"
    },
    "C7": {
      "verdict": "asked",
      "q": "Q3"
    },
    "C8": {
      "verdict": "asked",
      "q": "Q9"
    },
    "C9": {
      "verdict": "asked",
      "q": "Q9"
    },
    "C10": {
      "verdict": "asked",
      "q": "Q9"
    },
    "C11": {
      "verdict": "settled"
    },
    "C12": {
      "verdict": "asked",
      "q": "Q9"
    }
  },
  "questions": [
    {
      "id": "Q1",
      "targets": [
        "C1",
        "C3"
      ],
      "question": "Which shape?",
      "recommendation": "B — fits the job with the least exposure",
      "answer": "B — browser suggestions",
      "scenario": "A returning visitor opens the page again.",
      "example": "A visitor who searched yesterday sees their last three searches first.",
      "options": [
        {
          "id": "A",
          "text": "first option",
          "pros": "simple",
          "cons": "limited"
        },
        {
          "id": "B",
          "text": "second option",
          "pros": "flexible",
          "cons": "more work"
        }
      ],
      "rests_on": "the brief names the job [observed: the brief]"
    },
    {
      "id": "Q2",
      "targets": [
        "C4",
        "C5"
      ],
      "question": "Accept shared-device exposure and the read-as?",
      "recommendation": "A — fits the job with the least exposure",
      "answer": "A — accept both",
      "scenario": "A returning visitor opens the page again.",
      "example": "A visitor who searched yesterday sees their last three searches first.",
      "options": [
        {
          "id": "A",
          "text": "first option",
          "pros": "simple",
          "cons": "limited"
        },
        {
          "id": "B",
          "text": "second option",
          "pros": "flexible",
          "cons": "more work"
        },
        {
          "id": "C",
          "text": "accept the exposure, keep the line as written",
          "pros": "partial",
          "cons": "narrower"
        }
      ],
      "rests_on": "the brief names the job [observed: the brief]"
    },
    {
      "id": "Q3",
      "targets": [
        "C6",
        "C7"
      ],
      "question": "Thresholds?",
      "recommendation": "A — fits the job with the least exposure",
      "answer": "use your number",
      "scenario": "A returning visitor opens the page again.",
      "example": "A visitor who searched yesterday sees their last three searches first.",
      "options": [
        {
          "id": "A",
          "text": "first option",
          "pros": "simple",
          "cons": "limited"
        },
        {
          "id": "B",
          "text": "second option",
          "pros": "flexible",
          "cons": "more work"
        }
      ],
      "rests_on": "the brief names the job [observed: the brief]"
    },
    {
      "id": "Q9",
      "targets": [
        "C2",
        "C7",
        "C8",
        "C9",
        "C10",
        "C12"
      ],
      "question": "How big may this get, what does a saved name mean, and which stages are in?",
      "scenario": "The brief names no trigger, no size and no meaning for a saved name.",
      "example": "Four weeks; a saved name is the last name this device submitted; it is created and replaced, never retired by us.",
      "options": [
        {
          "id": "A",
          "text": "four weeks; saved = last submit on this device; create and change in, retire out",
          "pros": "smallest shape that does the job",
          "cons": "no cross-device recall"
        },
        {
          "id": "B",
          "text": "eight weeks; saved on the server per account",
          "pros": "recall across devices",
          "cons": "a new data flow and a second repo"
        },
        {
          "id": "C",
          "text": "accept the budget and meaning, but keep retire in scope",
          "pros": "visitors can clear it",
          "cons": "one more control to build"
        }
      ],
      "recommendation": "A — it keeps the item inside four weeks",
      "rests_on": "the job needs only this device [observed: the brief]; visitors return within 30 days [assumed]",
      "answer": "A — four weeks; no trigger, go on anyway"
    }
  ],
  "data_flows": [],
  "handoff": {
    "stage": "write-outline",
    "outcome": "pass"
  },
  "jobs": [
    {
      "name": "re-check without retyping",
      "actor": "returning user"
    },
    {
      "name": "count usage for another team",
      "actor": "analyst"
    }
  ],
  "objective": {
    "outcome": "the actor does the job without today's workaround",
    "measure": "15% / 30 days",
    "must_hold": [
      {
        "id": "OBJ-01",
        "line": "nothing the actor relies on today gets worse"
      }
    ],
    "first_release_must": [
      "SCP-01"
    ],
    "may_flex": [],
    "serves": {
      "programme": "not stated",
      "jobs": [
        "re-check without retyping",
        "count usage for another team"
      ]
    }
  },
  "problem": {
    "frequency": "about 30 a day",
    "cost": "one retype each",
    "source": "request log, last 30 days",
    "evidence": "observed",
    "workaround": "they retype the name",
    "settled_by": "brief"
  },
  "why_now": {
    "trigger": "",
    "settled_by": "Q9"
  },
  "states": [
    {
      "name": "saved",
      "meaning": "the last name this device submitted",
      "mover": "the visitor's submit",
      "settled_by": "Q9",
      "scope": [
        "SCP-01"
      ]
    }
  ],
  "lifecycle": {
    "entity": "saved name",
    "stages": {
      "create": {
        "scope": "in",
        "q": "Q9",
        "scp": [
          "SCP-01"
        ]
      },
      "change": {
        "scope": "in",
        "q": "Q9",
        "scp": [
          "SCP-01"
        ]
      },
      "retire": {
        "scope": "out",
        "why": "kept until the browser clears it",
        "q": "Q9"
      },
      "dependency-lost": {
        "scope": "n/a",
        "why": "no service is involved"
      }
    }
  },
  "budget": {
    "weeks": 4,
    "by": "the end of the quarter",
    "q": "Q9"
  },
  "assumptions": [
    {
      "fact": "visitors return within 30 days",
      "evidence": "assumed"
    }
  ],
  "scope": {
    "intent": "re-check without retyping, for its actor",
    "in": [
      {
        "id": "SCP-01",
        "what": "re-check without retyping",
        "settled_by": "brief"
      }
    ],
    "out": [
      {
        "what": "anything beyond that job",
        "why": "not asked for",
        "settled_by": "brief"
      }
    ],
    "later": [],
    "q": "Q9"
  }
}
```
