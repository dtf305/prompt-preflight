"""Task-type prompt skeletons. Each one is pre-flight-complete by construction:
it already has a target, a goal, and a definition of done, so filling it in gives a
request the agent won't have to come back and ask about.
"""
from __future__ import annotations

from typing import Dict

TEMPLATES: Dict[str, str] = {
    "bugfix": """\
Fix <what is broken> in <file or function>.
Currently: <wrong behaviour>. Expected: <correct behaviour>.
Done when: <test or check> passes.""",

    "feature": """\
Add <capability> to <file or module>.
Behaviour: <what it should do>, including <edge case>.
Constraints: <what not to change / no new dependencies>.
Done when: <test or acceptance check> passes.""",

    "refactor": """\
Refactor <target> to <goal: clarity / dedupe / smaller surface>.
Keep <public API / behaviour / tests> unchanged.
Done when: existing tests pass and <specific improvement> holds.""",

    "debug": """\
Investigate <symptom> in <area>.
Reproduce with: <steps or input>.
Report the root cause and the proposed fix before changing any code.""",

    "test": """\
Add tests for <target>, covering <normal, edge, and error cases>.
Done when: the new tests pass and exercise <the behaviour that matters>.""",

    "review": """\
Review <file or diff> for <concern: correctness / security / performance>.
Cite file:line and rank by severity. Do not change code; list findings.""",

    "perf": """\
Speed up <target>. Current: <metric or time>. Goal: <target metric>.
Measure before and after. Keep behaviour and tests unchanged.
Done when: <metric> improves and the tests still pass.""",
}

ORDER = ["bugfix", "feature", "refactor", "debug", "test", "review", "perf"]


def get(name: str) -> str:
    return TEMPLATES.get(name, "")


def listing() -> str:
    return "\n".join(f"  {name:9s} {TEMPLATES[name].splitlines()[0]}" for name in ORDER)
