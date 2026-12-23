# PRD schema (candidate and live)

The PRD's headings and manifest, built on `prayog-skills/references/prompt-architecture.md`: the **prose** is for
people; the **manifest** declares every decision; `bin/prayog lint prd`
validates the manifest; `/run-readiness` judges whether the prose and the
manifest agree (H1) and whether the content is good.

Every section is required. A section that does not apply says **N/A** and
**why** in one line. Keep it short: a skeleton PRD can be one page.

## Sections (in this order)

| Section | Content | Judged by readiness when |
|---|---|---|
| `summary` | ≤10 lines for the decider: job, chosen shape and why, adjacent changes, `supersedes` if any, open assumptions. Written last. | Omits a reversed adjacent line or an open assumption |
| `intent` | Why this PRD exists; today vs after: **what people do today instead** (the workaround) and what changes for them. | Restates the brief's solution as the reason |
| `job` | Job to be done; shapes considered (from the outline). The problem's evidence: how often, what each occurrence costs and to whom, the source, and its status (observed / assumed / none) — carried from the outline. | Names only the brief's solution; evidence dropped or upgraded from assumed to observed |
| `why-now` | Date/trigger; harm if we do nothing. A process decision ("the PM chose this") is not a trigger. | Circular |
| `success-measure` | Counted thing, threshold, window, where the count lands. Measures an **outcome**: **an action of the actor named in this PRD**, never what the product itself did. Then the **guardrail**: what must not get worse, with its threshold and window. | An acceptance test or a system output in place of an outcome; no guardrail |
| `actors` | Who can act, including ones the brief omitted. | — |
| `capabilities` | Table: `CAP-{nn}`, capability, journeys. | — |
| `requirements` | Table: `REQ-{nn}`, CAP, condition/event, observable result, evidence (how it will be shown to hold). | No observable result |
| `journeys` | Table: `JRN-{nn}`, numbered steps, CAPs. Each step names the actor's action and what they **see**: a step that changes a state cites its `STA`, a step that shows text cites its `MSG`. | A journey of one line; a step whose outcome the reader must guess |
| `negative-paths` | Table: REQ, condition, required behaviour, **why it matters**, for error, empty, unavailable, waiting, repeat, unauthorized, partial. **Waiting** has its own visible state and a bound after which it becomes failure. | Waiting folded into failure |
| `contracts` | Table: `CTR-{nn}`, provider, consumer, logical operation, field meaning, invariants, errors — or "no new boundary" with why. A CTR defined only in a paragraph is not counted (`manifest-drift`). | Cross-repo or new data destination with no CTR |
| `nfr` | Security, reliability, performance, observability, privacy, migration/compatibility, rollback, operations: each specified or N/A with why. Every **untrusted input** (anything a user, another system or a file supplies) that is rendered, stored or forwarded states its **handling**. Every **data flow** — data kept or sent anywhere beyond the request (client storage, a server store, a log, a URL, a message to a person, a third party, another repo) — states who can see it, how long it is kept, and its **basis**. | A vague bound ("fast"); an input or a flow with no handling or basis |
| `constraints` | Hard limits, starting with the **budget**: the appetite the PM set — the total weeks the item is worth, and by when if the PM gave one (from the outline). | An appetite in anything but whole weeks |
| `non-goals` | Two lists: **Won't** — what this item does not do, with why (the outline's out-of-scope items); **Later** — what waits for a later phase, with why (the outline's later items, word for word). Then each adjacent live-PRD line with its effect. **Discovered** surface (found while drafting, beyond the scope) is named here with the `OPQ` or decision that settles it: cut, later, or brought in. | A reversed line not named; a later item written as a won't, or dropped; discovered surface drafted into the CAPs |
| `assumptions` | `ASM-{nn}`: assumption, evidence, dependent REQs, default if false, confirm-by (who, stage), status. A row that says the shape or the initiative fails without it is a kill assumption in the manifest too (`kill-drift`). | A kill the prose states and the manifest does not |
| `decisions` | `PDC-{nn}`: decision, options, chosen, **why** (a reason, never only "the brief says"), source (stage + question title). Every answered question and the promote choice. Below the D-rows, the **challenge** table (every outline check row in `ids.md`). | Promote without a reason |
| `seams` | Actor → repo → what they own. | — |
| `open-questions` | `OPQ-{nn}`: question, owner, blocking, required-by, default. Each is settled before the prd gate (readiness asks it; promote closes it); the gate refuses one still open. "None" only when spec would not guess a user-visible outcome. | Silent "None" while spec would guess |
| `states` | Table: `STA-{nn}`, state, **meaning** (what is true of the world in it), who moves it in and out, and the decision or quote that settled it. Then the primary entity's lifecycle: create, change, retire, dependency lost — each in, out with why, or n/a with why. | A state whose meaning the reader must infer; two readings of one state |
| `messages` | Table: `MSG-{nn}`, when it shows, what it tells the person — **what happened and what they can do next** (the words, or a wording rule that names both, e.g. "names the field and the limit, and says to shorten it"), the REQ. A message nobody settled waits on a blocking `user-visible` `OPQ`. Every refusal, error, empty state and wait the actor sees. "N/A — no user-facing text" with why. | "Show an error" with no words; a refusal that does not say what to do next |
| `manifest` | **Last.** One fenced `json` block (§ Manifest). | Contradicts the prose (H1, Critical) |

## Manifest

Decisions and the id graph only — never REQ text.

```json
{
  "id": "<id>", "candidate": 1, "supersedes": null,
  "read": ["docs/outline/<id>.md", "docs/prd/<other-id>.md"],
  "outline_questions": ["Q1", "Q2"],
  "ids": {
    "caps": [{"id": "CAP-01", "journeys": ["JRN-01"], "scope": ["SCP-01"]}],
    "reqs": [{"id": "REQ-01", "cap": "CAP-01", "evidence": "live", "journeys": ["JRN-01"]}],
    "journeys": ["JRN-01"],
    "contracts": [{"id": "CTR-01", "provider": "<service-a>", "consumer": "<service-b>"}],
    "open_questions": [{"id": "OPQ-01", "owner": "PM", "blocking": false, "required_by": "spec", "default": "…"}],
    "states": [{"id": "STA-01", "name": "<state>", "meaning": "<what is true in it>", "mover": "<who moves it>",
                "decision": "PDC-06"}],
    "messages": [{"id": "MSG-01", "req": "REQ-02", "text": "<what happened and what to do next: the words, or the wording rule>"}]
  },
  "problem": {"frequency": "<how often>", "cost": "<what each costs, to whom>", "source": "<where from>",
              "evidence": "observed", "workaround": "<what people do today>"},
  "budget": {"weeks": 6, "by": "<optional: a date or event>", "decision": "PDC-07"},
  "scope": {"phase": 1,
            "in": [{"id": "SCP-01", "what": "<outline scope item>"}],
            "wont": [{"what": "<item>", "why": "<why not>"}],
            "later": [{"what": "<outline later item, word for word>", "why": "<why it waits>"}],
            "discovered": [{"what": "<surface found while drafting>", "open_question": "OPQ-02"}]},
  "lifecycle": {"entity": "<primary entity>", "stages": {
    "create": {"scope": "in", "decision": "PDC-08"}, "change": {"scope": "out", "why": "…", "decision": "PDC-08"},
    "retire": {"scope": "n/a", "why": "…"}, "dependency-lost": {"scope": "in", "decision": "PDC-08"}}},
  "negative_paths": {"CAP-01": {
    "error": "REQ-02", "empty": "n/a: why", "unavailable": "REQ-02",
    "waiting": {"req": "REQ-03", "bound": "10 s"}, "repeat": "REQ-04",
    "unauthorized": "n/a: no accounts", "partial": "n/a: why"}},
  "success": {"counted_by": "actor", "counted": "…", "threshold": "…", "window": "…", "lands_in": "CTR-01",
              "guardrail": {"counted": "…", "threshold": "…", "window": "…"}},
  "data_flows": [{"data": "<what>", "from": "<actor or system>", "to": "<where it goes>",
                  "who_can_see": "<who>", "retention": "<how long>", "basis": "not-personal", "decision": "PDC-04"}],
  "untrusted_input": [{"input": "<what a user or system supplies>", "used_where": "<rendered / stored / forwarded where>",
                       "handling": "<how it is made safe>", "decision": "PDC-05"}],
  "nfr": {"areas": {"security": "specified", "reliability": "specified", "performance": "specified",
                    "observability": "specified", "privacy": "specified", "migration": "n/a",
                    "rollback": "specified", "operations": "specified"}},
  "adjacent": [{"prd": "<other-id>", "line": "quoted line", "effect": "reversed-in-part", "decision": "PDC-02"}],
  "exposures": [{"what": "…", "who": "…", "audience": "internal", "basis": "not-personal", "decision": "PDC-03"}],
  "assumptions": [{"id": "ASM-01", "evidence": "none", "kills_shape": true,
                   "kind": "fact", "confirm_by": {"who": "<role>", "stage": "readiness"}, "status": "open"}],
  "decisions": [{"id": "PDC-01", "kind": "shape", "source_stage": "outline", "q": "Q1"}],
  "challenge": {"C1": "settled", "C2": "settled", "C3": "asked", "C4": "asked", "C5": "asked", "C6": "asked",
                "C7": "asked", "C8": "asked", "C9": "asked", "C10": "asked", "C11": "settled", "C12": "asked"},
  "promote": null,
  "handoff": {"stage": "write-prd", "outcome": "pass"}
}
```

| Key | Values and rule |
|---|---|
| `candidate` | the candidate `n`; `null` on the live PRD (must match frontmatter) |
| `returned` | how many times a major judgement returned the promoted PRD as candidate 1 (omit before the first return); candidate 2 and the evaluation written after a return carry candidate 1's, and one that does not is an earlier pass's (`superseded-candidate`, `superseded-evaluation`). A returned candidate 1 leaves no live PRD (`returned-live-left`) |
| `supersedes` | the item id (`{id}`) of the PRD this one replaces, or `null` (must match frontmatter); a revision's PRD names the item before it (`prayog-skills/references/ids.md` § Revisions) |
| `read` | every file read: `brief`, own outline, live `docs/prd/*.md`, own candidates and readiness papers, other in-flight candidates (conflicts only), `.prayog/service-catalog*.yaml` |
| `outline_questions` | every question id in the outline manifest; each becomes a decision with that `q` (`[]` with no outline) |
| `ids.*` | exactly the ids defined in the prose tables (`manifest-drift`); every CAP has ≥1 REQ and ≥1 journey |
| `reqs[].evidence` | how the requirement will be shown to hold, in the team's words (a test, a run on the target, a measurement, an inspection) |
| `negative_paths.{CAP}.{category}` | a REQ id or `n/a: <why>`; `waiting` is `{req, bound}` or `n/a: <why>` |
| `success.counted_by` | `actor` (required) / `system` (fails) |
| `success.lands_in` | a defined CTR id, or `pm-notes` |
| `success.guardrail` | `{counted, threshold, window}` from the outline's guardrail threshold (`missing-guardrail`) |
| `problem` | the outline's `problem`, carried: `frequency`, `cost`, `source`, `evidence`, `workaround` (`problem-lost`). Evidence other than `observed` is also an `ASM` |
| `budget` | the appetite carried from the outline: `weeks` (the total whole weeks the item is worth), `calendar` (an ISO week range) and `by` (a date or event) only if the PM gave them, and the `decision` (kind `budget`) that set it (`missing-budget`, `malformed-weeks`); no estimate is ever checked against it, and it never names repos (`repos-in-pm-lane`) |
| `objective` | the outline's objective, word for word (`prayog-skills/references/objective.md`): `outcome`, `measure`, `must_hold[]` (`OBJ` ids), `first_release_must[]` (each in `scope.in`), `may_flex[]`, `serves` (`missing-objective`, `objective-outside-scope`). It is the PM's: a candidate that differs from the outline's, or a candidate 2 whose objective is not candidate 1's, is refused (`objective-changed`) |
| `scope` | One phase per PRD: `phase`, `in[]` (the outline's `SCP` ids), `wont[]` and `later[]` (each `what`, `why`) (`missing-scope`). A candidate carries every outline `SCP` id and every outline later item word for word (`scope-lost`). Never repos: where the work lands is the design lane's (`repos-in-pm-lane`). `discovered[]`: surface beyond the scope, each `what`, and either `choice` (`cut` / `later` / `bring-in`, contract `scope_choice`) with a `scope-change` decision or, on a candidate, the `open_question` readiness asks (`undecided-scope`) |
| `ids.caps[].scope` | the `SCP` ids the CAP serves, each in `scope.in` (`in-scope-only`) |
| `ids.states[]` | `id`, `name`, `meaning`, `mover`, and either `settled_by: brief` or a `decision` of kind `domain-state`. A state the outline did not settle: on a candidate, name the `open_question` readiness asks (no decision); the live PRD names the decision (`undecided-state`) |
| `ids.open_questions[]` | `id`, `owner`, `blocking`, `required_by`, `default`; a question about wording alone is never `blocking` (its default is folded, no owner question is spent on copy); an `OPQ` an owner's item waits on also names that item's decision `kind` (`exposure`, `data-flow`, `adjacent-change`; any contract kind for an untrusted input) — the kind readiness asks it as (`bad-pending`) |
| `user_facing` | `false` when no actor is a person (only systems call or read it): `messages` is then `[]` and R16 is N/A (`message-without-user`); a system actor's journey is its inputs and outputs. Omit it (or `true`) otherwise |
| `ids.messages[]` | `id`, `req` (a defined REQ), `text`: what happened and what to do next (the words, or the wording rule). On a candidate, a message nobody settled names `open_question` instead: an `OPQ` of kind `user-visible` with `blocking: true` (`unsettled-message`) |
| `lifecycle` | `entity` and each `lifecycle_stage`: `scope` `in` / `out` / `n/a`; `out` and `n/a` say `why`; `in` / `out` name a `scope` decision (a candidate may name an `open_question` instead) (`undecided-stage`). A shape with no durable entity carries `{"entity": null, "why": "…"}` from the outline: no stages, no `STA` (`state-without-entity`), and R17 is N/A |
| `data_flows[]` | every **data flow** beyond the request; `[]` when none. `to`: where the data goes, in the team's words (a store, a log, a device's flash, a third party). `basis`: the basis for holding it, in the words the programme's rules use, or `not-personal`. `who_can_see` and `retention` are filled. Each names its `decision` — a PM decision (`outline` or `readiness` with a `q`); a flow the outline never decided names, on a candidate, the typed `open_question` readiness asks instead (`data-flow-undecided`) |
| `untrusted_input[]` | every **untrusted input** that is rendered, stored or forwarded; `[]` when none. `handling`: how it is made safe, in the team's words (escaped, validated, rejected, a frame checksum). Each names its `decision` (on a candidate, or the typed `open_question`) |
| `nfr.areas.*` | `specified` / `n/a` |
| `adjacent[].effect` | `stands` / `reversed` / `reversed-in-part` / `amended` / `read-as` / `replaced`; anything but `stands` names its `decision` — a PM decision (`outline` or `readiness` with a `q`), or on a candidate the typed `open_question`. Candidate 2 records such decisions with `source_stage: write-prd-red` until readiness asks the PM |
| `exposures[]` | anything the shape lets someone see or send that they did not enter. `audience` (against who entered it): `same` / `internal` / `external` / `public`. `basis` as for data flows (`not-personal` when no personal data is shown). `who` says who in words. Each names its `decision` — a PM decision (`outline` or `readiness` with a `q`), or on a candidate the typed `open_question` |
| `red_team` | (candidate 2, written by `/write-prd-red`) the red team's record: `{verdict, attacks: [{claim, attack, holds?}], why}`. `verdict`: `rival` / `no-rival` (`red_team_verdict`). Each attack's `claim` names the candidate 1 id it attacks (`unanchored-attack`); `attack` is the attack on that claim's strongest form. A rival meets candidate 1's objective (`objective-changed`) with a shape that differs from candidate 1's — an item added, dropped or changed, or a shape decision of its own — never only its wording (`same-shape`); one that breaks a `must_hold` line is invalid. A `no-rival` record is the manifest alone and shows the attacks that failed: at least `steps.write-prd-red.red-team.no-rival-min-attacks`, each with `holds`, why the claim held (`thin-no-rival`). `why`: how the rival's shape differs from candidate 1's (the cost of candidate 1 it removes, optionally), or why no shape is stronger (`red-team-unattacked`) |
| `reopens` | (candidate n > 1) `[{ref, why}]`: `ref` the id (`ASM-nn`, `PDC-nn`, never a question label) of what an earlier candidate settled that this shape changes, `why` what changes. A reopened decision is replaced here, a reopened assumption is open; dropping an item (an exposure, a data flow) never reopens the decision on those kept — only an item added or changed does (`bad-reopen`). Everything else settled is carried — a closed assumption keeps its status, a readiness decision its `q` (`uncarried-answer`) |
| `assumptions[].from_outline` | the outline `assumptions[].fact` this ASM carries, word for word — or a list of them, when two outline assumptions state one fact and this ASM merges them (one fact, one id). Every outline fact is carried by some ASM (`outline-assumption-lost`) |
| `assumptions[].raised_by` | `readiness Q<n>`, an answered question, when an answer creates this assumption or the report wants it carried (a working bound the PM will tighten, a fact the answer rests on): it waits for that answer's follow-up and is not asked again (`bad-raised-by`) |
| `assumptions[].evidence` | `observed` / `declared` (a role stated it: `declared_by` names the role the owner answered on behalf of — the owner's own role when the fact is their own knowledge; a role the registry lacks warns) / `assumed` (a belief about people only release can test) / `none` (a **checkable fact** nobody checked yet) |
| `review` | (live, written by `/resolve-decisions`) the owner's review of the promoted PRD: `{cycle, status, entries: [{q, from: review <check> <ref>, answer, declared_by}], comments}`; the prd gate refuses without a resolved one that asked every gap the sweep (`prayog lint prd-review`) finds (`review-unresolved`, `bad-review`). The fold applies each answered entry's edit (an edit `none…` changes nothing) with a decision `{source_stage: owner, q}` (`review-unfolded`) |
| `assumptions[].kills_shape` | `true` when the default-if-false kills the shape or the initiative: a **kill assumption**. Every assumption is closed before the prd gate |
| `kind` | `fact` (a role can check it now: closed in readiness), `code` (only the code shows it: may be `carried`), `bet` (only real use settles it: `accepted-risk`) — `references/assumptions.md` |
| `confirm_by.stage` | when it is closed: `readiness` (before the gate); a later lane of the contract's `carry_lane` (`impact`, `solution`, `contract`, `spec`, `plan` — a code fact, then `carried`); `release` (a bet, the one stage an `accepted-risk` assumption names) |
| `assumptions[].status` | `open` / `confirmed` (the evidence holds) / `overridden` (the owner decided without evidence either way) / `refuted` (the evidence shows it is false) / `accepted-risk` (false or unproven, and the owner goes on knowingly) / `carried` (a fact a downstream lane checks: `confirm_by.stage` names that lane, `confirm_by.who` a delivery role, `if_false` what changes, and a callout `{source: assumption, ref}` — `carried-without-plan`); every status but `open` carries `status_note`. A `refuted` kill assumption sends the PRD to reshape (`refuted-kill-assumption`); an `accepted-risk` one is named in `callouts` as `{source: assumption, ref: ASM-nn, what, effect, accepted_by}` (`uncalled-risk`). At promote, the rows the readiness owner accepted are copied into `callouts` too (`uncopied-acceptance`). Due by `promote` and still `open` fails the live PRD; **any** assumption still `open` (not `carried`) fails `--gate prd` — the refusal says why the walk does not proceed, and whoever runs it (a person or an agent) closes it: `confirmed` / `refuted` with the evidence, `accepted-risk` / `overridden` with the owner's explanation |
| `decisions[].kind` | a `decision_kinds` key from `delivery-contract.yaml`. Kinds with `ask: always` are the owner's: from `outline` / `readiness` with a `q`, or `promote`. Candidate 2's are `write-prd-red` until readiness asks (`unasked-owner-decision`). An exposure, data flow or changed adjacent line names a decision of its own kind |
| `decisions[].source_stage` | a `manifest.source_stages` key (`outline` / `readiness` / `write-prd-red` / `write-prd` / `evaluate` / `promote` / `owner`) (the owner's changed answer in the decision packet); `outline`, `readiness` and `owner` name their `q` (an `owner` decision's `q` is the packet's). No later lane writes into a signed PRD: one that finds it wrong rejects it (`prayog-skills/references/ids.md` § Revisions) |
| `decisions[].replaced_by` | the id of a later decision that overrides this one (same `kind`, made by the owner). A candidate that departs from an outline answer records the outline decision with `replaced_by` instead of keeping two live decisions of one kind (`bad-replacement`, `conflicting-decisions`) |
| `decisions[].refines` | the id of a live decision this one narrows without overriding it; the earlier one stays live, and a refining shape decision does not conflict with the one it refines (`bad-refines`) |
| `decisions[].knock_on` | the ids this decision also changed elsewhere in the PRD (a message, a contract row, a journey step), each defined (`dangling-id`) |
| `handoff` | `{stage: write-prd, outcome}`: a candidate is `pass`; the live PRD is `promoted` (no forge), then `folded` with the forge baton (`bad-forge`; never after a major judgement, `fold-after-major`); never `next` (`bad-handoff`). Shared fields: `prayog-skills/references/manifest-core.md` |
| `challenge.C*` | `settled` / `asked` / `parked` (carried from the outline) |
| `promote` | `null` on a candidate. On the live PRD: `{"q", "chosen_n", "why"}` — copied from the evaluation's `promote_decision` (`docs/readiness/{id}/evaluation.md`, the PM's answer to the promote question; `promote-mismatch`, and `promote-unasked` when this pass's evaluation records none) |

## Supersede

A PRD that replaces another sets `supersedes` in frontmatter and manifest and
says so in `summary`. The superseded PRD leaves `docs/prd/` at this PRD's
**prd gate** (its pull request drops it). A PRD that touches a PRD another initiative
supersedes records in `non-goals` what happens if that initiative lands first
(`cites-superseded-prd`).

## Self-contained

A candidate never cites another candidate or a walk-time paper for meaning:
copy what it needs. An `OPQ-*` closed on revise is replaced everywhere it was
cited. An id from **another PRD** is written with that PRD's full item id
(`{other-id} REQ-02`), never with only the last part of the item id.

## Ids

Shapes follow `prayog-skills/references/ids.md` (three letters, then at least two digits, growing past 99):
`CAP-{nn}`, `REQ-{nn}`, `JRN-{nn}`, `CTR-{nn}`, `OPQ-{nn}`, `ASM-{nn}`, `PDC-{nn}`, `STA-{nn}`, `MSG-{nn}`.
Never renumber after promote; retire instead.

## Size

More than 3 requirements per capability on average needs a why in
`decisions`. The decider reads `summary` first.

## Compact form (small initiatives)

When **all** hold — one repo, no new boundary, nothing stored or sent
anywhere new, no adjacent line other than `stands` — state
`form: compact — <why>` at the top. Every heading stays; `contracts` is one
line ("No new boundary — <why>"); `states` and `messages` may each be one
line of N/A with why when the item has no state or no text the actor reads; `nfr` lists only applicable areas then
"Other areas N/A: <shared why>"; the manifest is still complete.

## WHAT not HOW

Requirements name observable results, not controls, layouts, storage,
routes, or frameworks. A control from the brief goes to `decisions` as a
design note or to spec.
