"""The generated coding bank, checked against slow but obvious solutions on random input."""

import itertools
import json
import random
import statistics

import pytest
from app.seed.coding_bank_sheet import SHEET_PROBLEMS, SHEET_SPECS
from app.seed.reference import solve
from app.seed.runner import ALL_CODE_SPECS
from app.seed.sheet import SHEET
from app.seed.sql_bank_more import MORE_SQL_SPECS

CODE = {
    item["slug"]: item["solution_outline_md"].split("```")[1].strip("\n") for item in SHEET_PROBLEMS
}


def _numbers(rng, low=-5, high=5, least=1, most=7):
    return [rng.randint(low, high) for _ in range(rng.randint(least, most))]


def _word(rng, letters="ab", least=0, most=7):
    return "".join(rng.choice(letters) for _ in range(rng.randint(least, most)))


def _runs(items):
    return [items[i:j] for i in range(len(items)) for j in range(i + 1, len(items) + 1)]


def _product(items):
    total = 1
    for item in items:
        total *= item
    return total


def _changes(run):
    return len(run) - max(map(run.count, set(run)))


def _cooldown(prices, day=0, held=None):
    if day >= len(prices):
        return 0
    best = _cooldown(prices, day + 1, held)
    if held is None:
        return max(best, _cooldown(prices, day + 1, prices[day]))
    return max(best, prices[day] - held + _cooldown(prices, day + 2))


def _burst(nums):
    walls = [1, *nums, 1]
    return max(
        (
            walls[i] * walls[i + 1] * walls[i + 2] + _burst(nums[:i] + nums[i + 1 :])
            for i in range(len(nums))
        ),
        default=0,
    )


def _sweets(ratings):
    pairs = list(zip(ratings, ratings[1:], strict=False))
    return min(
        sum(way)
        for way in itertools.product(range(1, len(ratings) + 1), repeat=len(ratings))
        if all(
            (a <= b or way[i] > way[i + 1]) and (b <= a or way[i + 1] > way[i])
            for i, (a, b) in enumerate(pairs)
        )
    )


def _schedule(tasks, gap):
    """Always run the task with the most left among those that are ready."""
    left, ready, time = {task: tasks.count(task) for task in tasks}, {}, 0
    while any(left.values()):
        free = [task for task in left if left[task] and ready.get(task, 0) <= time]
        if free:
            task = max(free, key=left.get)
            left[task] -= 1
            ready[task] = time + gap + 1
        time += 1
    return time


def _full_circle(gas, cost):
    def works(start):
        tank = 0
        for step in range(len(gas)):
            place = (start + step) % len(gas)
            tank += gas[place] - cost[place]
            if tank < 0:
                return False
        return True

    return next((start for start in range(len(gas)) if works(start)), -1)


def _is_palindrome(text):
    return text == text[::-1]


def _permutation_after(nums):
    orders = sorted(set(itertools.permutations(nums)))
    return list(orders[(orders.index(tuple(nums)) + 1) % len(orders)])


def _days(weights, capacity):
    days, load = 1, 0
    for weight in weights:
        days, load = (days + 1, weight) if load + weight > capacity else (days, load + weight)
    return days


def _knapsack(weights, values, capacity):
    picks = itertools.product([0, 1], repeat=len(weights))
    return max(
        sum(v * p for v, p in zip(values, pick, strict=True))
        for pick in picks
        if sum(w * p for w, p in zip(weights, pick, strict=True)) <= capacity
    )


def _arrows(balloons):
    ends = [end for _, end in balloons]
    return next(
        count
        for count in range(len(balloons) + 1)
        for shots in itertools.combinations(ends, count)
        if all(any(low <= shot <= high for shot in shots) for low, high in balloons)
    )


def _spans(rng, most=5):
    starts = [rng.randint(0, 8) for _ in range(rng.randint(1, most))]
    return [[start, start + rng.randint(0, 5)] for start in starts]


def _bars(heights):
    return max(len(run) * min(run) for run in _runs(heights))


def _gas(rng):
    size = rng.randint(1, 5)
    return [[rng.randint(0, 5) for _ in range(size)] for _ in range(2)]


