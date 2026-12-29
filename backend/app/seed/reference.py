"""Turns a worked solution into a coding problem.

The solution shown to learners is the same code that produces the expected answers, so the
two can never disagree. The first answer is also written by hand as an independent check.
"""

from __future__ import annotations

import copy
import inspect
import typing
from collections import deque

from app.core.enums import Difficulty

LEVELS = {"E": Difficulty.EASY, "M": Difficulty.MEDIUM, "H": Difficulty.HARD}
TOPICS = {
    **dict.fromkeys(
        ["arrays", "hashing", "two-pointers", "sliding-window", "prefix-sum"], "arrays-and-hashing"
    ),
    **dict.fromkeys(["linked-lists", "stack", "queue"], "linked-lists-and-stacks"),
    **dict.fromkeys(["trees", "graphs"], "trees-and-graphs"),
    **dict.fromkeys(["intervals", "greedy"], "intervals-and-greedy"),
    "binary-search": "search",
    "dynamic-programming": "dynamic-programming",
}


class ListNode:
    def __init__(self, val=0, next=None):  # noqa: A002 - the name learners use
        self.val, self.next = val, next


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val, self.left, self.right = val, left, right


def to_list(values):
    head = None
    for value in reversed(values):
        head = ListNode(value, head)
    return head


def from_list(head):
    out = []
    while head:
        out.append(head.val)
        head = head.next
    return out


def to_tree(values):
    if not values:
        return None
    root = TreeNode(values[0])
    queue, rest = deque([root]), deque(values[1:])
    while queue and rest:
        node = queue.popleft()
        for side in ("left", "right"):
            if rest:
                value = rest.popleft()
                if value is not None:
                    child = TreeNode(value)
                    setattr(node, side, child)
                    queue.append(child)
    return root


def from_tree(root):
    out, queue = [], deque([root])
    while queue:
        node = queue.popleft()
        out.append(node.val if node else None)
        if node:
            queue.extend([node.left, node.right])
    while out and out[-1] is None:
        out.pop()
    return out


DECODE = {"json": lambda value: value, "list": to_list, "tree": to_tree}
ENCODE = {"json": lambda value: value, "list": from_list, "tree": from_tree}


def solve(code: str, spec: dict, args: list):
    """Run a Python solution on one test, the way the browser runner does."""
    scope = {name: getattr(typing, name) for name in ("List", "Optional", "Dict")}
    scope |= {"ListNode": ListNode, "TreeNode": TreeNode}
    exec(compile(code, spec["fn"], "exec"), scope)  # noqa: S102 - our own code, not a learner's
    values = [
        DECODE[kind](value)
        for value, (_, kind) in zip(copy.deepcopy(args), spec["params"], strict=True)
    ]
    return ENCODE[spec["returns"]](scope[spec["fn"]](*values))


PROBLEMS: list[dict] = []
SPECS: dict[str, dict] = {}


def problem(
    slug: str,
    title: str,
    skills: str,
    level: str,
    minutes: int,
    prompt: str,
    approach: str,
    hints: list[str],
    code: str,
    tests: list[tuple],
    first,
    *,
    kinds: str = "",
    returns: str = "json",
    compare: str = "exact",
) -> None:
    """`skills` is the main skill, then any others. `kinds` marks parameters: "head=list"."""
    code = code.strip("\n")
    scope: dict = {"ListNode": ListNode, "TreeNode": TreeNode}
    exec(compile(code, slug, "exec"), scope)  # noqa: S102 - our own code, not a learner's
    names = [name for name, value in scope.items() if inspect.isfunction(value)]
    fn = names[-1]
    special = dict(item.split("=") for item in kinds.split()) if kinds else {}
    spec = {
        "fn": fn,
        "params": [
            [name, special.get(name, "json")] for name in inspect.signature(scope[fn]).parameters
        ],
        "returns": returns,
        "compare": compare,
        "tests": [],
    }
    for args in tests:
        spec["tests"].append([list(args), solve(code, spec, list(args))])
    found = spec["tests"][0][1]
    if found != first or type(found) is not type(first):
        raise ValueError(f"{slug}: the solution gives {found!r}, but the answer is {first!r}")
    main, *others = skills.split()
    links = [{"skill_slug": main, "weight": 1.0}]
    links += [{"skill_slug": skill, "weight": 0.4} for skill in others]
    PROBLEMS.append(
        {
            "slug": slug,
            "title": title,
            "topic_slug": TOPICS[main],
            "difficulty": LEVELS[level],
            "estimated_minutes": minutes,
            "prompt_md": prompt,
            "solution_outline_md": f"{approach}\n\n```\n{code}\n```",
            "skills": links,
            "hints": hints,
        }
    )
    SPECS[slug] = spec
