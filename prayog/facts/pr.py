"""A pull request's facts, read through the session's forge (gh) or handed in as a file, as the rules read them
(policy.Facts).

The file shape (--pr-json FILE) is what `view` returns: number, title, state, mergedAt, isDraft, headRefOid,
headRefName, baseRefName, author {login}, commits [{oid, parents (a count), authors [{login}] (the git author
first, then Co-Authored-By trailers, as GitHub lists them), committer {login, name, email}, github_signed}],
reviews [{author, body, state, submittedAt, editor, commit {oid}}] and comments [{author, body, createdAt,
editor}].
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
          f"commits(first:100){{nodes{{commit{{{_COMMIT}}}}}}} "
          "reviews(last:100){nodes{author{login} body state submittedAt editor{login} commit{oid}}} "
          "comments(last:100){nodes{author{login} body createdAt editor{login}}}}}}")
LIST_Q = ("query($o:String!,$r:String!){repository(owner:$o,name:$r){pullRequests(states:MERGED,first:100,"
          "orderBy:{field:UPDATED_AT,direction:DESC}){nodes{number title headRefName mergedAt}}}}")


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
        "reviews": [{"author": login(r.get("author")), "body": r.get("body") or "", "state": r.get("state"),
                     "submittedAt": r.get("submittedAt") or "", "editor": login(r.get("editor")),
                     "commit": {"oid": (r.get("commit") or {}).get("oid")}} for r in nodes("reviews")],
        "comments": [{"author": login(c.get("author")), "body": c.get("body") or "", "createdAt": c.get("createdAt") or "",
                      "editor": login(c.get("editor"))} for c in nodes("comments")],
    }


def merged(repo: Path, iid: str) -> list[dict]:
    """The merged pull requests that name the item in their title or head branch, latest merge first (listed
    directly, not through the search index, which lags)."""
    found = (_graphql(repo, LIST_Q).get("pullRequests") or {}).get("nodes") or []
    hits = [p for p in found if pm.names_item(p.get("title") or "", iid) or pm.names_item(p.get("headRefName") or "", iid)]
    return sorted(hits, key=lambda p: p.get("mergedAt") or "", reverse=True)


def read_file(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def notes(pr: dict) -> list[dict]:
    """Attestation sources in time order: Approve review bodies and pull-request comments together, as
    policy.Facts notes ({author, body, editor, url})."""
    out = [(r.get("submittedAt") or "", r) for r in pr.get("reviews") or [] if r.get("state") == "APPROVED"]
    out += [(c.get("createdAt") or "", c) for c in pr.get("comments") or []]
    return [{"author": (p.get("author") or {}).get("login") or "", "body": p.get("body") or "",
             "editor": (p.get("editor") or {}).get("login") or None, "url": None}
            for _, p in sorted(out, key=lambda x: x[0])]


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
        opener=(pr.get("author") or {}).get("login") or "", title=str(pr.get("title") or ""),
        draft=bool(pr.get("isDraft")),
        commits=[commit(c) for c in pr.get("commits") or []],
        reviews=[{"user": (r.get("author") or {}).get("login") or "", "state": r.get("state"),
                  "commit_id": (r.get("commit") or {}).get("oid")} for r in pr.get("reviews") or []],
        notes=notes(pr))


def read_contents(f: policy.Facts, repo: Path, algo: str) -> list[str]:
    """Read what the digest rule needs from the local clone (policy.wanted_contents): each attestation's
    facts-head that is the head or an ancestor of it goes into f.ancestors, and the signed files at the head and
    at those facts-heads into f.contents. Returns the facts-heads not in this clone (not checked here)."""
    missing = []
    for note in f.notes:
        got = policy.parse_attestation(note.get("body") or "")
        facts_head = str((got or {}).get("facts-head") or "")
        if not got or not git_repo.SHA.fullmatch(facts_head):
            continue
        if not git_repo.has_commit(repo, facts_head) or not git_repo.has_commit(repo, f.head_sha):
            missing.append(facts_head)
        elif git_repo.is_ancestor(repo, facts_head, f.head_sha):
            f.ancestors.add(facts_head)
    for ref, paths in policy.wanted_contents(f).items():
        f.contents[ref] = git_repo.file_digests(repo, ref, sorted(paths), algo)
    return missing



def from_view(view: dict) -> policy.Facts:
    """A task pull request read with `gh pr view --json` (task gate FIELDS) plus `labelEvents` (the issue
    timeline's labeled / unlabeled / head_ref_force_pushed events as {event, label, actor, created_at}) as the
    rules read it, with the times a local check compares (a commit's committedDate, a label event's time).
    Each commit may carry the forge's `parents` (a count), `committer` and `github_signed` (graphql_commits)."""
    f = to_facts({**view, "commits": [{**c, "parents": c.get("parents") or 0} for c in view.get("commits") or []]})
    for c, raw in zip(f.commits, view.get("commits") or []):
        c["at"] = raw.get("committedDate") or ""
    f.labels = [lb.get("name") for lb in view.get("labels") or [] if isinstance(lb, dict)]
    f.files = [{"filename": str(x.get("path")), "status": ""} for x in view.get("files") or [] if isinstance(x, dict)]
    f.label_events = [{"event": e.get("event"), "label": e.get("label"), "actor": e.get("actor"),
                       "at": e.get("created_at") or ""} for e in view.get("labelEvents") or []]
    return f


def graphql_commits(repo: Path, number: int | str) -> dict[str, dict]:
    """oid → the commit in the file shape, for the parents, committer and signature gh pr view leaves out."""
    return {c["oid"]: c for c in (view(repo, number) or {}).get("commits") or []}
