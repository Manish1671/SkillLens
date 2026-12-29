"""Extra coding problems and the test cases used by the in-browser runner.

A spec is JSON: {"fn", "params": [[name, type]], "returns", "compare", "tests": [[args, expected]]}.
Types are "json" (default), "list" (linked list written as an array) and "tree" (binary tree in
level order, null for gaps). "compare" is "exact", or "sets" for results whose order is free.
"""

# ruff: noqa: E501

from app.core.enums import Difficulty

E, M, H = Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD


def _p(slug, title, topic, difficulty, minutes, prompt, outline, skills, hints) -> dict:
    return {
        "slug": slug,
        "title": title,
        "topic_slug": topic,
        "difficulty": difficulty,
        "estimated_minutes": minutes,
        "prompt_md": prompt,
        "solution_outline_md": outline,
        "skills": [{"skill_slug": skill, "weight": weight} for skill, weight in skills],
        "hints": hints,
    }


EXTRA_PROBLEMS = [
    _p(
        "jump-game",
        "Jump Game",
        "intervals-and-greedy",
        M,
        25,
        "`nums[i]` is the furthest you can jump forward from index `i`. Starting at index 0, return `true` if you can reach the last index.",
        "Track the furthest reachable index. If the current index passes it, you are stuck. O(n) time, O(1) space.",
        [("greedy", 1.0), ("arrays", 0.4)],
        [
            "You do not need the actual path, only whether the end is reachable.",
            "Keep the furthest index you could reach so far.",
        ],
    ),
    _p(
        "assign-cookies",
        "Assign Cookies",
        "intervals-and-greedy",
        E,
        15,
        "Child `i` is content with a cookie of size at least `greed[i]`. Each child gets at most one cookie. Given `greed` and `sizes`, return the most children you can make content.",
        "Sort both arrays. Give the smallest cookie that works to the least greedy child left. O(n log n).",
        [("greedy", 1.0)],
        [
            "Would you ever give a large cookie to a child a smaller one satisfies?",
            "Sort both arrays and walk them together.",
        ],
    ),
    _p(
        "max-non-overlapping",
        "Most Non-overlapping Intervals",
        "intervals-and-greedy",
        M,
        25,
        "Given `intervals` as `[start, end]` pairs, return the largest number you can pick so that none overlap. Intervals that only touch at an endpoint do not overlap.",
        "Sort by end. Take an interval whenever it starts at or after the end of the last one taken. O(n log n).",
        [("intervals", 1.0), ("greedy", 0.6)],
        [
            "Which interval leaves the most room for the others?",
            "Sort by end time, not start time.",
        ],
    ),
    _p(
        "next-greater-element",
        "Next Greater Element",
        "linked-lists-and-stacks",
        M,
        25,
        "For each value in `nums`, return the first larger value to its right, or `-1` if there is none.",
        "Keep a stack of indices still waiting for a larger value. Each new value pops everything smaller. O(n).",
        [("stack", 1.0), ("arrays", 0.4)],
        [
            "Which earlier elements does a new large value settle?",
            "Keep the unresolved indices on a stack in decreasing order of value.",
        ],
    ),
    _p(
        "recent-calls",
        "Recent Calls",
        "linked-lists-and-stacks",
        E,
        15,
        "`times` lists request times in increasing order. For each request, return how many requests fall in the last 3000 ms, including itself: the range `[t - 3000, t]`.",
        "Append each time to a queue and drop entries older than t − 3000 from the front. The answer is the queue's length.",
        [("queue", 1.0), ("sliding-window", 0.4)],
        [
            "Old requests never become relevant again.",
            "A queue lets you drop from the front in O(1).",
        ],
    ),
    _p(
        "merge-sorted-lists",
        "Merge Two Sorted Lists",
        "linked-lists-and-stacks",
        E,
        20,
        "Given the heads `a` and `b` of two sorted linked lists, merge them into one sorted list and return its head.",
        "Use a dummy head and a tail pointer. Attach the smaller node each time, then attach what is left. O(n + m).",
        [("linked-lists", 1.0)],
        [
            "A dummy node saves you from handling the first element separately.",
            "When one list ends, attach the rest of the other in one step.",
        ],
    ),
    _p(
        "invert-tree",
        "Invert Binary Tree",
        "trees-and-graphs",
        E,
        15,
        "Given the `root` of a binary tree, mirror it left to right and return the root.",
        "Swap the children of each node and recurse into both. O(n) time, O(h) stack.",
        [("trees", 1.0)],
        [
            "What is the smallest piece of work at a single node?",
            "Swap left and right, then do the same in both subtrees.",
        ],
    ),
    _p(
        "course-schedule",
        "Course Schedule",
        "trees-and-graphs",
        M,
        35,
        "There are `n` courses numbered from 0. A pair `[a, b]` in `pairs` means you must finish `b` before `a`. Return `true` if you can finish all of them.",
        "Detect a cycle with a topological sort: repeatedly take courses with no unmet prerequisites and check that all n are taken. O(V + E).",
        [("graphs", 1.0), ("queue", 0.4)],
        [
            "When would it be impossible to finish?",
            "Count prerequisites per course and process the ones at zero.",
        ],
    ),
    _p(
        "trapping-rain-water",
        "Trapping Rain Water",
        "arrays-and-hashing",
        H,
        40,
        "`height[i]` is the height of a bar of width 1. Return how many units of water stay trapped between the bars after rain.",
        "Two pointers with the best height seen from each side. The lower side fixes the water level, so move that pointer. O(n) time, O(1) space.",
        [("two-pointers", 1.0), ("arrays", 0.4)],
        [
            "Water above a bar depends on the tallest bar on each side of it.",
            "Move the pointer on the side with the lower maximum.",
        ],
    ),
    _p(
        "edit-distance",
        "Edit Distance",
        "dynamic-programming",
        H,
        45,
        "Return the fewest single-character inserts, deletes or replacements that turn string `a` into string `b`.",
        "dp[i][j] is the cost for the first i and j characters. Copy the diagonal on a match, otherwise take 1 + min(insert, delete, replace). O(nm).",
        [("dynamic-programming", 1.0)],
        [
            "Compare the last characters of both prefixes.",
            "What do inserting, deleting and replacing each leave to solve?",
        ],
    ),
    _p(
        "min-window-substring",
        "Minimum Window Substring",
        "arrays-and-hashing",
        H,
        45,
        "Return the shortest substring of `s` that contains every character of `t`, counting duplicates. Return an empty string if there is none. The tests have a unique answer.",
        "Grow the window until all counts are met, then shrink from the left while it stays valid, recording the best. O(n).",
        [("sliding-window", 1.0), ("hashing", 0.4)],
        [
            "Track how many required characters are still missing.",
            "Once the window is valid, shrink it before growing again.",
        ],
    ),
]


