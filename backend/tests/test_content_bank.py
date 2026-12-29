"""Every question a learner sees must be answerable, and every code test must be right."""

import copy
import sqlite3
from collections import Counter, deque

import pytest
from app.core.enums import ActivityKind
from app.seed.coding_bank import CODE_SPECS
from app.seed.companies import COMPANIES
from app.seed.lessons import LESSONS
from app.seed.mock_bank import MOCKS
from app.seed.quiz_bank import APTITUDE_SKILLS, CORE_CS_EXTRA_SKILLS, QUIZ_BANK, SQL_EXPLANATIONS
from app.seed.quiz_bank_more import MORE_QUIZZES
from app.seed.runner import ALL_CODE_SPECS, ALL_PROBLEMS, ALL_SKILLS
from app.seed.sheet import SHEET
from app.seed.sql_bank import SQL_SPECS

# Linked lists stay as arrays here; trees are {"v", "l", "r"} dictionaries.


def _tree(values):
    if not values:
        return None
    nodes = [None if v is None else {"v": v, "l": None, "r": None} for v in values]
    rest = deque(nodes[1:])
    for node in nodes:
        if node:
            for side in "lr":
                if rest:
                    node[side] = rest.popleft()
    return nodes[0]


def _tree_values(root):
    out, queue = [], deque([root])
    while queue:
        node = queue.popleft()
        out.append(node["v"] if node else None)
        if node:
            queue.extend([node["l"], node["r"]])
    while out and out[-1] is None:
        out.pop()
    return out


def _pairs(nums, target, base=0):
    return next(
        [i + base, j + base]
        for i in range(len(nums))
        for j in range(i + 1, len(nums))
        if nums[i] + nums[j] == target
    )


def _subarrays(nums):
    return [nums[i:j] for i in range(len(nums)) for j in range(i + 1, len(nums) + 1)]


def _product(values):
    result = 1
    for value in values:
        result *= value
    return result


def _merge(intervals):
    out = []
    for start, end in sorted(intervals):
        if out and start <= out[-1][1]:
            out[-1][1] = max(out[-1][1], end)
        else:
            out.append([start, end])
    return out


def _three_sum(nums):
    n = len(nums)
    found = {
        tuple(sorted((nums[i], nums[j], nums[k])))
        for i in range(n)
        for j in range(i + 1, n)
        for k in range(j + 1, n)
        if nums[i] + nums[j] + nums[k] == 0
    }
    return [list(item) for item in found]


def _valid(s):
    stack = []
    for char in s:
        if char in "([{":
            stack.append(char)
        elif not stack or stack.pop() + char not in ("()", "[]", "{}"):
            return False
    return not stack


def _queue(ops):
    queue, out = deque(), []
    for name, *args in ops:
        if name == "push":
            queue.append(args[0])
            out.append(None)
        elif name == "empty":
            out.append(not queue)
        else:
            out.append(queue.popleft() if name == "pop" else queue[0])
    return out


def _depth(node):
    return 0 if node is None else 1 + max(_depth(node["l"]), _depth(node["r"]))


def _invert(node):
    if node:
        node["l"], node["r"] = _invert(node["r"]), _invert(node["l"])
    return node


def _islands(grid):
    land = {(r, c) for r, row in enumerate(grid) for c, cell in enumerate(row) if cell}
    count = 0
    while land:
        count += 1
        stack = [land.pop()]
        while stack:
            r, c = stack.pop()
            for cell in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if cell in land:
                    land.remove(cell)
                    stack.append(cell)
    return count


def _stairs(n):
    a, b = 1, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def _rob(nums):
    take, skip = 0, 0
    for value in nums:
        take, skip = skip + value, max(skip, take)
    return max(take, skip)


def _coins(coins, amount):
    best = [0] + [float("inf")] * amount
    for total in range(1, amount + 1):
        best[total] = min((best[total - c] + 1 for c in coins if c <= total), default=float("inf"))
    return -1 if best[amount] == float("inf") else best[amount]


def _jump(nums):
    reach = 0
    for index, value in enumerate(nums):
        if index > reach:
            return False
        reach = max(reach, index + value)
    return True


def _cookies(greed, sizes):
    fed, greed = 0, sorted(greed)
    for size in sorted(sizes):
        if fed < len(greed) and size >= greed[fed]:
            fed += 1
    return fed


def _non_overlapping(intervals):
    count, last = 0, float("-inf")
    for start, end in sorted(intervals, key=lambda item: item[1]):
        if start >= last:
            count, last = count + 1, end
    return count


def _finish(n, pairs):
    done = set()
    for _ in range(n):
        done |= {
            c for c in range(n) if all(before in done for after, before in pairs if after == c)
        }
    return len(done) == n


def _trap(height):
    return sum(min(max(height[: i + 1]), max(height[i:])) - value for i, value in enumerate(height))


