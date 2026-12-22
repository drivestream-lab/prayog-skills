"""A pull request's facts, read through the session's forge (gh) or handed in as a file, as the rules read them
(policy.Facts).

The file shape (--pr-json FILE) is what `view` returns: number, title, state, mergedAt, isDraft, headRefOid,
headRefName, baseRefName, author {login} and commits [{oid, parents (a count), authors [{login}] (the git author
first, then Co-Authored-By trailers, as GitHub lists them), committer {login, name, email}, github_signed}].
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from prayog import manifest as pm
from prayog.facts import forge
from prayog.facts import repo as git_repo
from prayog.rules import policy


class GraphQLError(RuntimeError):
    """GitHub answered the query with `errors` (a malformed query, or a field the token cannot read)."""


_COMMIT = ("oid parents{totalCount} authors(first:20){nodes{user{login}}} committer{name email user{login}} "
           "signature{isValid wasSignedByGitHub}")
VIEW_Q = ("query($o:String!,$r:String!,$n:Int!){repository(owner:$o,name:$r){pullRequest(number:$n){"
          "number title state mergedAt isDraft headRefOid headRefName baseRefName author{login} "
          f"commits(first:100){{nodes{{commit{{{_COMMIT}}}}}}}}}}}}}")
LIST_Q = ("query($o:String!,$r:String!){repository(owner:$o,name:$r){pullRequests(states:[OPEN,MERGED],first:100,"
          "orderBy:{field:UPDATED_AT,direction:DESC}){nodes{number title state headRefName baseRefName headRefOid "
          "mergedAt reviews(last:50){nodes{author{login} state commit{oid}}}}}}}")


def _gh(repo: Path, *args: str) -> Any:
    """gh's JSON answer, or None; a GraphQL `errors` answer raises GraphQLError (never read as "nothing found")."""
    r = forge.gh(*args, cwd=repo)
    if r is None:
        return None
    try:
        out = json.loads(r.stdout)
    except json.JSONDecodeError:
        return None
    if isinstance(out, dict) and out.get("errors"):
        raise GraphQLError("; ".join(str((e or {}).get("message") or e) for e in out["errors"]))
    return out if r.returncode == 0 else None


def _graphql(repo: Path, query: str, **ints: int) -> dict:
    slug = git_repo.slug(repo)
    if not slug:
        return {}
    args = ["api", "graphql", "-f", f"query={query}", "-f", f"o={slug[0]}", "-f", f"r={slug[1]}"]
    args += [f"-F{k}={v}" for k, v in ints.items()]
    return (((_gh(repo, *args) or {}).get("data") or {}).get("repository") or {})


def commit_of(c: dict) -> dict:
    """A GraphQL commit node in the file shape. A merge GitHub makes on the web has no committer user (login
    ''): its committer is the git identity `GitHub <noreply@github.com>`, and GitHub signs it."""
    login = lambda o: {"login": ((o or {}).get("user") or {}).get("login") or ""}  # noqa: E731
    cm, sig = c.get("committer") or {}, c.get("signature") or {}
    return {"oid": c.get("oid"), "parents": (c.get("parents") or {}).get("totalCount", 0),
            "authors": [login(a) for a in (c.get("authors") or {}).get("nodes") or []],
            "committer": login(cm) | {"name": cm.get("name") or "", "email": cm.get("email") or ""},
            "github_signed": bool(sig.get("isValid") and sig.get("wasSignedByGitHub"))}


