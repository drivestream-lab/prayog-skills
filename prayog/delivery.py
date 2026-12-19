"""The programme's delivery file and service catalogue: their formats and checks.

`.prayog/delivery-<org>.yaml` holds the programme's delivery choices, each written once: the decider team of
each decider role, the contract's governance keys (programme scope at the top, repo scope under
`repos.<name>`), and extra skills per stack. Its keys and values come from the lock (`governance:`): a key
this pin does not know is ignored with a warning, so repos on different pins can share one file; a known key
with a bad value is refused, naming the fix.

`.prayog/service-catalog-<org>.yaml` holds delivery knowledge only, keyed by repo name: owner (a team), type,
the APIs each repo provides and consumes, and what it depends on. Stack, teams and status are setup facts and
live in the setup file.

Teams and repos are checked here by shape; whether they exist is a setup fact, checked by the caller that has
the setup facts (`repos`, `teams`).
"""
from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Callable

API_VERSION = "prayog/v1"
DELIVERY_KIND = "Delivery"
CATALOG_KIND = "ServiceCatalog"
CATALOG_FIELDS = ("owner", "type", "description", "providesApis", "consumesApis", "dependsOn")
SETUP_FIELDS = ("stack", "teams", "status")

_SLUG = re.compile(r"^[a-z0-9][a-z0-9-]*$")
_LOGIN = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})(?:\[bot\])?$")
_CHECK = re.compile(r"^\S(?:.*\S)?$")


class DeliveryError(ValueError):
    """A refusal: `<where>: <problem> — <fix>`."""

    def __init__(self, where: str, problem: str, fix: str) -> None:
        super().__init__(f"{where}: {problem} — {fix}")


def lock_value(lock: dict[str, Any], dotted: str) -> Any:
    node: Any = lock
    for part in dotted.split("."):
        if not isinstance(node, dict) or part not in node:
            return None
        node = node[part]
    return node


def default(lock: dict[str, Any], key: str) -> Any:
    """A governance key's default: a lock path (`autonomy.default`) resolves; anything else is literal."""
    value = ((lock.get("governance") or {}).get(key) or {}).get("default")
    found = lock_value(lock, value) if isinstance(value, str) else None
    return found if found is not None else value


def keys(lock: dict[str, Any], scope: str) -> dict[str, dict[str, Any]]:
    """The contract's settable governance keys of one scope (a preflight is a check, not a setting)."""
    return {k: v for k, v in (lock.get("governance") or {}).items()
            if v.get("scope") == scope and not v.get("preflight")}


def _fields(shape: str) -> list[str]:
    m = re.search(r"\{([^}]*)\}", shape or "")
    return [f.split(":")[0].strip() for f in m.group(1).split(",") if f.strip()] if m else []


def _options(shape: str, field: str) -> list[str]:
    m = re.search(rf"\b{re.escape(field)}:\s*([\w*-]+(?:\|[\w*-]+)+)", shape or "")
    return m.group(1).split("|") if m else []


def _shown(v: Any) -> str:
    return str(v).lower() if isinstance(v, bool) else str(v)


# ── one checker per contract shape ───────────────────────────────────────────


def _team(lock, key, spec, value, where, **_):
    if value in (None, "none"):
        return "none"
    if not isinstance(value, str) or not _SLUG.match(value):
        raise DeliveryError(where, f"{value!r} is not a team slug", "name a team (lowercase, digits, hyphens), or none")
    return value


def _required_checks(lock, key, spec, value, where, **_):
    roles = list((lock.get("branches") or {}).get("roles") or {})
    if not isinstance(value, dict):
        raise DeliveryError(where, "must map a branch role to a list of check names",
                            f"e.g. {where}: {{feature: [pytest]}} (roles: {', '.join(roles)})")
    out: dict[str, list[str]] = {}
    for role, checks in value.items():
        if role not in roles:
            raise DeliveryError(f"{where}.{role}", "not a branch role of the contract", f"use one of: {', '.join(roles)}")
        if not isinstance(checks, list) or not all(isinstance(c, str) and _CHECK.match(c) for c in checks):
            raise DeliveryError(f"{where}.{role}", "must be a list of check names",
                                f"name the checks your CI posts, e.g. {where}: {{{role}: [pytest, bandit]}}")
        out[role] = list(dict.fromkeys(checks))
    return out


