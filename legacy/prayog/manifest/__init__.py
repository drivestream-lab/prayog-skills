"""Shared parsing and contract lookups for prayog's rules and commands (stdlib only): one namespace, `pm`.

Every rule and command reads the contract and parses papers through here; none parses on its own or
copies a vocabulary. Vocabularies, lanes, decision ownership and workflow outcomes come from
delivery-contract.lock.json (generated from delivery-contract.yaml and workflow.yaml by
tools/gen_contract_lock.py). Each section lives in its own module; callers use `pm.<name>` only.
"""
from prayog.manifest._contract import *  # noqa: F401,F403
from prayog.manifest._text import *  # noqa: F401,F403
from prayog.manifest._ids import *  # noqa: F401,F403
from prayog.manifest._scope import *  # noqa: F401,F403
from prayog.manifest._repo import *  # noqa: F401,F403
from prayog.manifest._forge import *  # noqa: F401,F403
from prayog.manifest._checks import *  # noqa: F401,F403
from prayog.manifest._loops import *  # noqa: F401,F403
from prayog.manifest._programme import *  # noqa: F401,F403
from prayog.manifest._judge import *  # noqa: F401,F403
from prayog.manifest._grounding import *  # noqa: F401,F403
from prayog.manifest._send_back import *  # noqa: F401,F403
from prayog.manifest._sources import *  # noqa: F401,F403
from prayog.manifest._upstream import *  # noqa: F401,F403
from prayog.manifest._assumptions import *  # noqa: F401,F403
from prayog.manifest._weeks import *  # noqa: F401,F403
from prayog.manifest._objective import *  # noqa: F401,F403
from prayog.manifest._estimates import *  # noqa: F401,F403
from prayog.manifest._context import *  # noqa: F401,F403
