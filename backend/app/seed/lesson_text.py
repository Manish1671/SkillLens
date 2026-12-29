"""The long part of each lesson: explanations, one worked example and questions to check yourself.

A part is (title, text) or (title, text, code). Tests run the Python and SQL code.
"""

# ruff: noqa: E501


def _t(parts, ask, steps, answer, check) -> dict:
    return {
        "parts": [{"title": part[0], "text": part[1], "code": part[2].strip("\n") if len(part) > 2 else None} for part in parts],
        "example": {"ask": ask, "steps": steps, "answer": answer},
        "check": [{"question": question, "answer": reply} for question, reply in check],
    }


LESSON_TEXT: dict[str, dict] = {
    "arrays": _t(
        [
            ("Why reading is instant", "All values have the same size and sit next to each other. The address of `nums[i]` is the start plus i times that size, so one calculation finds it. The same layout makes inserting at the front slow: every later value must move one place."),
            ("Carry a little state", "Before you write a loop, finish this sentence: “after looking at the first i values, I know …”. For the best sum it is “the best sum that ends exactly here”. If the next value can update that fact in one step, one pass is enough."),
            ("Write in place", "To remove or move values without a second list, keep one index for reading and one for writing. Everything before the write index is finished. The write index never overtakes the read index, so nothing unread is lost.", """
def move_zeros(nums):
    write = 0
    for read in range(len(nums)):
        if nums[read] != 0:
            nums[write], nums[read] = nums[read], nums[write]
            write += 1
    return nums
"""),
        ],
        "Find the best sum of a contiguous part of [4, −6, 5, −1, 3].",
        ["Start with 4: current is 4 and best is 4.", "−6: the larger of −6 and 4 − 6 = −2 is −2. Best stays 4.", "5: starting fresh gives 5, and going on gives 3. Current is 5, and best is 5.", "−1: current is 4. Best stays 5, but the part may still grow.", "3: current is 7, and best becomes 7."],
        "7, from the part [5, −1, 3].",
        [
            ("Why compare `value` with `current + value`?", "If the sum so far is negative, it only makes the next part smaller, so it is better to start again."),
            ("What does the code return for [−3, −1, −2]?", "−1. The best starts at the first value and not at 0."),
            ("How do you rotate a list by k in place?", "Reverse the whole list, then reverse the first k values and the rest."),
        ],
    ),
    "hashing": _t(
        [
            ("How a hash map works", "A hash function turns the key into a number, and that number picks a slot. Two keys can land in the same slot. The map then keeps both and compares them. When it gets too full, it grows and places everything again."),
            ("Ask what you wish you had seen", "Stand at one value and ask which earlier value would complete the answer. For a pair that adds up to the target it is `target − value`. Keep earlier values in a map, and the question takes one lookup."),
            ("Group by a signature", "Things that belong together should give the same key. Words made of the same letters are equal once their letters are sorted.", """
def group_anagrams(words):
    groups = {}
    for word in words:
        key = "".join(sorted(word))
        groups.setdefault(key, []).append(word)
    return list(groups.values())
"""),
        ],
        "Find two positions in [8, 3, 11, 6] whose values add up to 9.",
        ["8 needs 1. The map is empty, so store 8 → 0.", "3 needs 6. It is not there yet, so store 3 → 1.", "11 needs −2. Not there, so store 11 → 2.", "6 needs 3. The map has 3 at position 1."],
        "[1, 3]: 3 + 6 = 9.",
        [
            ("When is a set enough?", "When you only need to know whether something was seen, and not where or how often."),
            ("Why can a list not be a key in Python?", "It can change, and then its hash would no longer match its slot."),
            ("How do you find the longest run of consecutive numbers in O(n)?", "Put all numbers in a set. Start counting only at x when x − 1 is missing."),
        ],
    ),
    "two-pointers": _t(
        [
            ("Why no pair is missed", "Say the sum of both ends is too small. The left value was paired with the largest value still available, so no partner is large enough for it. You can drop it for good. The same argument removes the right value when the sum is too large."),
            ("Three values", "Sort, fix the first value and run two pointers on the rest. Skip a value equal to the one before it, or you will report the same triple twice.", """
def three_sum(nums):
    nums, found = sorted(nums), []
    for i, first in enumerate(nums):
        if i and first == nums[i - 1]:
            continue
        left, right = i + 1, len(nums) - 1
        while left < right:
            total = first + nums[left] + nums[right]
            if total < 0:
                left += 1
            elif total > 0:
                right -= 1
            else:
                found.append([first, nums[left], nums[right]])
                left += 1
                while left < right and nums[left] == nums[left - 1]:
                    left += 1
    return found
"""),
            ("Same direction", "Two pointers can also move the same way: one reads and one writes, or one moves twice as fast. That finds the middle of a linked list and detects a cycle."),
        ],
        "Find two positions in the sorted list [1, 4, 6, 8, 11] whose values add up to 14.",
        ["1 + 11 = 12 is too small. Move left to 4.", "4 + 11 = 15 is too large. Move right to 8.", "4 + 8 = 12 is too small. Move left to 6.", "6 + 8 = 14 is a match."],
        "[2, 3]: 6 + 8 = 14, in four steps. Trying every pair could take ten.",
        [
            ("When is a hash map the better choice?", "When the data is not sorted and you need the original positions."),
            ("In “container with most water”, which side do you move?", "The shorter one. Moving the taller side can never hold more, because the shorter side sets the height."),
            ("Why is the loop O(n)?", "Every step moves one pointer inwards, and they can only move n times together."),
        ],
    ),
    "sliding-window": _t(
        [
            ("Two kinds of window", "A fixed window has a given size: add the new value and remove the old one. A changing window grows on the right and shrinks on the left until its rule holds again."),
            ("Longest or shortest", "For the longest window, shrink only while the rule is broken and record the size after that. For the shortest, record the size while the rule holds, and shrink inside the same loop.", """
def shortest_with_sum(nums, target):   # all numbers are positive
    left, total, best = 0, 0, len(nums) + 1
    for right, value in enumerate(nums):
        total += value
        while total >= target:
            best = min(best, right - left + 1)
            total -= nums[left]
            left += 1
    return best if best <= len(nums) else 0
"""),
            ("Why it is linear", "There is a loop inside a loop, but `left` only moves forward. Each value is added once and removed at most once, so the work is about 2n steps."),
        ],
        "Find the length of the longest part of “pwwkew” without a repeated letter.",
        ["p, then pw: the best is 2.", "The second w was last seen at position 1, inside the window. Move left to 2.", "k and e: the window is “wke”, and the best is 3.", "The last w was seen at position 2, so left moves to 3 and the window is “kew”, again 3."],
        "3. Both “wke” and “kew” have that length.",
        [
            ("Why must the numbers be positive for sums?", "Adding a value must never make the sum smaller. With negative numbers, shrinking could make the sum grow."),
            ("How do you count windows with exactly k different values?", "Count those with at most k and subtract those with at most k − 1."),
            ("What do you keep for “minimum window substring”?", "A count of the letters still needed, and how many of them are missing in total."),
        ],
    ),
    "prefix-sum": _t(
        [
            ("One more than the data", "Let `prefix[i]` be the sum of the first i values, so `prefix[0]` is 0. The list has n + 1 entries. That extra zero means that ranges starting at the first value need no special case."),
            ("Range sums", "The sum from i to j is everything up to j, minus everything before i.", """
def build(nums):
    prefix = [0]
    for value in nums:
        prefix.append(prefix[-1] + value)
    return prefix

def range_sum(prefix, i, j):     # both ends included
    return prefix[j + 1] - prefix[i]
"""),
            ("Counting with a map", "A part sums to k when total now − total earlier = k. So at each step ask how many earlier totals were `total − k`. The map answers at once, and negative numbers cause no trouble."),
        ],
        "How many contiguous parts of [2, 1, −1, 3] add up to 3?",
        ["Start with the map {0: 1}.", "2: the total is 2. Is −1 in the map? No.", "1: the total is 3. 0 is there once, so the count is 1: [2, 1].", "−1: the total is 2. Is −1 there? No. Total 2 has now been seen twice.", "3: the total is 5. 2 was seen twice, so the count rises by 2."],
        "3 parts: [2, 1], [1, −1, 3] and [3].",
        [
            ("How do you get the product of all values except one, without dividing?", "Multiply the product of everything on its left by the product of everything on its right."),
            ("How do you find parts whose sum is divisible by k?", "Store totals modulo k. Two equal remainders mark such a part."),
            ("What if values change between queries?", "Use a Fenwick tree or a segment tree. Both update and query in O(log n)."),
        ],
    ),
    "linked-lists": _t(
        [
            ("Draw three boxes", "Most bugs come from losing a node. Draw `previous`, `head` and `next`, and move the arrows on paper. Save the next node before you overwrite the reference to it."),
            ("The dummy head", "If the first node may change, start with a made-up node in front of the list. Then every real node has one before it, and no special case is left.", """
def merge_two(a, b, Node):
    dummy = tail = Node(0)
    while a and b:
        if a.val <= b.val:
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a or b
    return dummy.next
"""),
            ("Slow and fast", "Move one pointer by one node and another by two. When the fast one reaches the end, the slow one is in the middle. If the list has a cycle, the fast one catches the slow one inside it."),
        ],
        "Reverse 1 → 2 → 3.",
        ["previous is empty, and head is 1. Save 2, point 1 at nothing. previous is 1, head is 2.", "Save 3, point 2 at 1. previous is 2, head is 3.", "Save nothing, point 3 at 2. previous is 3, head is empty.", "The loop ends, so return previous."],
        "3 → 2 → 1. The new head is `previous`, because `head` has run off the end.",
        [
            ("How do you remove the nth node from the end in one pass?", "Send one pointer n nodes ahead and then move both. When the first reaches the end, the second is at the right place."),
            ("Where does a cycle start?", "After slow and fast meet, start another pointer at the head. Move both by one, and they meet at the start of the cycle."),
            ("When is an array better?", "When you jump to positions or read everything in order. Neighbouring memory is also faster for the CPU."),
        ],
    ),
    "stack": _t(
        [
            ("The most recent unfinished thing", "Brackets show the idea. When a closing bracket comes, it must match the last one that was opened. So push the open ones, and pop when you close.", """
def is_balanced(text):
    pairs, open_ones = {")": "(", "]": "[", "}": "{"}, []
    for ch in text:
        if ch in pairs.values():
            open_ones.append(ch)
        elif ch in pairs:
            if not open_ones or open_ones.pop() != pairs[ch]:
                return False
    return not open_ones
"""),
            ("The monotonic stack", "Keep the positions of values that still wait for a larger one. Their values fall from bottom to top. A new value answers every smaller value on top, and then waits itself."),
            ("Recursion is a stack", "Each call puts a frame on the call stack. Any recursive function can be written with a loop and your own stack. That helps when the depth could exceed the limit."),
        ],
        "Find the next greater value for each number in [5, 3, 4, 6].",
        ["5 waits. The stack holds position 0.", "3 is smaller than 5, so it waits on top.", "4 is larger than 3: the answer for 3 is 4. 4 is smaller than 5, so it waits.", "6 is larger than 4 and then 5: both get 6. 6 waits, and nothing comes after it."],
        "[6, 4, 6, −1].",
        [
            ("How do you get the minimum of a stack in O(1)?", "Store with every value the minimum of everything up to it."),
            ("How do you evaluate 3 4 + 2 *?", "Push numbers. For an operator, pop two, calculate and push the result: 7 and then 14."),
            ("What does a monotonic stack give for a histogram?", "For each bar, the first lower bar on both sides, and so the widest rectangle at its height."),
        ],
    ),
    "queue": _t(
        [
            ("Why not a list", "Taking from the front of a Python list moves every other value. `collections.deque` adds and removes at both ends in O(1)."),
            ("A queue from two stacks", "Push onto one stack. To take from the front, use the second stack. If it is empty, pour the first into it, which reverses the order. Each value moves once, so the average cost is O(1).", """
class TwoStackQueue:
    def __init__(self):
        self.inbox, self.outbox = [], []

    def push(self, value):
        self.inbox.append(value)

    def pop(self):
        if not self.outbox:
            while self.inbox:
                self.outbox.append(self.inbox.pop())
        return self.outbox.pop()
"""),
            ("Level by level", "In a breadth-first search, note the length of the queue before each round. Exactly that many nodes belong to the current level."),
        ],
        "Find the maximum of every window of size 2 in [4, 2, 5, 1].",
        ["4 enters. The window is not full yet.", "2 is smaller, so it waits behind 4. The front is 4: record 4.", "5 removes 2 and 4, because they can never be a maximum again. Record 5.", "1 waits behind 5. Position 2 is still inside the window: record 5."],
        "[4, 5, 5].",
        [
            ("Why are smaller values dropped from the back?", "The new value is larger and stays longer, so they can never be the maximum."),
            ("How does a circular queue know that it is full?", "Keep a count, or leave one place empty so that full and empty look different."),
            ("What is a priority queue?", "It hands out the smallest or largest value first, not the oldest. A heap does this in O(log n)."),
        ],
    ),
    "trees": _t(
        [
            ("Trust the children", "Assume that the function already works for both children. Then ask only how to combine two answers and one node. The empty tree is the base case: depth 0, sum 0, or “valid”."),
            ("Three orders", "Before, between or after the children: that is where you handle the node. In a search tree, visiting it between the children gives sorted values. Handling it after them suits sizes and depths."),
            ("Pass limits down", "To check a search tree, comparing a node with its children is not enough. Every value on the left must be smaller, however deep it is. Pass the allowed range down.", """
def is_search_tree(node, low=float("-inf"), high=float("inf")):
    if not node:
        return True
    if not low < node.val < high:
        return False
    return is_search_tree(node.left, low, node.val) and is_search_tree(
        node.right, node.val, high
    )
"""),
        ],
        "Find the diameter (the most edges between two nodes) of a tree: 1 has children 2 and 3, and 2 has children 4 and 5.",
        ["4 and 5 have depth 1 and record 0.", "2 has depths 1 and 1: it records 2 and returns 2.", "3 has depth 1 and records 0.", "1 has depths 2 and 1: it records 3 and returns 3."],
        "3 edges, for example 4 – 2 – 1 – 3. The value returned is the depth. The value recorded is the answer.",
        [
            ("How do you find the lowest common ancestor?", "Search both sides. If each finds one of the two nodes, the current node is the answer. Otherwise pass up whatever was found."),
            ("When is a search tree slow?", "When it is a chain, for example after inserting sorted values. Then the height is n, not log n."),
            ("Which orders rebuild a tree?", "Inorder with preorder or postorder, if all values are different."),
        ],
    ),
    "graphs": _t(
        [
            ("Store it as lists", "Keep a list of neighbours for each node. A grid needs no list: the neighbours of a cell are up, down, left and right, if they are inside."),
            ("Which search", "Use breadth-first search for the fewest steps. Use either search to visit all or count groups. Use Dijkstra when edges have different, non-negative costs. If all costs are equal, Dijkstra only adds work."),
            ("Order with dependencies", "Count what each task still waits for. Take every task that waits for nothing, and lower the counts of those that depend on it. If some tasks are never taken, there is a cycle.", """
from collections import deque

def order_tasks(count, needs):      # needs: (task, must come first)
    waiting, unlocks = [0] * count, [[] for _ in range(count)]
    for task, first in needs:
        waiting[task] += 1
        unlocks[first].append(task)
    ready = deque(i for i in range(count) if waiting[i] == 0)
    order = []
    while ready:
        task = ready.popleft()
        order.append(task)
        for later in unlocks[task]:
            waiting[later] -= 1
            if waiting[later] == 0:
                ready.append(later)
    return order if len(order) == count else []
"""),
        ],
        "A links to B and C, B to D, C to D, and D to E. How many steps is it from A to E?",
        ["Queue: A at 0.", "Take A: add B and C at 1.", "Take B: add D at 2. Take C: D is already seen, so it is not added again.", "Take D: add E at 3.", "Take E: it is the goal."],
        "3 steps. The first time you reach a node is always the shortest way, because the queue is sorted by distance.",
        [
            ("How do you find a cycle in a directed graph?", "In a depth-first search, meeting a node that is still being visited means a cycle. A topological order that leaves nodes out shows the same."),
            ("Why does Dijkstra fail with negative weights?", "It treats the nearest node as final, but a negative edge found later could make it nearer."),
            ("What is union–find good for?", "Joining groups and asking whether two nodes are connected, in almost constant time."),
        ],
    ),
    "binary-search": _t(
        [
            ("Keep a promise", "Decide what is always true, for example “the answer is between low and high, both included”. Every update must keep that promise and make the range smaller. If both hold, the loop is right and it ends."),
            ("Search for the edge", "The first position whose value is at least x answers most questions. It finds x, the place to insert it, and with x + 1 the end of a run of equal values.", """
def lower_bound(nums, target):
    low, high = 0, len(nums)
    while low < high:
        middle = (low + high) // 2
        if nums[middle] >= target:
            high = middle
        else:
            low = middle + 1
    return low

def count_equal(nums, target):
    return lower_bound(nums, target + 1) - lower_bound(nums, target)
"""),
            ("Search the answer", "For “the smallest speed that is fast enough”, the data is not sorted but the answers are: too slow, too slow, fine, fine. Write a function that checks one speed, and search for the first that is fine."),
        ],
        "Piles of 3, 6, 7 and 11 bananas must be eaten in 8 hours, one pile an hour at most. What is the smallest speed?",
        ["The answer is between 1 and 11.", "Try 6: 1 + 1 + 2 + 2 = 6 hours. It works, so high is 6.", "Try 3: 1 + 2 + 3 + 4 = 10 hours. Too slow, so low is 4.", "Try 5: 1 + 2 + 2 + 3 = 8 hours. It works, so high is 5.", "Try 4: 1 + 2 + 2 + 3 = 8 hours. It works, so high is 4, and the range is one value."],
        "4 bananas an hour.",
        [
            ("How many steps does a million values take?", "About 20, because 2^20 is a little more than a million."),
            ("How do you search a sorted list that was rotated?", "One half is always in order. Check whether the target lies in that half, and otherwise go to the other."),
            ("Why can `low + high` be a problem in Java or C++?", "The sum can exceed the largest int. Write `low + (high - low) / 2`."),
        ],
    ),
    "intervals": _t(
        [
            ("When two overlap", "a and b overlap when each starts before the other ends: `a.start < b.end` and `b.start < a.end`. Ask whether touching ends count. If they do, use ≤."),
            ("Sort by what", "Sort by start to merge, insert or find gaps. Sort by end to keep as many as possible: the meeting that ends first leaves the most room for the others."),
            ("How many at once", "Treat every start as +1 and every end as −1, sort all the times and walk through them. The highest count is the number of rooms. At equal times, ends come first.", """
def rooms_needed(meetings):
    events = sorted(
        [(start, 1) for start, _ in meetings] + [(end, -1) for _, end in meetings]
    )
    now = most = 0
    for _, change in events:
        now += change
        most = max(most, now)
    return most
"""),
        ],
        "Merge [1, 4], [8, 10], [3, 6] and [9, 9].",
        ["Sort by start: [1, 4], [3, 6], [8, 10], [9, 9].", "[3, 6] starts before 4, so the first becomes [1, 6].", "[8, 10] starts after 6, so it stands alone.", "[9, 9] starts before 10. The larger end is 10, so [8, 10] stays."],
        "[1, 6] and [8, 10]. The last step shows why you take the larger end.",
        [
            ("How few intervals must go so that none overlap?", "Sort by end and keep each one that starts after the last kept end. The others must go."),
            ("Why do ends come before starts at the same time?", "A room that becomes free at 10 can be used by a meeting that starts at 10."),
            ("How do you find time that is free for everyone?", "Merge all the busy times. The gaps between them are free."),
        ],
    ),
    "greedy": _t(
        [
            ("The exchange argument", "Take any best answer. Show that you can replace its first choice with yours without making it worse. Then some best answer starts with your choice, and the same argument works for the rest."),
            ("Look for a counter-example first", "Coins of 1, 3 and 4, and an amount of 6: taking the largest gives 4 + 1 + 1, but 3 + 3 is better. Try two or three small cases before you trust a rule."),
            ("Greedy with a heap", "Sometimes the best next choice changes as you go. A heap gives you the smallest or largest at every step.", """
import heapq

def join_ropes(lengths):          # joining a and b costs a + b
    heapq.heapify(lengths)
    cost = 0
    while len(lengths) > 1:
        joined = heapq.heappop(lengths) + heapq.heappop(lengths)
        cost += joined
        heapq.heappush(lengths, joined)
    return cost
"""),
        ],
        "Can you reach the end of [2, 0, 1, 0, 4], where each value is your longest jump?",
        ["Position 0: you can reach 2.", "Position 1: 1 + 0 = 1. You can still reach 2.", "Position 2: 2 + 1 = 3. Now you can reach 3.", "Position 3: 3 + 0 = 3.", "Position 4 is beyond 3."],
        "No. Only the furthest position you can reach matters, not how you got there.",
        [
            ("Why sort by end to fit in the most meetings?", "Swapping any first choice for the one that ends earliest never blocks a later meeting."),
            ("When does greedy work for a knapsack?", "When you may take parts of an item. For whole items you need dynamic programming."),
            ("What do you say if you cannot prove it?", "Say so, give the case that worries you, and offer dynamic programming instead."),
        ],
    ),
    "dynamic-programming": _t(
        [
            ("Start from the last step", "Imagine the finished answer and ask what the last decision was. For coins it was the last coin. Take it away, and the rest is a smaller problem of the same kind. The best over all last decisions is the answer."),
            ("From recursion to table", "Write the recursion first and add a cache. It is already fast enough. Then fill a table from small to large if you want to avoid deep recursion."),
            ("Take it or leave it", "In the 0/1 knapsack each item is used once at most. Go through the weights from high to low, so that `best[w - weight]` does not yet contain the item.", """
def knapsack(items, capacity):      # items: (weight, value)
    best = [0] * (capacity + 1)
    for weight, value in items:
        for w in range(capacity, weight - 1, -1):
            best[w] = max(best[w], best[w - weight] + value)
    return best[capacity]
"""),
            ("Two sequences", "For two texts, let `dp[i][j]` be the answer for the first i and first j letters. Compare the last two letters: if they match, use both. If not, drop one of them."),
        ],
        "What is the fewest coins of 1, 3 and 4 that make 6?",
        ["dp[0] = 0, and dp[1] = 1, dp[2] = 2.", "dp[3] = 1 with one 3, and dp[4] = 1 with one 4.", "dp[5] = 1 + the smallest of dp[4], dp[2] and dp[1] = 2.", "dp[6] = 1 + the smallest of dp[5] = 2, dp[3] = 1 and dp[2] = 2."],
        "2 coins: 3 + 3. Taking the largest coin first would need 3.",
        [
            ("What is the state for “house robber”?", "The most money from the first i houses. Either skip house i, or take it and add the answer for i − 2."),
            ("How do you save memory?", "If a row needs only the one before it, keep two rows. For the knapsack one row is enough."),
            ("How do you know it is not greedy?", "Find a small case where the best-looking step is wrong, such as the coins above."),
        ],
    ),
    "sql-basics": _t(
        [
            ("Order explains errors", "WHERE runs before SELECT, so it does not know a name that you give in SELECT. It also runs before grouping, so it cannot use COUNT. ORDER BY runs last and may use both."),
            ("NULL means unknown", "Any comparison with NULL is unknown, and WHERE keeps only what is true. Test with IS NULL. NOT IN with a NULL in its list returns nothing at all, so use NOT EXISTS."),
            ("Rank inside groups", "GROUP BY folds rows together. A window function keeps every row and adds a value from its group. To filter on it, wrap the query, because WHERE runs first.", """
SELECT department, name, salary
FROM (
  SELECT department, name, salary,
         DENSE_RANK() OVER (PARTITION BY department ORDER BY salary DESC) AS place
  FROM employees
) AS ranked
WHERE place <= 2;
"""),
        ],
        "Salaries are 90, 70, 90 and 50. Find the second highest different salary.",
        ["ORDER BY salary DESC LIMIT 1 OFFSET 1 gives 90 again, because 90 appears twice.", "Take the largest salary that is below the maximum.", "The maximum is 90, and the salaries below it are 70 and 50."],
        "70, from `SELECT MAX(salary) FROM employees WHERE salary < (SELECT MAX(salary) FROM employees)`. If there is no second salary, it gives NULL.",
        [
            ("How do ROW_NUMBER, RANK and DENSE_RANK treat a tie?", "For 90, 90, 70 they give 1, 2, 3, then 1, 1, 3, and then 1, 1, 2."),
            ("How do you find duplicate emails?", "GROUP BY email HAVING COUNT(*) > 1."),
            ("DELETE, TRUNCATE or DROP?", "DELETE removes rows you choose, TRUNCATE empties the table, and DROP removes the table itself."),
        ],
    ),
    "sql-joins": _t(
        [
            ("Picture it", "Take each row on the left and look for partners on the right. Every partner gives one row in the result. With no partner, INNER drops the row, and LEFT keeps it with NULLs."),
            ("ON or WHERE", "In a LEFT JOIN, a condition in ON decides what counts as a partner. A condition in WHERE filters the finished rows, and rows with NULL fail it. So conditions on the right table belong in ON."),
            ("A table with itself", "Give the table two names and treat them as two tables.", """
SELECT e.name
FROM employees e
JOIN employees m ON m.id = e.manager_id
WHERE e.salary > m.salary;
"""),
            ("Count first, then join", "A customer with 3 orders and 2 addresses gives 6 rows if you join both. Sums are then too large. Add up each table in its own subquery before you join."),
        ],
        "Customers are Asha, Bilal and Chitra. Orders belong to Asha, Asha and Chitra. What do INNER, LEFT and LEFT with IS NULL return?",
        ["INNER: Asha twice and Chitra once, so 3 rows.", "LEFT: the same 3 rows and Bilal with NULL, so 4 rows.", "LEFT with WHERE o.id IS NULL: only the row without a partner."],
        "3 rows, 4 rows, and 1 row: Bilal.",
        [
            ("How do you count orders for every customer, with 0 for none?", "LEFT JOIN and COUNT(o.id). COUNT(*) would give 1 to a customer without orders."),
            ("UNION or JOIN?", "A join puts columns side by side. UNION puts rows below each other and removes duplicates, which UNION ALL does not."),
            ("Which joins can a database use inside?", "Nested loops for small inputs with an index, a hash join for equality, and a merge join for sorted inputs."),
        ],
    ),
    "normalization": _t(
        [
            ("What goes wrong", "Put orders and customers in one table, and the city is stored with every order. Change it in one row, and the table disagrees with itself. Delete the last order, and the customer is gone. A customer without orders cannot be saved."),
            ("Dependencies", "A → B means that if you know A, there is only one B. An order id gives a customer, and a customer gives a city. Look for arrows that do not start at a key: each one asks for a table of its own."),
            ("BCNF", "3NF still allows one odd case: a column that is part of some key may depend on something that is not a key. BCNF forbids that too. Everything on the left of an arrow must be a key."),
            ("When to go back", "A report that joins eight tables a thousand times a minute may deserve a stored total. Say what you gain and how you will keep the copy right."),
        ],
        "Marks(student_id, course_id, student_name, teacher, teacher_room, mark) has the key (student_id, course_id). Bring it to 3NF.",
        ["student_name depends only on student_id, which is part of the key. This breaks 2NF: make Students(student_id, student_name).", "teacher depends only on course_id: make Courses(course_id, teacher).", "teacher_room depends on teacher, which is not a key. This breaks 3NF: make Teachers(teacher, teacher_room).", "mark needs both ids, so it stays."],
        "Students, Courses, Teachers and Marks(student_id, course_id, mark). Every fact is now stored once.",
        [
            ("How do you find a candidate key?", "Start with columns that no arrow points to. Add others until the set gives every column."),
            ("Can a table with a one-column key break 2NF?", "No. There is no part of the key to depend on."),
            ("How do you model many to many?", "With a third table that holds both keys, and any facts about the pair, such as the mark."),
        ],
    ),
    "indexing": _t(
        [
            ("Inside a B+ tree", "Each node holds hundreds of sorted keys, so three or four steps reach any row among millions. The leaves are linked in order. That is why the same index serves equality, ranges and sorting."),
            ("Leftmost first", "An index on (customer_id, created_at) is sorted by customer, and by date within one customer. It helps with a customer, or with a customer and a date. Put columns tested for equality first and the range last."),
            ("Covering index", "If the index holds every column the query needs, the database never opens the table. This can matter more than anything else for a busy query."),
            ("When it is ignored", "The database skips an index if most rows match, if the column is inside a function, if a LIKE starts with %, or if the types differ. EXPLAIN tells you which plan it chose."),
        ],
        "This query is slow on ten million orders: `WHERE status = 'paid' AND created_at > '2026-06-01' ORDER BY created_at`. Which index helps?",
        ["Equality comes first: status.", "Then the range, which is also the sort order: created_at.", "With (status, created_at) the database goes to the first paid order after that date and reads on.", "The rows are already in order, so there is nothing to sort."],
        "`CREATE INDEX ON orders (status, created_at)`. The other order would read all orders since June, and check the status of each.",
        [
            ("Clustered or not?", "A clustered index is the table itself, kept in key order. The others point to the rows, which costs another step."),
            ("Why not index everything?", "Each insert, update and delete must change every index, and they all take space."),
            ("When is a hash index right?", "Only for equality. It cannot help with ranges or sorting."),
        ],
    ),
    "transactions": _t(
        [
            ("ACID with a transfer", "Atomic: both updates happen or neither. Consistent: the rules, such as “no negative balance”, hold afterwards. Isolated: nobody sees the money missing in between. Durable: once confirmed, it survives a power cut."),
            ("What can go wrong", "A dirty read sees data that is later undone. A non-repeatable read gives a different value for the same row. A phantom is a new row in a repeated search."),
            ("The levels", "Read uncommitted allows all three. Read committed stops dirty reads. Repeatable read also stops changed rows. Serializable stops phantoms too. Many databases use read committed unless you ask for more."),
            ("Lost updates", "Two users read 10 and both write 9, though two items were sold. Let the database do the maths in one step, lock the row with FOR UPDATE, or check a version number.", """
UPDATE products
SET stock = stock - 1, version = version + 1
WHERE id = 7 AND version = 4;
-- 0 rows changed: somebody was faster, so read again
"""),
        ],
        "T1 locks account 1 and then wants 2. T2 locks account 2 and then wants 1. What happens, and how do you avoid it?",
        ["T1 holds 1 and waits for 2.", "T2 holds 2 and waits for 1.", "Neither can go on: a deadlock.", "The database notices the circle and ends one transaction with an error."],
        "Always lock the lower account number first. Then T2 waits for account 1 before it holds anything. Also be ready to try again after an error.",
        [
            ("What does a write-ahead log do?", "Changes go to the log before the tables. After a crash the database replays what was committed."),
            ("Optimistic or pessimistic?", "Optimistic checks a version at the end and suits rare conflicts. Pessimistic locks first and suits frequent ones."),
            ("Why keep transactions short?", "Locks are held until the end. A slow call to another service would make everybody wait."),
        ],
    ),
    "operating-systems": _t(
        [
            ("Process and thread", "A process has its own memory, so a crash stays inside it, and sharing data takes a pipe or shared memory. Threads share memory, so sharing is easy and so is damaging each other's data."),
            ("Scheduling", "First come, first served is simple, but short jobs get stuck behind long ones. Shortest job first has the lowest average wait, but you must guess the length. Round robin gives everybody a slice and suits people who type and click."),
            ("Deadlock", "It needs four things at once: a resource only one can use, holding while waiting, no taking away, and a circle. Break one of them. Taking locks in one fixed order breaks the circle."),
            ("Memory", "Each process sees its own addresses. A page table maps pages to frames, and a small cache, the TLB, remembers recent ones. A page that is not in memory causes a page fault: the system loads it and repeats the instruction."),
        ],
        "Jobs of 5, 3 and 1 ms arrive together. Compare the average wait for first come, first served and shortest job first.",
        ["In order: they wait 0, 5 and 8 ms. The average is 13 ÷ 3 = 4.3 ms.", "Shortest first runs 1, 3, 5: they wait 0, 1 and 4 ms.", "The average is 5 ÷ 3 = 1.7 ms."],
        "Shortest first wins, 1.7 ms against 4.3 ms. The long job pays for it, and with many short jobs it could wait for ever.",
        [
            ("Mutex or semaphore?", "A mutex has one owner, who must unlock it. A semaphore counts, so it can let in several, and any thread may signal."),
            ("What is thrashing?", "The machine spends its time moving pages in and out, because the programs need more memory than there is."),
            ("Internal or external fragmentation?", "Internal is unused space inside a block that was given out. External is free space in pieces too small to use."),
        ],
    ),
    "computer-networks": _t(
        [
            ("Follow one request", "The most common question is what happens when you open a website. Practise it until you can tell it in two minutes: DNS, TCP, TLS, HTTP and then the browser. Then expect a question about any one step."),
            ("TCP and UDP", "TCP opens a connection, numbers the bytes, repeats what is lost, and slows down when the network is full. UDP just sends. Use UDP when late data is useless, as in a call, or for one short question, as in DNS."),
            ("Addresses and masks", "In 192.168.1.70/26 the first 26 bits name the network and the other 6 name the device. That gives 64 addresses in a block, and two are reserved, so 62 devices."),
            ("Status codes", "2xx worked, 3xx look elsewhere, 4xx the request was wrong, 5xx the server failed. 401 means that we do not know who you are, and 403 that we do, but you may not."),
        ],
        "Which network does 192.168.1.70/26 belong to, and what is its last address?",
        ["26 bits leave 6, so blocks hold 2^6 = 64 addresses.", "Blocks start at 0, 64, 128 and 192.", "70 lies between 64 and 127.", "The first address names the network, and the last is for broadcasts."],
        "Network 192.168.1.64, broadcast 192.168.1.127, and devices from .65 to .126.",
        [
            ("Why three steps in the TCP handshake?", "Both sides must send a starting number and hear that it arrived. The middle message does two jobs."),
            ("How does HTTPS keep data private?", "The certificate proves who the server is, both sides agree on a secret key, and all data is encrypted with it."),
            ("Switch or router?", "A switch joins devices in one network by MAC address. A router joins networks by IP address."),
        ],
    ),
    "oop": _t(
        [
            ("Four words, one example", "Think of a payment. Encapsulation: the card number is private. Abstraction: `checkout` knows only `pay`. Inheritance: `Upi` and `Card` are payments. Polymorphism: the same call does the right thing for each."),
            ("Overloading and overriding", "Overloading has the same name with different parameters, and the compiler picks one. Overriding replaces a parent's method in a child, and the object decides at run time."),
            ("SOLID in one line each", "One reason to change per class. Add new code rather than edit old code. A child must work wherever its parent does. Many small interfaces beat a large one. Depend on interfaces and not on concrete classes."),
            ("Compose first", "A car has an engine: that is composition. Inherit only when the child truly is a kind of the parent. A square that inherits from a rectangle breaks as soon as somebody changes only its width.", """
class Engine:
    def start(self):
        return "running"

class Car:
    def __init__(self, engine):
        self.engine = engine      # has an engine, is not one

    def start(self):
        return self.engine.start()
"""),
        ],
        "Design a parking lot in a low-level design round.",
        ["Ask first: which vehicles, how many floors, and how is the price set?", "Name the things: ParkingLot, Floor, Spot, Vehicle and Ticket.", "Give each one job: a Spot knows whether it is free and what fits, and a Ticket knows when it began.", "Put what will change behind an interface: `PriceRule.price(ticket)`, with hourly and flat rules.", "Walk through one car: find a spot, issue a ticket, pay, and free the spot."],
        "Five small classes and one interface. A new price rule is a new class, and nothing else changes.",
        [
            ("Abstract class or interface?", "An abstract class shares code and state between relatives. An interface is only a promise, and a class can make several."),
            ("What is the diamond problem?", "A class inherits the same method from two parents. Python follows a fixed order, and Java allows only one parent class."),
            ("When is a singleton a bad idea?", "It is global state: hard to test, and it hides what a class depends on. Pass the object in instead."),
        ],
    ),
    "quantitative": _t(
        [
            ("Percentages multiply", "A rise of 20% is × 1.2 and a fall of 10% is × 0.9. Multiply them in a row and compare with 1. To go back, divide: a price of 540 after a 10% cut was 540 ÷ 0.9 = 600."),
            ("Profit and discount", "Profit is measured on the cost, and a discount on the marked price. Let the cost be 100, and the rest follows."),
            ("Work and pipes", "Choose a job size that all the days divide. For 12 and 18 days take 36 units: A does 3 a day and B does 2. Together they do 5, so 36 ÷ 5 = 7.2 days. A pipe that empties counts as negative."),
            ("Speed", "Same direction: subtract the speeds. Opposite: add them. The average speed for equal distances is 2ab ÷ (a + b), and not the middle."),
            ("Counting and chance", "Order matters: arrange. Order does not matter: choose. For “at least one”, find the chance of none and subtract it from 1."),
        ],
        "You drive to a town at 40 km/h and back at 60 km/h. What is the average speed?",
        ["Let the distance be 120 km, which both speeds divide.", "Going takes 3 hours, and coming back takes 2.", "You drive 240 km in 5 hours."],
        "48 km/h, not 50. You spend more time at the slower speed.",
        [
            ("A shirt costs ₹400 and is marked 50% up. After 20% off, what is the profit?", "Marked at ₹600 and sold at ₹480, so ₹80 or 20%."),
            ("Three coins are tossed. What is the chance of at least one head?", "None has the chance 1/8, so 7/8."),
            ("What is the quick check for 2 years of compound interest?", "The gap to simple interest is P × (r/100)². On ₹10,000 at 10% it is ₹100."),
        ],
    ),
    "logical-reasoning": _t(
        [
            ("Seating", "Draw the seats. Write facts with a fixed place first, then pairs that sit together, and last the “not” clues. If two pictures are possible, draw both and let a later clue cross one out. Facing the centre, a person's left is clockwise."),
            ("Relations", "Write men and women differently and put each generation on its own line. Read the sentence from its end: “the son of my father's sister” starts at my father."),
            ("Series and codes", "Look at the differences, and then at the differences of those. If they jump about, split the series into odd and even places. For letters, write their numbers: A is 1 and Z is 26."),
            ("Data sufficiency", "Do not solve it. Ask only whether one certain answer is possible. A certain “no” is an answer too. Test statement 1 alone, then 2 alone, and only then both."),
        ],
        "Five friends sit in a row. Asha is at the left end. Bilal is next to Chitra. Dev is in the middle. Esha is not at an end. Who is at the right end?",
        ["Put Asha at 1 and Dev at 3.", "Bilal and Chitra need two places side by side: only 4 and 5 are left.", "Esha gets 2, and that is not an end.", "Whether Bilal or Chitra is at 5 is not settled by any clue."],
        "It cannot be determined: it is Bilal or Chitra. Tests do offer this choice, so check for it before you guess.",
        [
            ("All cats are pets. No pet is wild. Is any cat wild?", "No. Every cat is a pet, and no pet is wild."),
            ("You walk 3 km north and 4 km east. How far are you?", "5 km, because 3, 4 and 5 make a right triangle."),
            ("What comes next in 2, 3, 5, 8, 12?", "17. The differences are 1, 2, 3, 4 and then 5."),
        ],
    ),
    "verbal-ability": _t(
        [
            ("Find the real subject", "Cross out the words between the subject and the verb. “The box of old letters is heavy”: the box is heavy. “Each”, “everyone” and “neither of” take a singular verb."),
            ("Tenses", "Use the simple past with a finished time: “I saw it yesterday”. Use the present perfect when the time is open or lasts until now: “I have lived here since 2020”. The earlier of two past events takes “had”."),
            ("Word pairs", "Learn verbs together with their preposition: depend on, consist of, good at, married to, senior to. “Discuss” and “enter” need none."),
            ("Ordering sentences", "The first sentence names people and things in full. Sentences with “he”, “this” or “however” point back, so they come later. Find one certain pair, and drop every choice that breaks it."),
            ("Reading", "Read the questions first. Then read for the main point of each paragraph. Beware of “always”, “only” and “never” in a choice, unless the passage says so too."),
        ],
        "Order these: (P) It failed twice. (Q) The team built a new engine in 2019. (R) The third test, however, went well.",
        ["“It” in P needs something to point to, and the engine is named in Q.", "“The third test” in R needs two earlier ones, which are in P.", "So Q comes before P, and P before R."],
        "Q, P, R.",
        [
            ("Correct it: “One of my friends live in Delhi.”", "“lives”. The subject is “one”."),
            ("Since or for: “I have waited ___ an hour.”", "“for”, because it is a length of time."),
            ("A choice is true in real life, but the passage does not say it. Do you pick it?", "No. The answer must be supported by the passage."),
        ],
    ),
}