def _kind_flows(lock, key, spec, value, where, **_):
    flows = lock.get("kind_flows") or {}
    fields = _fields(spec.get("shape", ""))
    building = {k for k, f in flows.items() if f.get("integrate_decider")}
    building_flows = sorted({flows[k]["flow"] for k in building})
    deciders = list(lock.get("deciders") or [])
    if not isinstance(value, dict):
        raise DeliveryError(where, f"must map a kind to {{{', '.join(fields)}}}",
                            f"e.g. {where}: {{chore: {{integrate_decider: housekeeping-decider}}}}")
    for kind, over in value.items():
        w = f"{where}.{kind}"
        if kind not in flows:
            raise DeliveryError(w, "not a kind of the contract", f"use one of: {', '.join(flows)}")
        if not isinstance(over, dict) or not over or set(over) - set(fields):
            raise DeliveryError(w, f"may set only {', '.join(fields)}", f"e.g. {w}: {{{fields[0]}: …}}")
        if kind not in building:
            raise DeliveryError(w, f"{kind} builds nothing (flow {flows[kind].get('flow')}): nothing to override",
                                f"remove {w}")
        if "flow" in over and over["flow"] not in building_flows:
            raise DeliveryError(f"{w}.flow", f"{over['flow']!r} is not a building flow",
                                f"use one of: {', '.join(building_flows)} (the integrate gate always stays)")
        if "integrate_decider" in over and over["integrate_decider"] not in deciders:
            raise DeliveryError(f"{w}.integrate_decider", f"{over['integrate_decider']!r} is not a decider",
                                f"use one of: {', '.join(deciders)}")
    return {k: dict(v) for k, v in value.items()}


def _agents(lock, key, spec, value, where, **_):
    contract = lock.get("agents") or {}
    fields = list(contract.get("fields") or _fields(spec.get("shape", "")))
    types = list(contract.get("types") or [])
    if not isinstance(value, list):
        raise DeliveryError(where, "must be a list of agent identities",
                            f"e.g. {where}: [{{login: shop-agent[bot], type: app, model: <model id>}}]")
    seen: set[str] = set()
    out = []
    for i, a in enumerate(value):
        w = f"{where}[{i}]"
        if not isinstance(a, dict) or set(a) != set(fields):
            raise DeliveryError(w, f"must have exactly {', '.join(fields)}",
                                f"e.g. {{login: shop-agent[bot], type: {types[0] if types else 'app'}, model: <model id>}}")
        login = str(a.get("login") or "").strip().lstrip("@")
        if not _LOGIN.match(login):
            raise DeliveryError(f"{w}.login", f"{a.get('login')!r} is not a login",
                                "an app identity is <app-slug>[bot]; a machine user is its plain login")
        if a.get("type") not in types:
            raise DeliveryError(f"{w}.type", f"{a.get('type')!r} is not an agent type", f"use one of: {', '.join(types)}")
        if not str(a.get("model") or "").strip():
            raise DeliveryError(f"{w}.model", f"{login} has no model (stamps record it)", "set model: <model id>")
        if login in seen:
            raise DeliveryError(where, f"{login} is listed twice", "keep one entry")
        seen.add(login)
        out.append({**a, "login": login})
    return out


def gate_keyed(lock: dict[str, Any], act: str) -> bool:
    """True when the contract's autonomy default keys an act by gate first (sign: {gate: {kind: …}})."""
    entry = ((lock.get("autonomy") or {}).get("default") or {}).get(act)
    return isinstance(entry, dict) and any(isinstance(v, dict) for v in entry.values())


