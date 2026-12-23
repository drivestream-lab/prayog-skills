"""Artifact ids and item ids (contract `ids`, `item_id`; references/ids.md)."""
from __future__ import annotations

import json
import re
from pathlib import Path

from prayog import manifest as pm

__all__ = [
    'id_regex', 'id_fragment', 'id_key', 'ANY_ID', 'PRODUCT_ID', 'adr_name_regex', 'id_name', 'id_ok', 'bad_ids', 'unnamed_ids', 'name_them', 'check_rows', 'ID', 'DEF_ROW',
    'ID_KINDS', 'TASK_ID', 'CONTEXT_ID', 'item_id_ok', 'ID_SLOT', 'ID_KEYS', 'ItemIdError', 'id_policy',
    'id_formats', 'id_format', 'item_id_regex', 'suggest_code', 'programme_slug', 'render_item_id',
    'item_id_example', 'item_id_problems', 'initiative_of', 'prd_items', 'external_refs', 'kind_from_id',
    'item_formats_regex', 'item_from_branch', 'names_item', 'revision_regex', 'revision_base', 'next_revision',
    'superseded_ids',
]


def _artifact_ids() -> dict:
    return pm.contract()["ids"]["artifact"]


def _slot(slot: str, capture: tuple[str, ...] = ()) -> str:
    """A format slot as a regex: `{n…}` is at least as many digits as n's and grows past them; any other slot
    (`{wave}`) is digits. A slot in `capture` is a group."""
    rx = r"\d{%d,}" % len(slot) if re.fullmatch(r"n+", slot) else r"\d+"
    return f"({rx})" if slot in capture else rx


def _id_formats(prefix: str) -> list[str]:
    """The registered format and any alias formats (`J-{nn}` for `JRN`)."""
    entry = _artifact_ids()[prefix]
    fmt = str(entry.get("format") or prefix + "-{nn}")
    aliases = [str(a) for a in (entry.get("aliases") or []) if str(a).strip()]
    return [fmt] + [fmt.replace(prefix + "-", a + "-", 1) if fmt.startswith(prefix + "-") else f"{a}-{{nn}}"
                    for a in aliases]


def _format_fragment(fmt: str, capture: tuple[str, ...] = ()) -> str:
    return "".join(re.escape(p) if i % 2 == 0 else _slot(p, capture) for i, p in enumerate(pm.PLACEHOLDER.split(fmt)))


def id_fragment(prefix: str, capture: tuple[str, ...] = ()) -> str:
    """An artifact id's pattern, unanchored, from its registered format (ids.artifact.<prefix>.format, else
    `<prefix>-{nn}`) and any registered aliases — never a digit count written into a script."""
    parts = [_format_fragment(fmt, capture) for fmt in _id_formats(prefix)]
    return parts[0] if len(parts) == 1 else "(?:" + "|".join(parts) + ")"


def id_regex(prefix: str) -> re.Pattern:
    """An artifact id's whole-string pattern (id_fragment)."""
    return re.compile(f"^{id_fragment(prefix)}$")


def id_key(token: str) -> tuple:
    """An id's sort key: its numbers as numbers, so REQ-100 sorts after REQ-99 and TSK-W2-01 before TSK-W10-01."""
    return tuple((0, int(x)) if x.isdigit() else (1, x) for x in re.split(r"(\d+)", str(token)) if x)


def adr_name_regex() -> re.Pattern:
    """An ADR file name from its registered format (ids.file.adr.format): `{slug}` lower-case words."""
    fmt = str(pm.contract()["ids"]["file"]["adr"]["format"])
    return re.compile("^" + "".join(
        re.escape(p) if i % 2 == 0 else ("[a-z0-9]+(?:-[a-z0-9]+)*" if p == "slug" else _slot(p))
        for i, p in enumerate(pm.PLACEHOLDER.split(fmt))) + "$")


def _prefix_of(token: str) -> str | None:
    """The registry prefix of an artifact id, including a registered alias (`J-01` → JRN)."""
    head = str(token).split("-", 1)[0]
    arts = _artifact_ids()
    if head in arts:
        return head
    for prefix, entry in arts.items():
        if head in (entry.get("aliases") or []):
            return prefix
    return None