# slug: (make the input, slow answer)
BRUTE = {
    "next-permutation": (lambda r: [_numbers(r, 0, 3, 1, 5)], _permutation_after),
    "maximum-product-subarray": (
        lambda r: [_numbers(r, -3, 3)],
        lambda nums: max(_product(run) for run in _runs(nums)),
    ),
    "first-missing-positive": (
        lambda r: [_numbers(r, -2, 7)],
        lambda nums: next(n for n in range(1, 99) if n not in nums),
    ),
    "container-with-most-water": (
        lambda r: [_numbers(r, 0, 9, 2)],
        lambda h: max(
            (j - i) * min(h[i], h[j]) for i, j in itertools.combinations(range(len(h)), 2)
        ),
    ),
    "4sum": (
        lambda r: [_numbers(r, -3, 3, 1, 8), r.randint(-3, 3)],
        lambda nums, target: [
            list(four)
            for four in sorted({tuple(sorted(c)) for c in itertools.combinations(nums, 4)})
            if sum(four) == target
        ],
    ),
    "longest-repeating-character-replacement": (
        lambda r: [_word(r, "abc", 1), r.randint(0, 3)],
        lambda s, k: max(len(run) for run in _runs(s) if _changes(run) <= k),
    ),
    "permutation-in-string": (
        lambda r: [_word(r, "abc", 1, 3), _word(r, "abc", 0, 8)],
        lambda word, text: any(sorted(run) == sorted(word) for run in _runs(text)),
    ),
    "sliding-window-maximum": (
        lambda r: [_numbers(r, least=3), r.randint(1, 3)],
        lambda nums, k: [max(nums[i : i + k]) for i in range(len(nums) - k + 1)],
    ),
    "max-consecutive-ones-iii": (
        lambda r: [_numbers(r, 0, 1, 1, 9), r.randint(0, 3)],
        lambda bits, k: max((len(run) for run in _runs(bits) if run.count(0) <= k), default=0),
    ),
    "fruit-into-baskets": (
        lambda r: [_numbers(r, 0, 3)],
        lambda trees: max(len(run) for run in _runs(trees) if len(set(run)) <= 2),
    ),
    "contiguous-array": (
        lambda r: [_numbers(r, 0, 1, 1, 9)],
        lambda bits: max((len(run) for run in _runs(bits) if sum(run) * 2 == len(run)), default=0),
    ),
    "subarray-sums-divisible-by-k": (
        lambda r: [_numbers(r), r.randint(1, 5)],
        lambda nums, k: sum(sum(run) % k == 0 for run in _runs(nums)),
    ),
    "largest-rectangle-in-histogram": (lambda r: [_numbers(r, 0, 6)], _bars),
    "online-stock-span": (
        lambda r: [_numbers(r, 1, 6)],
        lambda prices: [
            next((n for n in range(1, i + 1) if prices[i - n] > prices[i]), i + 1)
            for i in range(len(prices))
        ],
    ),
    "candy": (lambda r: [_numbers(r, 0, 3, 1, 5)], _sweets),
    "task-scheduler": (lambda r: [_word(r, "ABC", 1, 8), r.randint(0, 3)], _schedule),
    "gas-station": (_gas, _full_circle),
    "minimum-number-of-arrows-to-burst-balloons": (lambda r: [_spans(r)], _arrows),
    "capacity-to-ship-packages-within-d-days": (
        lambda r: [_numbers(r, 1, 6), r.randint(1, 4)],
        lambda weights, days: next(c for c in range(max(weights), 99) if _days(weights, c) <= days),
    ),
    "median-of-two-sorted-arrays": (
        lambda r: [sorted(_numbers(r, least=0)), sorted(_numbers(r))],
        lambda a, b: float(statistics.median(a + b)),
    ),
    "find-first-and-last-position-of-element-in-sorted-array": (
        lambda r: [sorted(_numbers(r, 0, 4)), r.randint(0, 4)],
        lambda nums, t: [nums.index(t), nums.index(t) + nums.count(t) - 1]
        if t in nums
        else [-1, -1],
    ),
    "house-robber-ii": (
        lambda r: [_numbers(r, 0, 9)],
        lambda nums: max(
            sum(nums[i] for i in picks)
            for size in range(len(nums) + 1)
            for picks in itertools.combinations(range(len(nums)), size)
            if len(nums) == 1
            or not any((i + 1) % len(nums) in picks and i in picks for i in range(len(nums)))
        ),
    ),
    "longest-common-subsequence": (
        lambda r: [_word(r, "abc"), _word(r, "abc")],
        lambda a, b: max(
            size
            for size in range(len(a) + 1)
            for part in itertools.combinations(a, size)
            if part in set(itertools.combinations(b, size))
        ),
    ),
    "word-break": (
        lambda r: [_word(r, "ab"), sorted({_word(r, "ab", 1, 3) for _ in range(3)})],
        lambda s, words: s
        in {
            "".join(way)
            for size in range(len(s) + 1)
            for way in itertools.product(words, repeat=size)
        }
        if len(s) < 6
        else None,
    ),
    "decode-ways": (
        lambda r: [_word(r, "0123", 1, 6)],
        lambda s: sum(
            all(part[0] != "0" and int(part) <= 26 for part in parts)
            for cuts in itertools.product([0, 1], repeat=len(s) - 1)
            for parts in [
                "".join(
                    char + ("," if cut else "") for char, cut in zip(s, (*cuts, 0), strict=True)
                ).split(",")
            ]
            if max(map(len, parts)) <= 2
        ),
    ),
    "target-sum": (
        lambda r: [_numbers(r, 0, 4), r.randint(-4, 4)],
        lambda nums, target: sum(
            sum(way) == target for way in itertools.product(*[(n, -n) for n in nums])
        ),
    ),
    "longest-palindromic-substring": (
        lambda r: [_word(r, "abc", 1, 9)],
        lambda s: max(
            (s[i:j] for i in range(len(s)) for j in range(i + 1, len(s) + 1)),
            key=lambda run: len(run) if _is_palindrome(run) else 0,
        ),
    ),
    "palindromic-substrings": (
        lambda r: [_word(r, "ab", 0, 9)],
        lambda s: sum(_is_palindrome(run) for run in _runs(s)),
    ),
    "best-time-to-buy-and-sell-stock-with-cooldown": (lambda r: [_numbers(r, 1, 9)], _cooldown),
    "burst-balloons": (lambda r: [_numbers(r, 0, 5, 1, 5)], _burst),
    "coin-change-ii": (
        lambda r: [r.randint(0, 12), sorted(r.sample(range(1, 8), 3))],
        lambda amount, coins: sum(
            sum(c * n for c, n in zip(coins, way, strict=True)) == amount
            for way in itertools.product(range(amount + 1), repeat=3)
        ),
    ),
    "three-largest-product": (
        lambda r: [_numbers(r, least=3)],
        lambda nums: max(_product(three) for three in itertools.combinations(nums, 3)),
    ),
    "zero-one-knapsack": (
        lambda r: [*([r.randint(1, 5) for _ in range(5)] for _ in range(2)), r.randint(0, 9)],
        _knapsack,
    ),
    "aggressive-cows": (
        lambda r: [r.sample(range(15), 6), r.randint(2, 5)],
        lambda stalls, cows: max(
            min(b - a for a, b in itertools.pairwise(pick))
            for pick in itertools.combinations(sorted(stalls), cows)
        ),
    ),
    "leaders-in-array": (
        lambda r: [_numbers(r)],
        lambda nums: [v for i, v in enumerate(nums) if all(v > later for later in nums[i + 1 :])],
    ),
}