def view(repo: Path, number: int | str) -> dict | None:
    """The pull request in the file shape, or None when it cannot be read."""
    if not str(number).isdigit():
        return None
    d = _graphql(repo, VIEW_Q, n=int(number)).get("pullRequest")
    if not d:
        return None
    nodes = lambda k: (d.get(k) or {}).get("nodes") or []  # noqa: E731
    login = lambda o: {"login": (o or {}).get("login") or ""}  # noqa: E731
    return {
        "number": d.get("number"), "title": d.get("title") or "", "state": d.get("state"),
        "mergedAt": d.get("mergedAt"), "isDraft": bool(d.get("isDraft")), "headRefOid": d.get("headRefOid"),
        "headRefName": d.get("headRefName") or "", "baseRefName": d.get("baseRefName") or "",
        "author": login(d.get("author")),
        "commits": [commit_of(c.get("commit") or {}) for c in nodes("commits")],
    }


def item_prs(repo: Path, iid: str) -> list[dict] | None:
    """The open and merged pull requests that name the item in their title or head branch (listed directly, not
    through the search index, which lags): {number, title, state, headRefName, baseRefName, headRefOid, mergedAt,
    reviews: [{author, state, commit}] in the order they were submitted}; None when they cannot be read."""
    data = _graphql(repo, LIST_Q)
    if not data:
        return None
    found = (data.get("pullRequests") or {}).get("nodes") or []
    out = []
    for p in found:
        if not (pm.names_item(p.get("title") or "", iid) or pm.names_item(p.get("headRefName") or "", iid)):
            continue
        reviews = [{"author": ((r.get("author") or {}).get("login") or ""), "state": r.get("state"),
                    "commit": ((r.get("commit") or {}).get("oid") or "")} for r in (p.get("reviews") or {}).get("nodes") or []]
        out.append({k: p.get(k) for k in ("number", "title", "state", "headRefName", "baseRefName", "headRefOid",
                                          "mergedAt")} | {"reviews": reviews})
    return out


def merged(repo: Path, iid: str) -> list[dict] | None:
    """The merged pull requests of the item (item_prs), latest merge first; None when they cannot be read."""
    prs = item_prs(repo, iid)
    if prs is None:
        return None
    return sorted((p for p in prs if p.get("state") == "MERGED"), key=lambda p: p.get("mergedAt") or "", reverse=True)


def read_file(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def to_facts(pr: dict) -> policy.Facts:
    """The pull request as the rules read it."""
    def commit(c: dict) -> dict:
        cm = c.get("committer") or {}
        return {"sha": c.get("oid"), "author": ((c.get("authors") or [{}])[0] or {}).get("login") or None,
                "committer": cm.get("login") or None, "committer_email": cm.get("email") or None,
                "github_signed": bool(c.get("github_signed")), "parents": [None] * int(c.get("parents") or 0)}
    return policy.Facts(
        number=int(pr.get("number") or 0), head_sha=str(pr.get("headRefOid") or ""),
        head_ref=str(pr.get("headRefName") or ""), base_ref=str(pr.get("baseRefName") or ""),
        opener=(pr.get("author") or {}).get("login") or "",
        commits=[commit(c) for c in pr.get("commits") or []])


def from_view(view: dict) -> policy.Facts:
    """A task pull request read with `gh pr view --json` (task gate FIELDS) plus `labelEvents` (the issue
    timeline's labeled / unlabeled events as {event, label, actor, created_at}) as the rules read it. Each commit
    may carry the forge's `parents` (a count), `committer` and `github_signed` (graphql_commits)."""
    f = to_facts({**view, "commits": [{**c, "parents": c.get("parents") or 0} for c in view.get("commits") or []]})
    f.labels = [lb.get("name") for lb in view.get("labels") or [] if isinstance(lb, dict)]
    f.files = [{"filename": str(x.get("path")), "status": ""} for x in view.get("files") or [] if isinstance(x, dict)]
    f.label_events = [{"event": e.get("event"), "label": e.get("label"), "actor": e.get("actor")}
                      for e in view.get("labelEvents") or []]
    return f


def graphql_commits(repo: Path, number: int | str) -> dict[str, dict]:
    """oid → the commit in the file shape, for the parents, committer and signature gh pr view leaves out."""
    return {c["oid"]: c for c in (view(repo, number) or {}).get("commits") or []}