def _autonomy(lock, key, spec, value, where, **_):
    contract = lock.get("autonomy") or {}
    acts, values = list(contract.get("acts") or []), list(contract.get("values") or [])
    kinds = ["*", *(lock.get("kinds") or [])]
    gates = ["*", *[g for g, d in (lock.get("gates") or {}).items() if d.get("decider") not in (None, "none")]]
    lanes = ["*", *(lock.get("lanes") or {})]
    if not isinstance(value, dict):
        raise DeliveryError(where, f"must map an act ({', '.join(acts)}) to who may do it",
                            f"e.g. {where}: {{verify: {{'*': agent}}}}")

    def keyed(m: Any, w: str, names: list[str], what: str) -> dict[str, str]:
        if not isinstance(m, dict) or not m:
            raise DeliveryError(w, f"must map a {what} (or '*') to {' | '.join(values)}", f"e.g. {w}: {{'*': {values[0]}}}")
        for k, v in m.items():
            if k not in names:
                raise DeliveryError(f"{w}.{k}", f"not a {what}", f"use '*' or one of: {', '.join(names[1:])}")
            if v not in values:
                raise DeliveryError(f"{w}.{k}", f"{v!r} is invalid", f"use one of: {', '.join(values)}")
        return dict(m)

    out: dict[str, Any] = {}
    for act, rule in value.items():
        w = f"{where}.{act}"
        if act == "authorize":  # who drives a lane: keyed by lane, not kind
            out[act] = keyed(rule, w, lanes, "lane")
        elif act not in acts:
            raise DeliveryError(w, "not an act of the contract", f"use one of: {', '.join(acts)}")
        elif gate_keyed(lock, act):
            if not isinstance(rule, dict) or not rule:
                raise DeliveryError(w, f"must map a gate (or '*') to {{kind: {' | '.join(values)}}}",
                                    f"e.g. {w}: {{spec: {{'*': agent}}}}")
            for gate in rule:
                if gate not in gates:
                    raise DeliveryError(f"{w}.{gate}", "not a gate a decider signs",
                                        f"use '*' or one of: {', '.join(gates[1:])}")
            out[act] = {g: keyed(m, f"{w}.{g}", kinds, "kind") for g, m in rule.items()}
        else:
            out[act] = keyed(rule, w, kinds, "kind")
    return out


def _bypass(lock, key, spec, value, where, agents=(), **_):
    shape = str(spec.get("shape") or "")
    fields, types, modes = _fields(shape), _options(shape, "type"), _options(shape, "mode")
    if not isinstance(value, list):
        raise DeliveryError(where, "must be a list of actors", f"e.g. {where}: [{{type: org-admin}}] (types: {', '.join(types)})")
    forbidden = "bypass" in ((lock.get("agents") or {}).get("forbidden_rights") or [])
    logins = {a["login"] for a in agents}
    out: list[dict[str, str]] = []
    for i, entry in enumerate(value):
        w = f"{where}[{i}]"
        if not isinstance(entry, dict) or entry.get("type") not in types or set(entry) - set(fields):
            raise DeliveryError(w, f"must be {{{', '.join(fields)}}}",
                                f"type: {' | '.join(types)}; mode: {' | '.join(modes)} (a person goes in a team)")
        kind, actor = entry["type"], str(entry.get("actor") or "").strip()
        mode = str(entry.get("mode") or modes[0])
        if mode not in modes:
            raise DeliveryError(f"{w}.mode", f"{mode!r} is invalid", f"use one of: {', '.join(modes)}")
        if kind == "org-admin" and actor:
            raise DeliveryError(w, "org-admin takes no actor", "drop actor:")
        if kind != "org-admin" and not actor:
            raise DeliveryError(w, f"type {kind} needs an actor", "name the team, app or repository role")
        if forbidden and kind == "integration" and ({actor, f"{actor}[bot]"} & logins):
            raise DeliveryError(w, f"{actor} is an agent identity, and agents never hold bypass",
                                f"remove {w}; agents merge through the policy checks like everyone else")
        out.append({"type": kind, "actor": actor, "mode": mode})
    return out


def _code(lock, key, spec, value, where, **_):
    pattern = str(lock_value(lock, str(spec.get("pattern") or "")) or spec.get("pattern") or "")
    if not isinstance(value, str) or not re.fullmatch(pattern, value):
        raise DeliveryError(where, f"{value!r} is not a code", f"write capitals and digits starting with a letter ({pattern})")
    return value