def _edit(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        previous, row[0] = row[0], i
        for j, y in enumerate(b, 1):
            previous, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, previous + (x != y))
    return row[-1]


def _window(s, t):
    need = Counter(t)
    options = [part for part in _subarrays(s) if not need - Counter(part)]
    return min(options, key=len, default="")


SOLUTIONS = {
    "pair-sum-lookup": _pairs,
    "contains-duplicate": lambda nums: len(set(nums)) < len(nums),
    "max-profit-single-trade": lambda p: max(max(p[i:]) - p[i] for i in range(len(p))),
    "product-except-self": lambda nums: [
        _product(nums[:i] + nums[i + 1 :]) for i in range(len(nums))
    ],
    "max-subarray-sum": lambda nums: max(map(sum, _subarrays(nums))),
    "merge-intervals": _merge,
    "sorted-pair-sum": lambda nums, target: _pairs(nums, target, 1),
    "three-sum-zero": _three_sum,
    "longest-unique-substring": lambda s: max(
        (len(part) for part in _subarrays(s) if len(set(part)) == len(part)), default=0
    ),
    "min-subarray-sum-target": lambda nums, target: min(
        (len(part) for part in _subarrays(nums) if sum(part) >= target), default=0
    ),
    "classic-binary-search": lambda nums, t: nums.index(t) if t in nums else -1,
    "search-rotated-array": lambda nums, t: nums.index(t) if t in nums else -1,
    "reverse-linked-list": lambda head: head[::-1],
    "valid-parentheses": _valid,
    "queue-with-stacks": _queue,
    "max-tree-depth": lambda root: _depth(_tree(root)),
    "count-islands": _islands,
    "climbing-stairs": _stairs,
    "house-robber": _rob,
    "coin-change-min": _coins,
    "jump-game": _jump,
    "assign-cookies": _cookies,
    "max-non-overlapping": _non_overlapping,
    "next-greater-element": lambda nums: [
        next((later for later in nums[i + 1 :] if later > value), -1)
        for i, value in enumerate(nums)
    ],
    "recent-calls": lambda times: [
        sum(t - 3000 <= earlier <= t for earlier in times) for t in times
    ],
    "merge-sorted-lists": lambda a, b: sorted(a + b),
    "invert-tree": lambda root: _tree_values(_invert(_tree(root))),
    "course-schedule": _finish,
    "trapping-rain-water": _trap,
    "edit-distance": _edit,
    "min-window-substring": _window,
}


def _unordered(value):
    if isinstance(value, list):
        return sorted((_unordered(item) for item in value), key=repr)
    return value


@pytest.mark.parametrize("slug", sorted(CODE_SPECS))
def test_code_tests_match_a_reference_solution(slug: str) -> None:
    spec = CODE_SPECS[slug]
    for args, expected in spec["tests"]:
        assert len(args) == len(spec["params"])
        actual = SOLUTIONS[slug](*copy.deepcopy(args))
        if spec["compare"] == "sets":
            assert _unordered(actual) == _unordered(expected), (slug, args)
        else:
            assert actual == expected, (slug, args)
            assert type(actual) is type(expected)


def test_every_coding_problem_can_be_run() -> None:
    coding = {item["slug"] for item in ALL_PROBLEMS if not item.get("quiz_spec")}
    assert coding == set(ALL_CODE_SPECS)
    assert all(item["solution_outline_md"] for item in ALL_PROBLEMS if item["slug"] in coding)


def test_slugs_are_unique_and_quizzes_explain_themselves() -> None:
    slugs = [item["slug"] for item in ALL_PROBLEMS]
    assert len(slugs) == len(set(slugs))
    for item in ALL_PROBLEMS:
        spec = item.get("quiz_spec")
        if spec is None:
            continue
        labels = [option["label"] for option in spec["options"]]
        assert len(labels) == 4 == len(set(labels)), item["slug"]
        assert spec["correct_option_id"] in {option["id"] for option in spec["options"]}
        assert spec.get("explanation") or SQL_EXPLANATIONS.get(item["slug"]), item["slug"]


def test_every_skill_can_be_assessed() -> None:
    quizzes = Counter(
        link["skill_slug"]
        for item in ALL_PROBLEMS
        if item.get("activity_kind") == ActivityKind.QUIZ
        for link in item["skills"]
        if float(link["weight"]) >= 1
    )
    assert all(quizzes[skill["slug"]] >= 2 for skill in ALL_SKILLS)


def test_answers_are_spread_across_positions() -> None:
    for bank in (QUIZ_BANK, MORE_QUIZZES):
        share = Counter(item["quiz_spec"]["correct_option_id"] for item in bank)
        assert max(share.values()) <= len(bank) * 0.4
    assert len(CORE_CS_EXTRA_SKILLS) == len(APTITUDE_SKILLS) == 3


