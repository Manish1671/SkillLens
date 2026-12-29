"""The larger bank: reference answers for new problems, and programs that print what we say."""

import contextlib
import copy
import io
from bisect import bisect_left
from collections import Counter
from itertools import combinations

import pytest
from app.seed.aptitude_rows import APTITUDE_ROWS
from app.seed.coding_bank_more import MORE_PROBLEMS, MORE_SPECS
from app.seed.core_bank import CODE_READING
from app.seed.interview_bank import INTERVIEW_CATEGORIES, INTERVIEW_QUESTIONS
from app.seed.mock_bank import MOCKS
from app.seed.runner import ALL_PROBLEMS
from tests.test_content_bank import _subarrays, _tree, _unordered


def _spiral(matrix):
    out = []
    while matrix:
        out += matrix[0]
        matrix = [list(row) for row in zip(*matrix[1:], strict=True)][::-1]
    return out


def _run(nums):
    values = set(nums)
    best = 0
    for start in values:
        length = 1
        while start + length in values:
            length += 1
        best = max(best, length)
    return best


def _levels(root):
    out, row = [], [root] if root else []
    while row:
        out.append([node["v"] for node in row])
        row = [child for node in row for child in (node["l"], node["r"]) if child]
    return out


def _mirror(a, b):
    if a is None or b is None:
        return a is b
    return a["v"] == b["v"] and _mirror(a["l"], b["r"]) and _mirror(a["r"], b["l"])


def _in_order(node):
    return [*_in_order(node["l"]), node["v"], *_in_order(node["r"])] if node else []


def _rot(grid):
    minutes = 0
    while any(1 in row for row in grid):
        fresh = [
            (r, c)
            for r, row in enumerate(grid)
            for c, cell in enumerate(row)
            if cell == 1
            and any(
                0 <= y < len(grid) and 0 <= x < len(row) and grid[y][x] == 2
                for y, x in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1))
            )
        ]
        if not fresh:
            return -1
        for r, c in fresh:
            grid[r][c] = 2
        minutes += 1
    return minutes


def _primes(n):
    flags = [False, False] + [True] * max(0, n - 2)
    for p in range(2, int(n**0.5) + 1):
        if flags[p]:
            flags[p * p :: p] = [False] * len(flags[p * p :: p])
    return sum(flags[:n])


def _longest_increasing(nums):
    tails = []
    for value in nums:
        place = bisect_left(tails, value)
        tails[place : place + 1] = [value]
    return len(tails)


def _anagrams(words):
    groups = {}
    for word in words:
        groups.setdefault("".join(sorted(word)), []).append(word)
    return list(groups.values())


def _palindrome(text):
    clean = [char.lower() for char in text if char.isalnum()]
    return clean == clean[::-1]