def _item_ids(lock, key, spec, value, where, **_):
    """Each key a kind or '*', each value a format naming only the contract's placeholders (a run of 3 or more n
    counts as {nnn}) that, rendered with sample values, is an item id within max_length."""
    from prayog.rules import policy
    contract = lock.get("item_id") or {}
    allowed = [str(p) for p in contract.get("placeholders") or []]
    runs = any(re.fullmatch(r"n+", p) for p in allowed)
    shown = ", ".join("{" + p + "}" for p in allowed)
    kinds = ["*", *(lock.get("kinds") or [])]
    if not isinstance(value, dict):
        raise DeliveryError(where, "must map a kind (or '*') to an id format",
                            f"e.g. {where}: {{spike: 'SPK-{{repo}}-{{issue}}'}} (placeholders: {shown})")
    limit = int(contract.get("max_length") or 64)
    for kind, fmt in value.items():
        w = f"{where}.{kind}"
        if kind not in kinds:
            raise DeliveryError(w, "not a kind of the contract", f"use '*' or one of: {', '.join(kinds[1:])}")
        if not isinstance(fmt, str) or not fmt.strip():
            raise DeliveryError(w, "must be an id format", f"e.g. {w}: 'X-{{prog}}-{{nnn}}'")
        bad = [p for p in policy.placeholders(fmt)
               if p not in allowed and not (runs and re.fullmatch(r"n{3,}", p) and policy.known_placeholder(p))]
        if bad:
            raise DeliveryError(w, f"{fmt!r} names {', '.join('{' + p + '}' for p in bad)}, not a placeholder",
                                f"use only: {shown} ({{nnn}}: 3 or more n)")
        sample = policy.render_item_id(fmt, kind if kind != "*" else "chore", prog="SHOP", repo="API", issue=31, number=7)
        if not re.fullmatch(str(contract.get("pattern") or ".*"), sample):
            raise DeliveryError(w, f"{fmt!r} renders {sample}, not an item id ({contract.get('pattern')})",
                                f"join letters and digits with hyphens, e.g. {w}: '{{KIND}}-{{prog}}-{{nnn}}'")
        if len(sample) > limit:
            raise DeliveryError(w, f"{fmt!r} renders {sample}, longer than {limit} characters",
                                "shorten the literal text of the format")
    return {str(k): str(v) for k, v in value.items()}


def _stub_tools(lock, key, spec, value, where, **_):
    types = ("api", "event")   # the types whose spec is served as a stub; a library or schema is released instead
    if not isinstance(value, dict):
        raise DeliveryError(where, "must map a contract type to the command that serves its stub from the spec",
                            f"e.g. {where}: {{api: \"<server> {{spec}} --port {{port}}\"}} (types: {', '.join(types)})")
    for t, cmd in value.items():
        if t not in types:
            raise DeliveryError(f"{where}.{t}", "not a contract type with a stub",
                                f"use one of: {', '.join(types)} (a library or schema is released, not stubbed)")
        if not isinstance(cmd, str) or "{spec}" not in cmd or "{port}" not in cmd:
            raise DeliveryError(f"{where}.{t}", "must be a command that serves {spec} on {port}",
                                f"e.g. {where}: {{{t}: \"<server> {{spec}} --port {{port}}\"}}")
    return dict(value)


_BY_SHAPE: dict[str, Callable[..., Any]] = {"team": _team, "branch-role: [check-name]": _required_checks, "code": _code,
                                            "contract-type: command": _stub_tools}
_BY_KEY: dict[str, Callable[..., Any]] = {"kind_flows": _kind_flows, "agents": _agents, "autonomy": _autonomy,
                                          "bypass": _bypass, "item_ids": _item_ids}


def check_key(lock: dict[str, Any], key: str, value: Any, where: str, **extra: Any) -> Any:
    """One governance key's value, checked against the contract (its listed values, or its shape)."""
    spec = (lock.get("governance") or {})[key]
    values = spec.get("values")
    allowed = list(lock_value(lock, values) or []) if isinstance(values, str) else values
    if isinstance(allowed, list):
        if value not in allowed:
            raise DeliveryError(where, f"{value!r} is invalid",
                                f"use one of: {' | '.join(_shown(v) for v in allowed)} (default: {_shown(default(lock, key))})")
        return value
    check = _BY_KEY.get(key) or _BY_SHAPE.get(str(spec.get("shape") or ""))
    if check is None:
        raise DeliveryError(where, f"the contract declares {key!r} (shape {spec.get('shape')!r}) with no check here",
                            "give the key a checker in prayog/delivery.py (prove_contract lists every key)")
    return check(lock, key, spec, value, where, **extra)