def test_content_only_names_real_skills() -> None:
    skills = {skill["slug"] for skill in ALL_SKILLS}
    assert set(LESSONS) == skills
    assert {item["skill_slug"] for item in SHEET} <= skills
    assert len({item["slug"] for item in SHEET}) == len(SHEET)
    for company in COMPANIES:
        assert set(company["weights"]) <= skills | {"projects", "interview"}
    for mock in MOCKS:
        assert all(set(section["skills"]) <= skills for section in mock["sections"])


@pytest.mark.parametrize("slug", sorted(LESSONS))
def test_lesson_examples_are_valid(slug: str) -> None:
    lesson = LESSONS[slug]
    assert len(lesson["when"]) >= 3 and len(lesson["pitfalls"]) >= 3 and lesson["asked"]
    if lesson["language"] == "python":
        compile(lesson["code"], slug, "exec")


def test_lesson_templates_give_right_answers() -> None:
    def call(slug: str, name: str, *args):
        scope: dict = {}
        exec(LESSONS[slug]["code"], scope)
        return scope[name](*args)

    assert call("arrays", "max_subarray", [-2, 1, -3, 4, -1, 2, 1, -5, 4]) == 6
    assert call("hashing", "two_sum", [3, 2, 4], 6) == [1, 2]
    assert call("two-pointers", "pair_with_sum", [1, 2, 5, 9], 11) == [1, 3]
    assert call("sliding-window", "longest_unique", "abba") == 2
    assert call("prefix-sum", "count_subarrays", [1, -1, 0], 0) == 3
    assert call("stack", "next_greater", [2, 1, 2, 4, 3]) == [4, 2, 4, -1, -1]
    assert call("queue", "window_max", [1, 3, -1, -3, 5, 3, 6, 7], 3) == [3, 3, 5, 5, 6, 7]
    assert call("graphs", "shortest_steps", {1: [2, 3], 2: [4], 3: [4], 4: []}, 1, 4) == 2
    assert call("binary-search", "first_true", 0, 10, lambda n: n * n >= 30) == 6
    assert call("intervals", "merge", [[1, 3], [2, 6], [8, 9]]) == [[1, 6], [8, 9]]
    assert call("greedy", "can_jump", [3, 2, 1, 0, 4]) is False
    assert call("dynamic-programming", "coin_change", [1, 3, 4], 6) == 2


def _lesson_code(slug: str) -> dict:
    scope: dict = {}
    for part in LESSONS[slug]["parts"]:
        if part["code"]:
            exec(part["code"], scope)
    return scope


def test_every_lesson_is_complete() -> None:
    for slug, lesson in LESSONS.items():
        assert len(lesson["parts"]) >= 3, slug
        assert len(lesson["example"]["steps"]) >= 3 and lesson["example"]["answer"], slug
        assert len(lesson["check"]) >= 3, slug
        assert 5 <= lesson["minutes"] <= 15, slug


def test_second_patterns_give_right_answers() -> None:
    code = {slug: _lesson_code(slug) for slug in LESSONS if LESSONS[slug]["language"] == "python"}
    assert code["arrays"]["move_zeros"]([0, 1, 0, 3, 12]) == [1, 3, 12, 0, 0]
    groups = code["hashing"]["group_anagrams"](["eat", "tea", "tan", "ate", "nat", "bat"])
    assert groups == [["eat", "tea", "ate"], ["tan", "nat"], ["bat"]]
    assert code["two-pointers"]["three_sum"]([-1, 0, 1, 2, -1, -4]) == [[-1, -1, 2], [-1, 0, 1]]
    assert code["sliding-window"]["shortest_with_sum"]([2, 3, 1, 2, 4, 3], 7) == 2
    assert code["sliding-window"]["shortest_with_sum"]([1, 1], 7) == 0
    prefix = code["prefix-sum"]["build"]([2, 1, -1, 3])
    assert code["prefix-sum"]["range_sum"](prefix, 1, 3) == 3
    assert code["stack"]["is_balanced"]("a[(b)]{}") and not code["stack"]["is_balanced"]("([)]")
    queue = code["queue"]["TwoStackQueue"]()
    queue.push(1), queue.push(2)
    assert queue.pop() == 1
    queue.push(3)
    assert [queue.pop(), queue.pop()] == [2, 3]
    assert code["graphs"]["order_tasks"](4, [(1, 0), (2, 0), (3, 1), (3, 2)]) == [0, 1, 2, 3]
    assert code["graphs"]["order_tasks"](2, [(1, 0), (0, 1)]) == []
    assert code["binary-search"]["count_equal"]([1, 2, 2, 2, 5], 2) == 3
    assert code["intervals"]["rooms_needed"]([[0, 30], [5, 10], [10, 20]]) == 2
    assert code["greedy"]["join_ropes"]([4, 3, 2, 6]) == 29
    assert code["dynamic-programming"]["knapsack"]([(1, 1), (3, 4), (4, 5), (5, 7)], 7) == 9
    assert code["oop"]["Car"](code["oop"]["Engine"]()).start() == "running"

    class Node:
        def __init__(self, val, nxt=None, left=None, right=None):
            self.val, self.next, self.left, self.right = val, nxt, left, right

    node = code["linked-lists"]["merge_two"](Node(1, Node(4)), Node(2, Node(3)), Node)
    values = []
    while node:
        values.append(node.val)
        node = node.next
    assert values == [1, 2, 3, 4]
    wrong = Node(5, left=Node(3, right=Node(6)), right=Node(8))
    right = Node(5, left=Node(3, right=Node(4)), right=Node(8))
    assert code["trees"]["is_search_tree"](right) and not code["trees"]["is_search_tree"](wrong)


