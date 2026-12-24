"""Whether a change list that touches skills or formats also touches evals."""


def skills_or_formats_need_evals(paths: list[str]) -> bool:
    touched = False
    evals = False
    for path in paths:
        if path.startswith("skills/") or path.startswith("formats/"):
            touched = True
        if path.startswith("evals/"):
            evals = True
    return (not touched) or evals