# ── the delivery file ────────────────────────────────────────────────────────


class Delivery:
    """A checked delivery file: settings (programme scope), repos (repo scope per repo), deciders, stacks, and
    the warnings for keys this pin does not know."""

    def __init__(self, raw: Any, lock: dict[str, Any], where: str = "delivery") -> None:
        self.lock = lock
        self.warnings: list[str] = []
        if not isinstance(raw, dict):
            raise DeliveryError(where, "is not a mapping", f"start the file with apiVersion: {API_VERSION}, kind: {DELIVERY_KIND}")
        if raw.get("apiVersion") != API_VERSION or raw.get("kind") != DELIVERY_KIND:
            raise DeliveryError(where, f"is not a {DELIVERY_KIND} file ({raw.get('apiVersion')}, {raw.get('kind')})",
                                f"set apiVersion: {API_VERSION} and kind: {DELIVERY_KIND}")
        programme, repo_keys = keys(lock, "programme"), keys(lock, "repo")
        known = {"apiVersion", "kind", "deciders", "repos", "stacks", *programme}
        for k in raw:
            if k not in known:
                self.warnings.append(f"{where}.{k}: not a key of this pin's contract ({lock['contract']}); ignored"
                                     + (" — it is set per repo: move it under repos.<name>" if k in repo_keys else ""))
        self.deciders = self._deciders(raw.get("deciders"), f"{where}.deciders")
        self.settings: dict[str, Any] = {}
        for k in programme:  # agents first: bypass checks against them
            if k in raw:
                self.settings[k] = check_key(lock, k, raw[k], f"{where}.{k}", agents=self.settings.get("agents") or [])
        self.repos: dict[str, dict[str, Any]] = {}
        repos = raw.get("repos") or {}
        if not isinstance(repos, dict):
            raise DeliveryError(f"{where}.repos", "must map a repo name to its settings", "e.g. repos: {shop-api: {code: API}}")
        for name, entry in repos.items():
            w = f"{where}.repos.{name}"
            if not isinstance(entry, dict):
                raise DeliveryError(w, "must be a mapping of repo settings", f"e.g. {w}: {{task_gate: verified}}")
            self.repos[str(name)] = {}
            for k, v in entry.items():
                if k in repo_keys:
                    self.repos[str(name)][k] = check_key(lock, k, v, f"{w}.{k}")
                else:
                    self.warnings.append(f"{w}.{k}: not a repo key of this pin's contract ({lock['contract']}); ignored")
        self.stacks = self._stacks(raw.get("stacks"), f"{where}.stacks")
        self._required_codes(where)

    def _deciders(self, value: Any, where: str) -> dict[str, str]:
        want = list(self.lock.get("deciders") or [])
        if not isinstance(value, dict):
            raise DeliveryError(where, "must map each decider role to its team",
                                f"e.g. {where}: {{{want[0] if want else 'intent-decider'}: pm-team}} (roles: {', '.join(want)})")
        missing = [d for d in want if d not in value]
        if missing:
            raise DeliveryError(where, f"no team for {', '.join(missing)}", "name the team of each decider role")
        out: dict[str, str] = {}
        for role, team in value.items():
            if role not in want:
                self.warnings.append(f"{where}.{role}: not a decider of this pin's contract; ignored")
                continue
            if not isinstance(team, str) or not _SLUG.match(team):
                raise DeliveryError(f"{where}.{role}", f"{team!r} is not a team slug", "name a team (lowercase, digits, hyphens)")
            out[role] = team
        return out

    @staticmethod
    def _stacks(value: Any, where: str) -> dict[str, list[str]]:
        if value is None:
            return {}
        if not isinstance(value, dict):
            raise DeliveryError(where, "must map a stack to {skills: [skill names]}", f"e.g. {where}: {{python-backend: {{skills: [tdd]}}}}")
        out: dict[str, list[str]] = {}
        for stack, spec in value.items():
            w = f"{where}.{stack}"
            skills = spec.get("skills") if isinstance(spec, dict) and set(spec) == {"skills"} else None
            if not isinstance(skills, list) or not all(isinstance(s, str) and _SLUG.match(s) for s in skills):
                raise DeliveryError(w, "must be {skills: [skill names]}", f"e.g. {w}: {{skills: [test-driven-development]}}")
            out[str(stack)] = list(dict.fromkeys(skills))
        return out

    @property
    def item_ids(self) -> dict[str, str]:
        """The effective id format per kind: the contract's formats with the programme's over them."""
        return {**dict(default(self.lock, "item_ids") or {}), **(self.settings.get("item_ids") or {})}

    def _required_codes(self, where: str) -> None:
        """A programme code key is required once an effective id format names its placeholder; repo codes,
        when set, are distinct."""
        for key, spec in (self.lock.get("governance") or {}).items():
            needed = str(spec.get("required_when") or "")
            using = [k for k, f in self.item_ids.items() if needed and needed in f]
            if using and spec.get("scope") == "programme" and key not in self.settings:
                raise DeliveryError(f"{where}.{key}", f"required: the item id format of {', '.join(using)} names {needed}",
                                    f"set {key}: <capitals and digits>, or drop {needed} from those formats under item_ids:")
            if spec.get("scope") == "repo":
                codes = [r[key] for r in self.repos.values() if key in r]
                twice = sorted({c for c in codes if codes.count(c) > 1})
                if twice:
                    raise DeliveryError(f"{where}.repos", f"{key} {', '.join(twice)} is used by more than one repo",
                                        "give each repo its own code")