def test_worked_examples_match_the_code() -> None:
    def call(slug: str, name: str, *args):
        scope: dict = {}
        exec(LESSONS[slug]["code"], scope)
        return scope[name](*args)

    assert call("arrays", "max_subarray", [4, -6, 5, -1, 3]) == 7
    assert call("arrays", "max_subarray", [-3, -1, -2]) == -1
    assert call("hashing", "two_sum", [8, 3, 11, 6], 9) == [1, 3]
    assert call("two-pointers", "pair_with_sum", [1, 4, 6, 8, 11], 14) == [2, 3]
    assert call("sliding-window", "longest_unique", "pwwkew") == 3
    assert call("prefix-sum", "count_subarrays", [2, 1, -1, 3], 3) == 3
    assert call("stack", "next_greater", [5, 3, 4, 6]) == [6, 4, 6, -1]
    assert call("queue", "window_max", [4, 2, 5, 1], 2) == [4, 5, 5]
    links = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": ["E"], "E": []}
    assert call("graphs", "shortest_steps", links, "A", "E") == 3
    piles = [3, 6, 7, 11]

    def fast_enough(speed: int) -> bool:
        return sum((pile + speed - 1) // speed for pile in piles) <= 8

    assert call("binary-search", "first_true", 1, 11, fast_enough) == 4
    assert call("intervals", "merge", [[1, 4], [8, 10], [3, 6], [9, 9]]) == [[1, 6], [8, 10]]
    assert call("greedy", "can_jump", [2, 0, 1, 0, 4]) is False
    assert call("dynamic-programming", "coin_change", [1, 3, 4], 6) == 2


def test_lesson_sql_runs() -> None:
    db = sqlite3.connect(":memory:")
    db.executescript(
        """
        CREATE TABLE employees (id INTEGER, name TEXT, department TEXT, salary INTEGER,
                                manager_id INTEGER, active INTEGER);
        INSERT INTO employees VALUES (1, 'A', 'x', 90, NULL, 1), (2, 'B', 'x', 70, 1, 1),
                                     (3, 'C', 'x', 90, 2, 1), (4, 'D', 'x', 50, 1, 1);
        CREATE TABLE products (id INTEGER, stock INTEGER, version INTEGER);
        INSERT INTO products VALUES (7, 3, 4);
        CREATE TABLE customers (id INTEGER, name TEXT);
        INSERT INTO customers VALUES (1, 'Asha'), (2, 'Bilal'), (3, 'Chitra');
        CREATE TABLE orders (id INTEGER, customer_id INTEGER);
        INSERT INTO orders VALUES (1, 1), (2, 1), (3, 3);
        """
    )
    code = {
        slug: next(part["code"] for part in LESSONS[slug]["parts"] if part["code"])
        for slug in ("sql-basics", "sql-joins", "transactions")
    }
    ranked = db.execute(code["sql-basics"]).fetchall()
    assert sorted(row[1] for row in ranked) == ["A", "B", "C"]
    assert db.execute(code["sql-joins"]).fetchall() == [("C",)]
    assert db.execute(code["transactions"].split(";")[0]).rowcount == 1
    assert db.execute(code["transactions"].split(";")[0]).rowcount == 0
    second = "SELECT MAX(salary) FROM employees WHERE salary < (SELECT MAX(salary) FROM employees)"
    assert second in LESSONS["sql-basics"]["example"]["answer"]
    assert db.execute(second).fetchone() == (70,)
    assert db.execute(LESSONS["sql-joins"]["code"]).fetchall() == [("Bilal",)]
    assert len(db.execute(LESSONS["sql-basics"]["code"]).fetchall()) == 1


def test_sql_exercises_return_something_to_find() -> None:
    assert len(SQL_SPECS) >= 10
    for slug, spec in SQL_SPECS.items():
        assert spec["rows"] and spec["columns"], slug
        assert all(len(row) == len(spec["columns"]) for row in spec["rows"])