def id_name(token: str) -> str | None:
    """The registry name of an artifact id (`CTR-03` → contract)."""
    prefix = _prefix_of(token)
    a = _artifact_ids().get(prefix) if prefix else None
    return a["name"] if a else None


def _id_alt(namespace: str | None = None) -> str:
    """Every artifact id pattern of the namespace (all when None), as one alternation."""
    return "(?:" + "|".join(id_fragment(k) for k, a in _artifact_ids().items()
                            if namespace is None or a["namespace"] == namespace) + ")"


def id_ok(prefix: str, value) -> bool:
    """An artifact id has its registry shape (`BEH-01`, `TSK-W1-02`)."""
    if prefix == "TSK":
        return isinstance(value, str) and TASK_ID.fullmatch(value) is not None
    return isinstance(value, str) and id_regex(prefix).fullmatch(value) is not None


def bad_ids(prefix: str, values) -> list[str]:
    """`bad-id` findings for values that are not `prefix` ids (references/ids.md)."""
    fmt = _artifact_ids()[prefix].get("format") or prefix + "-{nn}"
    return [f"bad-id: {v!r} is not a {id_name(prefix + '-00')} id ({fmt}, references/ids.md)"
            for v in values if not id_ok(prefix, v)]


def unnamed_ids(text: str) -> list[str]:
    """Artifact ids whose first mention carries neither their name before them nor `(…)` after."""
    out, seen = [], set()
    for m in CONTEXT_ID.finditer(text or ""):
        tok = m.group(0)
        if tok in seen:
            continue
        seen.add(tok)
        name = (id_name(tok) or "").lower()
        before = text[max(0, m.start() - 40):m.start()].lower()
        if not (text[m.end():].lstrip().startswith("(") or name in before or name.split()[-1] in before):
            out.append(tok)
    return out


def name_them(ids: list[str]) -> str:
    """The fix for every unnamed id at once: `write 'requirement REQ-11', 'decision PDC-08'`."""
    return "write " + ", ".join(f"'{id_name(t) or ''} {t}'".replace("' ", "'") for t in ids) + \
        " (or 'ID (…)'; references/ids.md)"


def check_rows(*letters: str) -> list[str]:
    """Rubric row ids from the registry (`check_rows("R", "V")`)."""
    return [r for k in letters for r in pm.contract()["ids"]["checks"][k]["rows"]]


# PRD ids (product namespace) and the manifest key each lives under
ID = re.compile(r"\b" + _id_alt("product") + r"\b")


DEF_ROW = re.compile(r"^\|\s*(" + _id_alt("product") + r")\s*\|", re.M)


ID_KINDS = {k: a["manifest_key"] for k, a in _artifact_ids().items() if a.get("manifest_key")}


TASK_ID = re.compile("^" + id_fragment("TSK", capture=("wave",)) + "$")


# any artifact id of the initiative (questions and ADRs must cite one)
ANY_ID = _id_alt()
PRODUCT_ID = _id_alt("product")
CONTEXT_ID = re.compile(r"\b" + ANY_ID + r"\b")


def item_id_ok(iid: str) -> bool:
    """A work item id matches the contract's item_id pattern."""
    c = pm.contract()["item_id"]
    return len(iid) <= int(c.get("max_length", 64)) and re.fullmatch(c["pattern"], iid) is not None


ID_SLOT = re.compile(r"\{([A-Za-z]+)\}")


ID_KEYS = ("item_ids", "programme_code", "repo_codes")


class ItemIdError(ValueError):
    """An id that cannot be rendered; the message names the fix."""