SOLUTIONS = {
    "missing-number": lambda nums: next(n for n in range(len(nums) + 1) if n not in nums),
    "second-largest": lambda nums: (sorted(set(nums))[-2:-1] or [-1])[0],
    "count-primes": _primes,
    "spiral-order": _spiral,
    "majority-element": lambda nums: Counter(nums).most_common(1)[0][0],
    "first-unique-char": lambda s: next((i for i, c in enumerate(s) if s.count(c) == 1), -1),
    "group-anagrams": _anagrams,
    "longest-run": _run,
    "move-zeros": lambda nums: sorted(nums, key=lambda value: value == 0),
    "clean-palindrome": _palindrome,
    "subarrays-with-sum": lambda nums, k: sum(sum(part) == k for part in _subarrays(nums)),
    "middle-of-list": lambda head: head[len(head) // 2 :],
    "remove-nth-last": lambda head, n: head[: len(head) - n] + head[len(head) - n + 1 :],
    "days-until-warmer": lambda temps: [
        next((j - i for j in range(i + 1, len(temps)) if temps[j] > temps[i]), 0)
        for i in range(len(temps))
    ],
    "mirror-tree": lambda root: _mirror(_tree(root), _tree(root)),
    "tree-levels": lambda root: _levels(_tree(root)),
    "valid-bst": lambda root: (
        (order := _in_order(_tree(root))) == sorted(order) and len(set(order)) == len(order)
    ),
    "spreading-rot": _rot,
    "eating-speed": lambda piles, hours: next(
        k for k in range(1, max(piles) + 1) if sum(-(-pile // k) for pile in piles) <= hours
    ),
    "rooms-needed": lambda meetings: max(
        (sum(a <= start < b for a, b in meetings) for start, _ in meetings), default=0
    ),
    "longest-increasing": _longest_increasing,
    "split-equally": lambda nums: any(
        2 * sum(part) == sum(nums)
        for size in range(1, len(nums))
        for part in combinations(nums, size)
    ),
}


@pytest.mark.parametrize("slug", sorted(MORE_SPECS))
def test_new_code_tests_match_a_reference_solution(slug: str) -> None:
    spec = MORE_SPECS[slug]
    for args, expected in spec["tests"]:
        assert len(args) == len(spec["params"])
        actual = SOLUTIONS[slug](*copy.deepcopy(args))
        if spec["compare"] == "sets":
            assert _unordered(actual) == _unordered(expected), (slug, args)
        else:
            assert actual == expected, (slug, args)
            assert type(actual) is type(expected)


@pytest.mark.parametrize("item", CODE_READING, ids=lambda item: item[1])
def test_programs_print_the_answer_we_mark_as_right(item: tuple) -> None:
    printed = io.StringIO()
    with contextlib.redirect_stdout(printed):
        exec(item[3], {})
    assert printed.getvalue().strip() == item[4]
    assert item[4] not in item[5]


def test_aptitude_rows_have_one_answer_and_three_others() -> None:
    prompts = [(row[3], row[4]) for row in APTITUDE_ROWS]
    assert len(prompts) == len(set(prompts))
    for row in APTITUDE_ROWS:
        assert len({row[4], *row[5]}) == 4, row[1]


def test_every_test_can_be_filled_without_repeats() -> None:
    """Enough questions for two different full tests in a row, and a problem for each level."""
    quizzes = Counter(p["skills"][0]["skill_slug"] for p in ALL_PROBLEMS if p.get("quiz_spec"))
    coding = Counter(
        (p["skills"][0]["skill_slug"], p["difficulty"].value)
        for p in ALL_PROBLEMS
        if not p.get("quiz_spec")
    )
    assert len({mock["key"] for mock in MOCKS}) == len(MOCKS)
    for mock in MOCKS:
        assert len(mock["key"]) <= 40 and mock["sections"]
        keys = [(part["kind"], part["dimension"]) for part in mock["sections"]]
        assert len(keys) == len(set(keys)), mock["key"]
        for part in mock["sections"]:
            if part["kind"] == "quiz":
                pool = sum(quizzes[skill] for skill in part["skills"])
                assert pool >= part["count"], (mock["key"], part["dimension"])
            for level in part.get("levels", ()):
                pool = sum(coding[skill, level] for skill in part["skills"])
                assert pool >= 2 * part["levels"].count(level), (mock["key"], level)


def test_new_problems_are_complete() -> None:
    assert {item["slug"] for item in MORE_PROBLEMS} == set(MORE_SPECS) == set(SOLUTIONS)


def test_interview_questions_are_well_formed() -> None:
    categories = {item["key"] for item in INTERVIEW_CATEGORIES}
    slugs = [item["slug"] for item in INTERVIEW_QUESTIONS]
    assert len(slugs) == len(set(slugs)) >= 40
    for item in INTERVIEW_QUESTIONS:
        assert item["category"] in categories and len(item["slug"]) <= 80
        assert len(item["tips"]) >= 2 and item["looking_for"]
    counts = Counter(item["category"] for item in INTERVIEW_QUESTIONS)
    assert min(counts.values()) >= 7