@pytest.mark.parametrize("slug", sorted(BRUTE))
def test_solution_matches_a_brute_force_answer(slug: str) -> None:
    make, slow = BRUTE[slug]
    rng = random.Random(slug)
    for _ in range(60):
        args = make(rng)
        wanted = slow(*json.loads(json.dumps(args)))
        if wanted is None:
            continue
        found = solve(CODE[slug], SHEET_SPECS[slug], args)
        if SHEET_SPECS[slug]["compare"] == "sets":
            wanted, found = (sorted(map(sorted, rows)) for rows in (wanted, found))
        assert found == wanted, args


@pytest.mark.parametrize("slug", sorted(SHEET_SPECS))
def test_problem_is_complete(slug: str) -> None:
    item = next(item for item in SHEET_PROBLEMS if item["slug"] == slug)
    spec = SHEET_SPECS[slug]
    assert len(spec["tests"]) >= 3 and len(item["hints"]) == 2
    assert json.loads(json.dumps(spec)) == spec
    answers = [json.dumps(expected) for _, expected in spec["tests"]]
    assert len(set(answers)) >= 2, "one fixed answer would pass every test"
    assert len(item["prompt_md"]) >= 60 and slug not in MORE_SQL_SPECS


def test_every_sheet_problem_can_be_solved_here() -> None:
    assert not [item["slug"] for item in SHEET if item["practice_slug"] not in ALL_CODE_SPECS]
    assert len({item["practice_slug"] for item in SHEET}) == len(SHEET)