def id_policy(repo: Path) -> dict:
    """The id settings the setup writes into the repo's policy.json (contract policy_json.path):
    item_ids, programme_code, repo_codes. {} when the file is missing (only the outer rule applies)."""
    try:
        data = json.loads((repo / pm.binding()["policy_json"]["path"]).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {k: data[k] for k in ID_KEYS if k in data} if isinstance(data, dict) else {}


def id_formats(ids: dict) -> dict[str, str]:
    """The effective formats: the contract's item_id.formats with the programme's item_ids over them."""
    return {**pm.contract()["item_id"]["formats"], **(ids.get("item_ids") or {})}


def id_format(kind: str, ids: dict) -> str:
    """The kind's id format, else the '*' format."""
    f = id_formats(ids)
    return f.get(kind) or f["*"]


def _nnn(slot: str) -> int:
    """The width of an {nnn} slot (the count of n), 0 when the slot is not one."""
    return len(slot) if re.fullmatch(r"n{3,}", slot) else 0


def _code_re() -> str:
    return pm.contract()["item_id"]["code_pattern"].lstrip("^").rstrip("$")


def _slot_check(kind: str, fmt: str) -> None:
    held = set(pm.contract()["item_id"]["placeholders"])
    for slot in ID_SLOT.findall(fmt):
        if slot not in held and not _nnn(slot):
            raise ItemIdError(f"bad-format: the {kind} id format {fmt} names {{{slot}}}, which is not a placeholder "
                              f"(item_id.placeholders: {', '.join(sorted(held))}); fix governance item_ids.{kind}")


def item_id_regex(kind: str, ids: dict, fixed: dict | None = None) -> re.Pattern:
    """The kind's format as a regex: codes are the programme's (any declared repo code for {repo}), an
    {issue} is digits, an {nnn} is the group `nnn` (zero-padded to its width). `fixed` pins slot values."""
    fmt, fixed = id_format(kind, ids), fixed or {}
    _slot_check(kind, fmt)
    repos = sorted(set((ids.get("repo_codes") or {}).values()))
    out, pos = [], 0
    for m in ID_SLOT.finditer(fmt):
        out.append(re.escape(fmt[pos:m.start()]))
        slot, pos = m.group(1), m.end()
        if slot in fixed:
            out.append(re.escape(str(fixed[slot])))
        elif slot == "prog":
            out.append(re.escape(ids["programme_code"]) if ids.get("programme_code") else _code_re())
        elif slot == "repo":
            out.append("(?:" + "|".join(map(re.escape, repos)) + ")" if repos else _code_re())
        elif slot == "issue":
            out.append("[1-9][0-9]*")
        elif slot == "KIND":
            out.append(re.escape(kind.upper()))
        else:
            w = _nnn(slot)
            out.append(f"(?P<nnn>[0-9]{{{w}}}|[1-9][0-9]{{{w},}})")
    out.append(re.escape(fmt[pos:]))
    return re.compile("".join(out) + revision_regex(named=True))


def revision_regex(named: bool = False) -> str:
    """The optional revision an item id may end with (contract item_id.revision, `-{rrr}`): a regex part; `named`
    captures the number as group `rev`."""
    tpl = str(pm.contract()["item_id"]["revision"])
    m = pm.PLACEHOLDER.search(tpl)
    digits = rf"[0-9]{{{len(m.group(1))}}}" if m else ""
    part = re.escape(tpl[:m.start()]) + (f"(?P<rev>{digits})" if named else digits) + re.escape(tpl[m.end():])
    return f"(?:{part})?"


def revision_base(iid: str, kind: str, ids: dict) -> tuple[str, int]:
    """(the base id, its revision number — 0 for none) of an id of the kind's format."""
    m = item_id_regex(kind, ids).fullmatch(iid)
    if not m or not m.group("rev"):
        return iid, 0
    return iid[:m.start("rev")].rstrip("-"), int(m.group("rev"))


def superseded_ids(iid: str, kind: str, ids: dict) -> list[str]:
    """The items a revision supersedes: its base id and every lower revision ([] for an id with no revision)."""
    base, n = revision_base(iid, kind, ids)
    if not n:
        return []
    tpl = str(pm.contract()["item_id"]["revision"])
    width = len(pm.PLACEHOLDER.search(tpl).group(1))
    return [base] + [base + pm.PLACEHOLDER.sub(str(r).zfill(width), tpl) for r in range(1, n)]


def next_revision(iid: str, kind: str, ids: dict, existing: list[str]) -> str:
    """The next revision of an item (#248): its base id with one more than the highest revision in use."""
    if not item_id_regex(kind, ids).fullmatch(iid):
        raise ItemIdError(f"not-an-item: {iid!r} is not a {kind} id of its format; re-triage names the rejected item")
    base, _ = revision_base(iid, kind, ids)
    used = [r for e in [iid, *existing] for b, r in [revision_base(e, kind, ids)] if b == base]
    tpl = str(pm.contract()["item_id"]["revision"])
    width = len(pm.PLACEHOLDER.search(tpl).group(1))
    return base + pm.PLACEHOLDER.sub(str(max(used, default=0) + 1).zfill(width), tpl)


def suggest_code(name: str, prefix: str = "") -> str:
    """A code recommended from a name (the setup recommends alike): the initials of its hyphen-joined words,
    or the one word upper-cased, after dropping the programme prefix (`shop-api` with prefix `shop` → API;
    `order-desk` → OD); '' when none fits item_id.code_pattern."""
    rest = name[len(prefix) + 1:] if prefix and name.startswith(prefix + "-") else name
    words = [w for w in re.split(r"[^A-Za-z0-9]+", rest) if w]
    while words and not words[0][0].isalpha():
        words.pop(0)
    if not words:
        return ""
    code = ("".join(w[0] for w in words) if len(words) > 1 else words[0]).upper()
    if len(code) < 2:
        code = (code + words[0][1:2].upper()) if len(words[0]) > 1 else ""
    code = code[:10]
    return code if re.fullmatch(pm.contract()["item_id"]["code_pattern"], code) else ""


def programme_slug(repos) -> str:
    """The programme's slug from its repo names: the hyphen-joined words every name starts with (`shop-meta`,
    `shop-api` → shop); with one name, that name without its last word. '' when there is none."""
    split = [str(n).split("/")[-1].split("-") for n in dict.fromkeys(repos or []) if n]
    if not split:
        return ""
    if len(split) == 1:
        return "-".join(split[0][:-1])
    out = []
    for words in zip(*split):
        if len(set(words)) != 1:
            break
        out.append(words[0])
    return "-".join(out) if all(len(s) > len(out) for s in split) else ""


def _code_hint(name: str, prefix: str = "") -> str:
    code = suggest_code(name, prefix) if name else ""
    return f" (recommended: {code}, from {name})" if code else ""


def render_item_id(kind: str, ids: dict, repo: str | None = None, issue: int | None = None,
                   existing=(), programme: str | None = None) -> str:
    """The id the kind's format gives an item filed on `repo` (its short code) from intake issue `issue`,
    with the next free number of the kind among `existing` ids. Raises ItemIdError naming the fix."""
    fmt = id_format(kind, ids)
    _slot_check(kind, fmt)
    where = f"the {kind} id format {fmt}"
    vals: dict[str, str] = {}
    slug = programme or programme_slug([*(ids.get("repo_codes") or {}), *(ids.get("repo_names") or []),
                                        *([repo] if repo else [])])
    for slot in ID_SLOT.findall(fmt):
        if slot == "prog":
            if not ids.get("programme_code"):
                raise ItemIdError(f"no-programme-code: {where} needs {{prog}}: set programme_code"
                                  f"{_code_hint(slug)} in the delivery file and apply the setup (it writes "
                                  f"policy.json)")
            vals[slot] = ids["programme_code"]
        elif slot == "repo":
            code = (ids.get("repo_codes") or {}).get(repo or "")
            if not code:
                raise ItemIdError(f"no-repo-code: {where} needs {{repo}}: set repos.{repo or '<repo>'}.code"
                                  f"{_code_hint(repo or '', slug)} in "
                                  f"the delivery file and apply the setup (it writes policy.json)"
                                  + ("" if repo else "; name the repo that holds the intake issue (--repo)"))
            vals[slot] = code
        elif slot == "issue":
            if not issue or int(issue) < 1:
                raise ItemIdError(f"no-issue: {where} needs {{issue}}: pass the intake issue number (--issue N)")
            vals[slot] = str(int(issue))
        elif slot == "KIND":
            vals[slot] = kind.upper()
    taken = set(existing)
    pinned = item_id_regex(kind, ids, vals)
    for slot in ID_SLOT.findall(fmt):
        if _nnn(slot):
            used = [int(m.group("nnn")) for e in taken if (m := pinned.fullmatch(e))]
            vals[slot] = str(max(used, default=0) + 1).zfill(_nnn(slot))
    iid = ID_SLOT.sub(lambda m: vals[m.group(1)], fmt)
    if iid in taken:
        raise ItemIdError(f"taken: {iid} is already an item id ({where}); the intake issue already has an item, "
                          f"so triage that item instead of minting a second id")
    if not item_id_ok(iid):
        raise ItemIdError(f"bad-format: {where} renders {iid!r}, outside the contract's item_id pattern; "
                          f"fix governance item_ids.{kind}")
    return iid


def item_id_example(kind: str, ids: dict, repo: str | None = None, issue: int | None = None) -> str:
    """A sample id of the kind's format, for refusals: the programme's codes where it declares them, the
    given repo's code and intake issue number when known."""
    fmt = id_format(kind, ids)
    codes = ids.get("repo_codes") or {}
    repos = list(codes.values())
    sample = {"prog": ids.get("programme_code") or "PROG",
              "repo": codes.get(repo or "") or (repos[0] if repos else "REPO"),
              "issue": str(issue) if issue else "31", "KIND": kind.upper()}
    return ID_SLOT.sub(lambda m: sample.get(m.group(1)) or "1".zfill(_nnn(m.group(1)) or 3), fmt)


def item_id_problems(iid: str, kind: str | None, ids: dict, repo: str | None = None,
                     issue: int | None = None) -> list[str]:
    """Refusals for an item id: the outer item_id rule, then (when the programme's formats are written,
    `ids` from id_policy or a governance file) the kind's format. `repo` (the repo that holds the intake
    issue) pins {repo} to its code and `issue` pins {issue}, so an id of another repo or issue is refused.
    Each names the expected format."""
    if not item_id_ok(iid):
        return [f"bad-item-id: {iid!r} does not match the contract's item_id"]
    if not kind or not ids.get("item_ids"):
        return []
    fixed = {}
    code = (ids.get("repo_codes") or {}).get(repo or "")
    if code:
        fixed["repo"] = code
    if issue:
        fixed["issue"] = str(int(issue))
    try:
        ok = item_id_regex(kind, ids).fullmatch(iid)
        pinned = item_id_regex(kind, ids, fixed).fullmatch(iid) if ok and fixed else ok
    except ItemIdError as e:
        return [str(e)]
    if pinned:
        return []
    example = item_id_example(kind, ids, repo, issue)
    if ok:
        bound = " and ".join(([f"{{repo}} {code} ({repo})"] if code else []) + ([f"{{issue}} {issue}"] if issue else []))
        return [f"bad-item-id: {iid!r} has the {kind} id format {id_format(kind, ids)} but not this intake's "
                f"{bound} (e.g. {example}); triage-item proposes one: prayog ids propose --kind {kind}"]
    return [f"bad-item-id: {iid!r} does not match the {kind} id format {id_format(kind, ids)} "
            f"(e.g. {example}); triage-item proposes one: prayog ids propose --kind {kind}"]


def initiative_of(path: Path) -> tuple[Path, str]:
    """(docs/prd root, item id): a candidate docs/prd/{id}/{n}.md takes its folder's name."""
    if path.stem.isdigit():
        return path.parent.parent, path.parent.name
    return path.parent, path.stem


def prd_items(root: Path) -> list[Path]:
    """Live PRDs and candidates under a docs/prd root, whatever the programme's id scheme."""
    return sorted(p for p in list(root.glob("*.md")) + list(root.glob("*/*.md"))
                  if item_id_ok(initiative_of(p)[1]))


def external_refs(prose: str, known: set[str], own: str) -> tuple[set[int], list[str]]:
    """Positions of another PRD's ids written as `<id> REQ-nn`, and short forms
    (`<last part of an id> REQ-nn`) that leave the PRD ambiguous."""
    ids = _id_alt("product")
    starts: set[int] = set()
    short: list[str] = []
    others = sorted(known - {own}, key=len, reverse=True)
    if others:
        for mm in re.finditer(r"(?<![\w-])(" + "|".join(map(re.escape, others)) + r")\s+(" + ids + r")\b", prose):
            starts.add(mm.start(2))
    tails = {k.rsplit("-", 1)[-1] for k in others}
    tails = {t for t in tails if t and t != own.rsplit("-", 1)[-1]}
    if tails:
        for mm in re.finditer(r"(?<![\w-])(" + "|".join(map(re.escape, sorted(tails))) + r")\s+(" + ids + r")\b", prose):
            if mm.start(2) not in starts:
                short.append(mm.group(0))
                starts.add(mm.start(2))
    return starts, short


def kind_from_id(repo: Path, iid: str) -> str | None:
    """The one kind whose id format (the repo's policy.json item_ids) the id matches, or None (no formats
    written, no match, or more than one: the `*` format alone never decides)."""
    ids = id_policy(repo)
    if not ids.get("item_ids"):
        return None
    formats = id_formats(ids)
    hits = []
    for kind in pm.contract()["kind_graphs"]:
        if kind not in formats:
            continue
        try:
            if item_id_regex(kind, ids).fullmatch(iid):
                hits.append(kind)
        except ItemIdError:
            continue
    return hits[0] if len(hits) == 1 else None


def item_formats_regex(repo: Path | None = None) -> str:
    """An item id as the programme's id formats write it (the contract's item_id.formats, with the repo's
    policy.json item_ids over them), never the generic id shape: `INIT-SAP-001-CTR-02` is not an item."""
    c = pm.contract()["item_id"]
    code = str(c["code_pattern"]).strip("^$")

    def slot(name: str) -> str:
        if name == "issue":
            return r"\d+"
        if re.fullmatch(r"n+", name):
            return r"\d{%d,}" % len(name)
        return code  # prog, repo, team, …: a code

    alts = ["".join(re.escape(p).replace(re.escape("{KIND}"), "[A-Z][A-Z0-9]*") if i % 2 == 0 else slot(p)
                    for i, p in enumerate(pm.PLACEHOLDER.split(fmt)))
            for fmt in id_formats(id_policy(repo) if repo else {}).values()]
    return "(?:" + "|".join(alts) + ")" + revision_regex()


def names_item(text: str, iid: str) -> bool:
    """Text (a path, a pull request title, a branch) names this item: the id as a whole token, never the start
    of a longer id — `INIT-X-010` does not name `INIT-X-010-001` (another item: `-` and digits continue an id),
    while `docs/solution/INIT-X-010-review.md` and `…/INIT-X-010-CTR-01/` name it."""
    return re.search(rf"(?<![A-Za-z0-9]){re.escape(iid)}(?![A-Za-z0-9]|-\d)", text or "") is not None


def item_from_branch(branch: str, repo: Path | None = None) -> str | None:
    """The item a branch names, from the contract's branch patterns (never a hand-written shape): every branch
    kind's pattern with {kind} the contract's kinds, {id} the item id pattern, the rest any one segment part;
    the most specific pattern that matches wins."""
    c = pm.contract()
    kinds = "|".join(re.escape(k) for k in c["kinds"])
    item = item_formats_regex(repo)
    task = id_fragment("TSK")
    ctr = next((id_fragment(k) for k, a in c["ids"]["artifact"].items() if a.get("name") == "contract"), r"(?!)")
    slot = {"kind": f"(?:{kinds})", "id": f"(?P<id>{item})", "task": f"(?:{task})", "wave": r"\d+",
            "lane": "(?:" + ("|".join(re.escape(x) for x in c["branches"].get("lanes") or []) or "(?!)") + ")",
            "contract": f"(?:{ctr})"}
    pats = [str(v) for v in c["branches"].values() if isinstance(v, str) and "{id}" in v]
    pats += [str(r.get("default")) for r in c["branches"]["roles"].values() if "{id}" in str(r.get("default"))]
    best = None
    for pat in sorted(set(pats), key=lambda x: -len(pm.PLACEHOLDER.sub("", x))):
        rx = "".join(re.escape(part) if i % 2 == 0 else (slot.get(part) or r"[^/]+?")
                     for i, part in enumerate(pm.PLACEHOLDER.split(pat)))
        mm = re.fullmatch(rx, branch or "")
        if mm:
            best = mm.group("id")
            break
    return best