def load_delivery(path: Path, lock: dict[str, Any]) -> Delivery:
    from prayog import yamlread
    return Delivery(yamlread.load_file(path), lock, where=Path(path).name)


# ── the service catalogue ────────────────────────────────────────────────────


def check_catalog(raw: Any, where: str = "catalog", repos: set[str] | None = None) -> dict[str, dict[str, Any]]:
    """{repo: entry}: delivery knowledge only. `repos` (setup facts), when given, must list every entry."""
    if not isinstance(raw, dict) or raw.get("apiVersion") != API_VERSION or raw.get("kind") != CATALOG_KIND:
        raise DeliveryError(where, f"is not a {CATALOG_KIND} file", f"set apiVersion: {API_VERSION} and kind: {CATALOG_KIND}")
    services = raw.get("services")
    if not isinstance(services, dict):
        raise DeliveryError(f"{where}.services", "must map a repo name to its entry",
                            "e.g. services: {shop-api: {owner: backend-devs, type: service}}")
    out: dict[str, dict[str, Any]] = {}
    for name, entry in services.items():
        w = f"{where}.services.{name}"
        if not isinstance(entry, dict):
            raise DeliveryError(w, "must be a mapping", f"e.g. {w}: {{owner: backend-devs, type: service}}")
        setup = [k for k in entry if k in SETUP_FIELDS]
        if setup:
            raise DeliveryError(w, f"{', '.join(setup)} {'is a setup fact' if len(setup) == 1 else 'are setup facts'}",
                                f"remove {', '.join(setup)} here; the setup file holds them")
        other = [k for k in entry if k not in CATALOG_FIELDS]
        if other:
            raise DeliveryError(w, f"{', '.join(other)} is not a catalogue field", f"use only: {', '.join(CATALOG_FIELDS)}")
        for k in ("providesApis", "consumesApis", "dependsOn"):
            if k in entry and not (isinstance(entry[k], list) and all(isinstance(x, str) and x for x in entry[k])):
                raise DeliveryError(f"{w}.{k}", "must be a list of names", f"e.g. {k}: [orders-api]")
        if "owner" in entry and not (isinstance(entry["owner"], str) and _SLUG.match(entry["owner"])):
            raise DeliveryError(f"{w}.owner", f"{entry['owner']!r} is not a team slug", "name the owning team")
        if repos is not None and name not in repos:
            raise DeliveryError(w, "is not a repo of the programme", "add the repo to the setup file first, or remove the entry")
        out[str(name)] = dict(entry)
    return out