def _spec(fn, params, tests, *, returns="json", compare="exact") -> dict:
    return {
        "fn": fn,
        "params": [[name, kind] for name, kind in params],
        "returns": returns,
        "compare": compare,
        "tests": [[list(args), expected] for args, expected in tests],
    }


NUMS = ("nums", "json")
TARGET = ("target", "json")

CODE_SPECS = {
    "pair-sum-lookup": _spec(
        "pair_sum",
        [NUMS, TARGET],
        [
            (([2, 7, 11, 15], 9), [0, 1]),
            (([3, 2, 4], 6), [1, 2]),
            (([3, 3], 6), [0, 1]),
            (([-1, 5, 8, 4], 7), [0, 2]),
        ],
        compare="sets",
    ),
    "contains-duplicate": _spec(
        "contains_duplicate",
        [NUMS],
        [(([1, 2, 3, 1],), True), (([1, 2, 3],), False), (([],), False), (([0, 0],), True)],
    ),
    "max-profit-single-trade": _spec(
        "max_profit",
        [("prices", "json")],
        [(([7, 1, 5, 3, 6, 4],), 5), (([7, 6, 4, 3, 1],), 0), (([1, 2],), 1), (([2, 4, 1, 3],), 2)],
    ),
    "product-except-self": _spec(
        "product_except_self",
        [NUMS],
        [
            (([1, 2, 3, 4],), [24, 12, 8, 6]),
            (([2, 3],), [3, 2]),
            (([1, 0, 3],), [0, 3, 0]),
            (([0, 0, 2],), [0, 0, 0]),
        ],
    ),
    "max-subarray-sum": _spec(
        "max_subarray",
        [NUMS],
        [
            (([-2, 1, -3, 4, -1, 2, 1, -5, 4],), 6),
            (([1],), 1),
            (([-3, -1, -2],), -1),
            (([5, 4, -1, 7, 8],), 23),
        ],
    ),
    "merge-intervals": _spec(
        "merge_intervals",
        [("intervals", "json")],
        [
            (([[1, 3], [2, 6], [8, 10], [15, 18]],), [[1, 6], [8, 10], [15, 18]]),
            (([[1, 4], [4, 5]],), [[1, 5]]),
            (([[6, 8], [1, 9]],), [[1, 9]]),
            (([[5, 6]],), [[5, 6]]),
        ],
    ),
    "sorted-pair-sum": _spec(
        "sorted_pair_sum",
        [("numbers", "json"), TARGET],
        [
            (([2, 7, 11, 15], 9), [1, 2]),
            (([2, 3, 4], 6), [1, 3]),
            (([-1, 0], -1), [1, 2]),
            (([1, 2, 5, 9], 11), [2, 4]),
        ],
    ),
    "three-sum-zero": _spec(
        "three_sum",
        [NUMS],
        [
            (([-1, 0, 1, 2, -1, -4],), [[-1, -1, 2], [-1, 0, 1]]),
            (([0, 1, 1],), []),
            (([0, 0, 0, 0],), [[0, 0, 0]]),
            (([-2, 0, 1, 1, 2],), [[-2, 0, 2], [-2, 1, 1]]),
        ],
        compare="sets",
    ),
    "longest-unique-substring": _spec(
        "longest_unique",
        [("s", "json")],
        [(("abcabcbb",), 3), (("bbbbb",), 1), (("pwwkew",), 3), (("",), 0), (("abba",), 2)],
    ),
    "min-subarray-sum-target": _spec(
        "min_subarray_len",
        [NUMS, TARGET],
        [(([2, 3, 1, 2, 4, 3], 7), 2), (([1, 4, 4], 4), 1), (([1, 1, 1], 11), 0), (([5], 5), 1)],
    ),
    "classic-binary-search": _spec(
        "search",
        [NUMS, TARGET],
        [
            (([-1, 0, 3, 5, 9, 12], 9), 4),
            (([-1, 0, 3, 5, 9, 12], 2), -1),
            (([5], 5), 0),
            (([], 1), -1),
        ],
    ),
    "search-rotated-array": _spec(
        "search_rotated",
        [NUMS, TARGET],
        [
            (([4, 5, 6, 7, 0, 1, 2], 0), 4),
            (([4, 5, 6, 7, 0, 1, 2], 3), -1),
            (([1], 1), 0),
            (([3, 1], 1), 1),
        ],
    ),
    "reverse-linked-list": _spec(
        "reverse_list",
        [("head", "list")],
        [(([1, 2, 3, 4, 5],), [5, 4, 3, 2, 1]), (([1, 2],), [2, 1]), (([],), [])],
        returns="list",
    ),
    "valid-parentheses": _spec(
        "is_valid",
        [("s", "json")],
        [
            (("()[]{}",), True),
            (("(]",), False),
            (("([{}])",), True),
            (("(",), False),
            (("]",), False),
        ],
    ),
    "queue-with-stacks": _spec(
        "run_queue",
        [("ops", "json")],
        [
            (
                ([["push", 1], ["push", 2], ["peek"], ["pop"], ["empty"]],),
                [None, None, 1, 1, False],
            ),
            (([["empty"], ["push", 5], ["pop"], ["empty"]],), [True, None, 5, True]),
            (
                ([["push", 1], ["push", 2], ["pop"], ["push", 3], ["pop"], ["pop"]],),
                [None, None, 1, None, 2, 3],
            ),
        ],
    ),
    "max-tree-depth": _spec(
        "max_depth",
        [("root", "tree")],
        [(([3, 9, 20, None, None, 15, 7],), 3), (([1, None, 2],), 2), (([],), 0)],
    ),
    "count-islands": _spec(
        "count_islands",
        [("grid", "json")],
        [
            (([[1, 1, 0], [0, 1, 0], [0, 0, 1]],), 2),
            (([[0, 0], [0, 0]],), 0),
            (([[1, 0, 1], [0, 1, 0], [1, 0, 1]],), 5),
            (([[1]],), 1),
        ],
    ),
    "climbing-stairs": _spec(
        "climb_stairs", [("n", "json")], [((2,), 2), ((3,), 3), ((1,), 1), ((10,), 89)]
    ),
    "house-robber": _spec(
        "rob",
        [NUMS],
        [(([1, 2, 3, 1],), 4), (([2, 7, 9, 3, 1],), 12), (([2, 1, 1, 2],), 4), (([5],), 5)],
    ),
    "coin-change-min": _spec(
        "coin_change",
        [("coins", "json"), ("amount", "json")],
        [(([1, 2, 5], 11), 3), (([2], 3), -1), (([1], 0), 0), (([1, 3, 4], 6), 2)],
    ),
    "jump-game": _spec(
        "can_jump",
        [NUMS],
        [
            (([2, 3, 1, 1, 4],), True),
            (([3, 2, 1, 0, 4],), False),
            (([0],), True),
            (([2, 0, 0],), True),
        ],
    ),
    "assign-cookies": _spec(
        "content_children",
        [("greed", "json"), ("sizes", "json")],
        [
            (([1, 2, 3], [1, 1]), 1),
            (([1, 2], [1, 2, 3]), 2),
            (([5], []), 0),
            (([10, 9, 8, 7], [5, 6, 7, 8]), 2),
        ],
    ),
    "max-non-overlapping": _spec(
        "max_non_overlapping",
        [("intervals", "json")],
        [
            (([[1, 2], [2, 3], [3, 4], [1, 3]],), 3),
            (([[1, 2], [1, 2], [1, 2]],), 1),
            (([],), 0),
            (([[1, 10], [2, 3], [4, 5]],), 2),
        ],
    ),
    "next-greater-element": _spec(
        "next_greater",
        [NUMS],
        [
            (([2, 1, 2, 4, 3],), [4, 2, 4, -1, -1]),
            (([3, 2, 1],), [-1, -1, -1]),
            (([1, 2, 3],), [2, 3, -1]),
            (([],), []),
        ],
    ),
    "recent-calls": _spec(
        "recent_calls",
        [("times", "json")],
        [
            (([1, 100, 3001, 3002],), [1, 2, 3, 3]),
            (([5000],), [1]),
            (([1, 4000, 8000],), [1, 1, 1]),
        ],
    ),
    "merge-sorted-lists": _spec(
        "merge_lists",
        [("a", "list"), ("b", "list")],
        [
            (([1, 2, 4], [1, 3, 4]), [1, 1, 2, 3, 4, 4]),
            (([], []), []),
            (([], [0]), [0]),
            (([5], [1, 2]), [1, 2, 5]),
        ],
        returns="list",
    ),
    "invert-tree": _spec(
        "invert_tree",
        [("root", "tree")],
        [
            (([4, 2, 7, 1, 3, 6, 9],), [4, 7, 2, 9, 6, 3, 1]),
            (([2, 1, 3],), [2, 3, 1]),
            (([],), []),
            (([1, 2],), [1, None, 2]),
        ],
        returns="tree",
    ),
    "course-schedule": _spec(
        "can_finish",
        [("n", "json"), ("pairs", "json")],
        [
            ((2, [[1, 0]]), True),
            ((2, [[1, 0], [0, 1]]), False),
            ((1, []), True),
            ((4, [[1, 0], [2, 1], [3, 2], [1, 3]]), False),
        ],
    ),
    "trapping-rain-water": _spec(
        "trap",
        [("height", "json")],
        [
            (([0, 1, 0, 2, 1, 0, 1, 3, 2, 1, 2, 1],), 6),
            (([4, 2, 0, 3, 2, 5],), 9),
            (([1, 2, 3],), 0),
            (([],), 0),
        ],
    ),
    "edit-distance": _spec(
        "edit_distance",
        [("a", "json"), ("b", "json")],
        [
            (("horse", "ros"), 3),
            (("intention", "execution"), 5),
            (("", "abc"), 3),
            (("same", "same"), 0),
        ],
    ),
    "min-window-substring": _spec(
        "min_window",
        [("s", "json"), ("t", "json")],
        [
            (("ADOBECODEBANC", "ABC"), "BANC"),
            (("a", "a"), "a"),
            (("a", "aa"), ""),
            (("xaabcy", "aabc"), "aabc"),
        ],
    ),
}
