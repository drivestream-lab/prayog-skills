"""The programme as the renderer reads it: the setup facts and the delivery file over the pin's contract.

Every value resolves the same way: the repo's setting (repo-scoped keys), else the programme's, else the
contract's default. The cross-file checks live here: whatever the delivery file and the catalogue name (teams,
repos) must be in the setup facts.
"""
from __future__ import annotations

import re
from typing import Any

from prayog.delivery import Delivery, DeliveryError, default, gate_keyed


def gate_applies(gate_role: str, repo_role: str) -> bool:
    """A gate's repo_role (meta / service = any app repo / any) against a repo's role."""
    return gate_role == "any" or gate_role == repo_role or (gate_role == "service" and repo_role != "meta")


class Programme:
    def __init__(self, facts: dict[str, Any], delivery: Delivery, catalog: dict[str, dict[str, Any]],
                 lock: dict[str, Any]) -> None:
        self.facts, self.delivery, self.catalog, self.lock = facts, delivery, catalog, lock
        self.org = str(facts["org"])
        self.repos: dict[str, dict[str, Any]] = facts["repos"]
        self.teams = set(facts["teams"])
        self._cross_check()

    # ── cross-file checks ────────────────────────────────────────────────────

    def _team(self, team: str, where: str) -> None:
        if team not in self.teams:
            raise DeliveryError(where, f"team {team!r} is not in the setup facts", "add the team to the setup file, or name one it has")

    def _cross_check(self) -> None:
        d = self.delivery
        for role, team in d.deciders.items():
            self._team(team, f"deciders.{role}")
        if self.verifiers != "none":
            self._team(self.verifiers, "verifiers")
        for i, b in enumerate(d.settings.get("bypass") or []):
            if b["type"] == "team":
                self._team(b["actor"], f"bypass[{i}]")
        for name in d.repos:
            if name not in self.repos:
                raise DeliveryError(f"delivery.repos.{name}", "is not a repo of the programme",
                                    "add the repo to the setup file first, or remove its entry")
        for name, entry in self.catalog.items():  # its repos were checked with it (check_catalog repos=)
            if entry.get("owner"):
                self._team(entry["owner"], f"catalog.services.{name}.owner")
        if any("{repo}" in f for f in self.item_ids.values()):
            missing = [r for r, f in self.repos.items() if f["status"] != "external" and "code" not in d.repos.get(r, {})]
            if missing:
                raise DeliveryError("delivery.repos", f"no code for {', '.join(missing)}: an item id format names {{repo}}",
                                    "set repos.<name>.code for each, or drop {repo} from the formats under item_ids:")

    # ── settings ─────────────────────────────────────────────────────────────

    def setting(self, key: str, repo: str | None = None) -> Any:
        given = self.delivery.repos.get(repo, {}) if repo is not None else self.delivery.settings
        if repo is not None and key not in given:
            given = self.delivery.settings
        return given[key] if key in given else default(self.lock, key)

    @property
    def item_ids(self) -> dict[str, str]:
        return self.delivery.item_ids

    @property
    def programme_code(self) -> str:
        return str(self.delivery.settings.get("programme_code") or "")

    @property
    def repo_codes(self) -> dict[str, str]:
        return {n: str(r["code"]) for n, r in self.delivery.repos.items() if r.get("code")}

    @property
    def agents(self) -> list[dict[str, Any]]:
        return list(self.delivery.settings.get("agents") or default(self.lock, "agents") or [])

    @property
    def agent_logins(self) -> list[str]:
        return [a["login"] for a in self.agents]

    @property
    def verifiers(self) -> str:
        return str(self.setting("verifiers") or "none")

    @property
    def bypass(self) -> list[dict[str, str]]:
        return list(self.delivery.settings.get("bypass") or [])

    def task_gate(self, repo: str) -> str:
        return str(self.setting("task_gate", repo))

    def task_gate_needs(self, repo: str) -> list[str]:
        levels = (self.lock.get("task_gates") or {}).get("levels") or {}
        return list((levels.get(self.task_gate(repo)) or {}).get("needs") or [])

    def wave_signoff(self, repo: str) -> str:
        return str(self.setting("wave_signoff", repo))

    def required_checks(self, repo: str) -> dict[str, list[str]]:
        """The repo's own required checks per branch role: the delivery file's when it sets them ({} requires
        none), else the contract default plus what the repo's CI posts (setup facts ci_checks)."""
        if "required_checks" in self.delivery.repos.get(repo, {}):
            return dict(self.delivery.repos[repo]["required_checks"] or {})
        out = {r: list(c) for r, c in (default(self.lock, "required_checks") or {}).items()}
        for role, checks in (self.repos[repo].get("ci_checks") or {}).items():
            out[role] = list(dict.fromkeys([*out.get(role, []), *checks]))
        return out

    def kind_flow(self, kind: str) -> dict[str, Any]:
        base = dict((self.lock.get("kind_flows") or {}).get(kind) or {})
        return {**base, **(self.delivery.settings.get("kind_flows") or {}).get(kind, {})}

    def autonomy_for(self, act: str, kind: str, gate: str | None = None) -> str:
        """Who may do an act for a kind (and gate, for a gate-keyed act): the programme's rule over the contract
        default; within each, the most specific match wins (gate before '*', then kind before '*')."""
        for source in (self.delivery.settings.get("autonomy") or {}, (self.lock.get("autonomy") or {}).get("default") or {}):
            rule = source.get(act)
            if rule is None:
                continue
            levels = ([rule[g] for g in (gate, "*") if g is not None and isinstance(rule.get(g), dict)]
                      if gate_keyed(self.lock, act) else [rule])
            for level in levels:
                for k in (kind, "*"):
                    if k in level:
                        return str(level[k])
        return str(((self.lock.get("autonomy") or {}).get("values") or ["human"])[0])

    def authorize_for(self, lane: str) -> str:
        """Who drives a lane: the programme's autonomy.authorize, else the contract's; the lane's own key wins
        over '*' within each."""
        for rule in ((self.delivery.settings.get("autonomy") or {}).get("authorize") or {},
                     (self.lock.get("autonomy") or {}).get("authorize") or {}):
            for key in (lane, "*"):
                if key in rule:
                    return str(rule[key])
        return str(((self.lock.get("autonomy") or {}).get("values") or ["human"])[0])

    # ── branches ─────────────────────────────────────────────────────────────

    def branch_names(self) -> dict[str, str]:
        """The branch per branch role: the setup facts' names, else the contract's defaults (a per-item role keeps
        its pattern, `feature/{id}`)."""
        named = self.facts["branches"]
        return {role: str(named.get(role) or spec["default"]) for role, spec in self.lock["branches"]["roles"].items()}

    def branch_patterns(self) -> dict[str, str]:
        kinds = {k: str(v) for k, v in self.lock["branches"].items() if isinstance(v, str)}
        return {**kinds, **self.branch_names()}

    def match_order(self) -> list[str]:
        """Pattern branches in matching order: the most literal text first, so `{kind}/{id}` comes last."""
        names, patterns = self.branch_names(), self.branch_patterns()
        literal = lambda p: len(re.sub(r"\{[^}]+\}", "", p))  # noqa: E731
        return sorted([k for k, p in patterns.items() if "{" in p or k not in names], key=lambda k: -literal(patterns[k]))

    def team_of(self, decider: str) -> str:
        return self.delivery.deciders.get(decider, "")
