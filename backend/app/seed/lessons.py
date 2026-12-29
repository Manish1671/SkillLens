"""A short lesson for every skill: the idea, when to use it, a template and what goes wrong."""

# ruff: noqa: E501

from app.seed.lesson_text import LESSON_TEXT


def _l(idea, when, code, cost, pitfalls, asked, language="python", link=None) -> dict:
    return {
        "idea": idea,
        "when": when,
        "code": code.strip("\n"),
        "language": language,
        "cost": cost,
        "pitfalls": pitfalls,
        "asked": asked,
        "link": {"label": link[0], "url": link[1]} if link else None,
    }


LESSONS: dict[str, dict] = {
    "arrays": _l(
        "An array stores values side by side, so reading any index is instant but inserting in the middle shifts everything after it. Most array questions reduce to one pass that carries a small amount of state: a running best, a count or a position to write to.",
        [
            "The input is a list and order matters",
            "You are asked for a best, longest or total over a contiguous part",
            "The question says in place, which hints at a write pointer",
        ],
        """
# Kadane: best sum of a contiguous part
def max_subarray(nums):
    best = current = nums[0]
    for value in nums[1:]:
        current = max(value, current + value)
        best = max(best, current)
    return best
""",
        "One pass: O(n) time, O(1) space.",
        [
            "Starting `best` at 0, which fails when every number is negative",
            "Changing a list while looping over it",
            "Forgetting the empty and single-element cases",
        ],
        [
            "Rotate an array by k in place",
            "Find the maximum subarray sum",
            "Merge two sorted arrays without extra space",
        ],
        link=("Array animations on VisuAlgo", "https://visualgo.net/en/array"),
    ),
    "hashing": _l(
        "A hash map trades memory for time. Instead of searching for a value again, you remember it the first time you see it. That turns many pair and counting problems from O(n²) into O(n).",
        [
            "You need to know whether you have seen something before",
            "You are counting or grouping by some key",
            "A brute force compares every pair",
        ],
        """
def two_sum(nums, target):
    seen = {}                      # value -> index
    for i, value in enumerate(nums):
        if target - value in seen:
            return [seen[target - value], i]
        seen[value] = i
    return []
""",
        "O(n) time on average, O(n) space.",
        [
            "Storing the value before checking, which can pair an element with itself",
            "Using a list as a key: it must be a tuple or string",
            "Saying lookup is always O(1). It is O(1) on average and O(n) at worst",
        ],
        [
            "Group anagrams",
            "Longest consecutive sequence",
            "How does a hash map handle collisions?",
        ],
        link=("Hash tables on VisuAlgo", "https://visualgo.net/en/hashtable"),
    ),
    "two-pointers": _l(
        "Two indices move through the data so that each step rules out many candidates at once. On sorted input, if the sum of both ends is too small, the left value can never be part of an answer, so you drop it.",
        [
            "The array is sorted, or sorting it does not lose information",
            "You are looking for a pair or triple with some property",
            "You need to compact or partition an array in place",
        ],
        """
def pair_with_sum(nums, target):   # nums is sorted
    left, right = 0, len(nums) - 1
    while left < right:
        total = nums[left] + nums[right]
        if total == target:
            return [left, right]
        if total < target:
            left += 1
        else:
            right -= 1
    return []
""",
        "O(n) after an O(n log n) sort, O(1) extra space.",
        [
            "Using it on unsorted data",
            "Not skipping duplicates in three-sum",
            "Letting the pointers cross and counting an element twice",
        ],
        ["Three sum", "Container with most water", "Remove duplicates from a sorted array"],
    ),
    "sliding-window": _l(
        "Keep a window over a contiguous part and update its state as the edges move, instead of recomputing it. The right edge grows the window; the left edge shrinks it whenever a rule breaks. Each element enters and leaves once.",
        [
            "The words longest, shortest or count appear with substring or subarray",
            "The window's rule can be updated when one element enters or leaves",
            "All numbers are positive if the rule is about a sum",
        ],
        """
def longest_unique(s):
    last, left, best = {}, 0, 0
    for right, ch in enumerate(s):
        if last.get(ch, -1) >= left:
            left = last[ch] + 1
        last[ch] = right
        best = max(best, right - left + 1)
    return best
""",
        "O(n) time, O(k) space for k distinct items.",
        [
            "Using it for sums when numbers can be negative: use prefix sums",
            "Moving `left` backwards in the unique-substring problem",
            "Recording the answer before the window is valid",
        ],
        [
            "Longest substring without repeating characters",
            "Minimum window substring",
            "Maximum sum of any k consecutive elements",
        ],
    ),
    "prefix-sum": _l(
        "Store running totals once, then any range sum is one subtraction: sum(i..j) = prefix[j+1] − prefix[i]. Combined with a hash map of earlier totals, it counts subarrays with a given sum even when numbers are negative.",
        [
            "There are many range-sum queries on fixed data",
            "You must count subarrays that add up to k",
            "A sliding window fails because of negative numbers",
        ],
        """
def count_subarrays(nums, k):
    seen, total, count = {0: 1}, 0, 0
    for value in nums:
        total += value
        count += seen.get(total - k, 0)
        seen[total] = seen.get(total, 0) + 1
    return count
""",
        "O(n) to build, O(1) per query.",
        [
            "Leaving out the starting `{0: 1}`, which misses subarrays from index 0",
            "Off-by-one between prefix length n and n + 1",
            "Rebuilding totals after every update: that needs a Fenwick tree",
        ],
        ["Subarray sum equals k", "Product of array except self", "Range sum query"],
    ),
    "linked-lists": _l(
        "Each node knows only the next one. You cannot jump to an index, but you can insert or remove in O(1) once you hold the right node. Nearly every question is about moving a few references in the right order.",
        [
            "The input is given as a head node",
            "You need the middle, the nth from the end, or to detect a cycle: use slow and fast pointers",
            "You are merging or reversing in place",
        ],
        """
def reverse_list(head):
    previous = None
    while head:
        next_node = head.next
        head.next = previous
        previous, head = head, next_node
    return previous
""",
        "O(n) time, O(1) space.",
        [
            "Losing the rest of the list by overwriting `next` first",
            "Not using a dummy head when the first node may change",
            "Checking `fast.next` without checking `fast`",
        ],
        [
            "Detect a cycle and find where it starts",
            "Merge k sorted lists",
            "Array or linked list: when is each better?",
        ],
        link=("Linked lists on VisuAlgo", "https://visualgo.net/en/list"),
    ),
    "stack": _l(
        "Last in, first out. Use a stack when the most recent unfinished thing is the next one to resolve. A monotonic stack keeps its values in order, so each new value settles every smaller one waiting for it.",
        [
            "Matching pairs such as brackets or tags",
            "Next greater or next smaller element",
            "Undo, or turning recursion into a loop",
        ],
        """
def next_greater(nums):
    answer, waiting = [-1] * len(nums), []
    for i, value in enumerate(nums):
        while waiting and nums[waiting[-1]] < value:
            answer[waiting.pop()] = value
        waiting.append(i)
    return answer
""",
        "O(n): every index is pushed and popped at most once.",
        [
            "Popping from an empty stack",
            "Storing values when you need indices",
            "Forgetting that something left on the stack at the end is unmatched",
        ],
        [
            "Valid parentheses",
            "Largest rectangle in a histogram",
            "Design a stack that returns its minimum in O(1)",
        ],
    ),
    "queue": _l(
        "First in, first out. Queues model waiting lines and drive breadth-first search. A deque opens at both ends, which gives the sliding-window maximum in linear time.",
        [
            "Things are handled in arrival order",
            "You need the shortest number of steps in an unweighted graph",
            "You need the maximum of every window",
        ],
        """
from collections import deque

def window_max(nums, k):
    queue, answer = deque(), []          # indices, values decreasing
    for i, value in enumerate(nums):
        while queue and nums[queue[-1]] <= value:
            queue.pop()
        queue.append(i)
        if queue[0] <= i - k:
            queue.popleft()
        if i >= k - 1:
            answer.append(nums[queue[0]])
    return answer
""",
        "O(1) per operation with a deque.",
        [
            "Using `list.pop(0)`, which is O(n)",
            "Marking nodes visited when they leave the queue instead of when they enter",
            "Forgetting to evict expired indices",
        ],
        [
            "Build a queue from two stacks",
            "Sliding window maximum",
            "How would you build a circular queue?",
        ],
    ),
    "trees": _l(
        "A tree problem is usually: ask both children the same question, then combine their answers. Decide what each call returns to its parent and what it only records along the way.",
        [
            "The data is hierarchical",
            "You need depth, a path, or a lowest common ancestor: depth-first",
            "You need levels or the nearest node: breadth-first",
        ],
        """
def diameter(root):
    best = 0
    def depth(node):
        nonlocal best
        if not node:
            return 0
        left, right = depth(node.left), depth(node.right)
        best = max(best, left + right)   # recorded here
        return 1 + max(left, right)      # returned to the parent
    depth(root)
    return best
""",
        "O(n) time, O(h) stack, where h is the height.",
        [
            "Checking only parent and child when validating a search tree: pass down a range",
            "Assuming the tree is balanced",
            "Mixing up what is returned and what is recorded",
        ],
        ["Validate a binary search tree", "Lowest common ancestor", "Level order traversal"],
        link=("Binary search trees on VisuAlgo", "https://visualgo.net/en/bst"),
    ),
    "graphs": _l(
        "Nodes and connections. Breadth-first search gives the fewest edges, depth-first search explores and finds cycles, a topological sort orders dependencies, and Dijkstra handles non-negative weights. Always keep a visited set.",
        [
            "A grid where you move between cells is a graph",
            "Tasks depend on other tasks: topological sort",
            "Weighted shortest path: Dijkstra with a heap",
        ],
        """
from collections import deque

def shortest_steps(graph, start, goal):
    queue, seen = deque([(start, 0)]), {start}
    while queue:
        node, steps = queue.popleft()
        if node == goal:
            return steps
        for neighbour in graph[node]:
            if neighbour not in seen:
                seen.add(neighbour)
                queue.append((neighbour, steps + 1))
    return -1
""",
        "BFS and DFS: O(V + E). Dijkstra with a heap: O((V + E) log V).",
        [
            "Forgetting disconnected parts: start a search from every unvisited node",
            "Using Dijkstra with negative weights",
            "Marking visited too late, so nodes are queued many times",
        ],
        ["Number of islands", "Course schedule", "Clone a graph"],
        link=(
            "Graph algorithms on cp-algorithms",
            "https://cp-algorithms.com/graph/breadth-first-search.html",
        ),
    ),
    "binary-search": _l(
        "Halve the search space each step. It works on more than sorted arrays: any yes/no question whose answer flips once can be searched, such as the smallest speed that finishes in time.",
        [
            "The data is sorted or was sorted and rotated",
            "You are asked for the smallest or largest value that works",
            "The limits demand something faster than O(n)",
        ],
        """
def first_true(low, high, works):   # works flips from False to True once
    while low < high:
        middle = (low + high) // 2
        if works(middle):
            high = middle           # middle may be the answer
        else:
            low = middle + 1        # middle cannot be
    return low
""",
        "O(log n) steps, times the cost of each check.",
        [
            "Writing `low = middle`, which can loop forever",
            "Mixing inclusive and exclusive ends",
            "Searching when the condition does not flip exactly once",
        ],
        [
            "Search in a rotated sorted array",
            "First and last position of a value",
            "Koko eating bananas",
        ],
        link=(
            "Binary search on cp-algorithms",
            "https://cp-algorithms.com/num_methods/binary_search.html",
        ),
    ),
    "intervals": _l(
        "Sort first, then decide with one pass. Sort by start to merge or insert. Sort by end to fit in as many as possible. For how many overlap at once, sweep over starts and ends.",
        [
            "Input is a list of start and end pairs",
            "Meetings, bookings or ranges appear",
            "You are asked about overlap, free time or rooms",
        ],
        """
def merge(intervals):
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged
""",
        "O(n log n) for the sort, then O(n).",
        [
            "Taking the new end instead of the larger one when merging",
            "Not asking whether touching intervals overlap",
            "Sorting by start when the greedy choice needs the end",
        ],
        ["Merge intervals", "Meeting rooms: the fewest rooms needed", "Insert an interval"],
    ),
    "greedy": _l(
        "Take the best-looking step now and never go back. This is only right when you can argue that some best answer includes that step, usually by swapping it in. If you cannot make that argument, try dynamic programming.",
        [
            "Sorting suggests an obvious order to take things",
            "You want the most or fewest, and one choice clearly leaves more room",
            "A counter-example is hard to find",
        ],
        """
def can_jump(nums):
    furthest = 0
    for i, jump in enumerate(nums):
        if i > furthest:
            return False
        furthest = max(furthest, i + jump)
    return True
""",
        "Usually O(n log n), because of sorting.",
        [
            "Using it for coin change with arbitrary coins",
            "Skipping the proof when the interviewer asks why it works",
            "Sorting by the wrong key",
        ],
        ["Jump game", "Gas station", "When does a greedy approach fail?"],
    ),
    "dynamic-programming": _l(
        "Solve each smaller problem once and reuse the answer. Say these four things aloud: what dp[i] means, how it follows from smaller ones, the base case, and the order to fill it in. Start with recursion plus a cache, then turn it into a table.",
        [
            "You are counting ways, or finding a best over choices",
            "The same smaller problem keeps coming back",
            "Greedy has a counter-example",
        ],
        """
def coin_change(coins, amount):
    # dp[a] = fewest coins that make a
    dp = [0] + [float("inf")] * amount
    for a in range(1, amount + 1):
        for coin in coins:
            if coin <= a:
                dp[a] = min(dp[a], dp[a - coin] + 1)
    return dp[amount] if dp[amount] != float("inf") else -1
""",
        "Number of states × work per state.",
        [
            "Writing code before defining the state in words",
            "Wrong base case, often dp[0]",
            "Looping upwards in 0/1 knapsack, which reuses an item",
        ],
        ["Longest common subsequence", "House robber", "0/1 knapsack"],
        link=(
            "Introduction to DP on cp-algorithms",
            "https://cp-algorithms.com/dynamic_programming/intro-to-dp.html",
        ),
    ),
    "sql-basics": _l(
        "A query describes the result, not the steps. The database evaluates it in this order: FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT. Knowing that order explains most errors.",
        [
            "Filter rows before grouping with WHERE",
            "Filter groups after counting with HAVING",
            "Rank rows inside each group with a window function",
        ],
        """
SELECT department, COUNT(*) AS people, AVG(salary) AS average
FROM employees
WHERE active = 1
GROUP BY department
HAVING COUNT(*) >= 3
ORDER BY average DESC;
""",
        "Depends on indexes and row counts. Check it with EXPLAIN.",
        [
            "Writing `= NULL` instead of `IS NULL`",
            "Using an aggregate in WHERE",
            "`COUNT(column)` skips NULLs, `COUNT(*)` does not",
        ],
        ["Find the second highest salary", "WHERE versus HAVING", "Find duplicate emails"],
        language="sql",
        link=(
            "SELECT in the PostgreSQL manual",
            "https://www.postgresql.org/docs/current/sql-select.html",
        ),
    ),
    "sql-joins": _l(
        "A join pairs rows from two tables by a condition. INNER keeps only matches. LEFT keeps every row on the left and fills the gaps with NULL, which is how you find what is missing.",
        [
            "Data you need sits in more than one table",
            "You need rows with no match: LEFT JOIN and IS NULL",
            "A row relates to another in the same table: self join",
        ],
        """
-- Customers who never ordered
SELECT c.name
FROM customers c
LEFT JOIN orders o ON o.customer_id = c.id
WHERE o.id IS NULL;
""",
        "Fast when the joined columns are indexed.",
        [
            "Filtering the right table in WHERE, which turns a LEFT JOIN into an INNER JOIN",
            "Double counting after joining two one-to-many tables",
            "Leaving out the condition, which pairs every row with every row",
        ],
        [
            "INNER versus LEFT JOIN",
            "Employees who earn more than their manager",
            "Customers with no orders",
        ],
        language="sql",
        link=(
            "Joins in the PostgreSQL tutorial",
            "https://www.postgresql.org/docs/current/tutorial-join.html",
        ),
    ),
    "normalization": _l(
        "Store each fact once. 1NF: one value per cell. 2NF: no column depends on only part of a composite key. 3NF: no column depends on another non-key column. Every step removes a way for data to contradict itself.",
        [
            "The same value is repeated across many rows",
            "Updating one fact means editing many rows",
            "Deleting a row would lose an unrelated fact",
        ],
        """
-- Before: orders(id, customer_id, customer_city, ...)
-- customer_city depends on customer_id, not on the order.
CREATE TABLE customers (id INTEGER PRIMARY KEY, city TEXT);
CREATE TABLE orders (
  id INTEGER PRIMARY KEY,
  customer_id INTEGER REFERENCES customers(id)
);
""",
        "Fewer anomalies, at the price of more joins.",
        [
            "Reciting definitions without an example",
            "Saying denormalising is always wrong: it is a trade for read speed",
            "Confusing 2NF and 3NF",
        ],
        [
            "Explain 1NF, 2NF and 3NF with an example",
            "What is BCNF?",
            "When would you denormalise?",
        ],
        language="sql",
    ),
    "indexing": _l(
        "An index is a sorted copy of some columns that points to the rows, usually a B-tree. Reads become a short walk down the tree instead of a scan of the whole table. Every write must update every index.",
        [
            "Columns in WHERE, JOIN or ORDER BY on large tables",
            "Queries that keep a small share of rows",
            "A composite index when columns are used together, leftmost first",
        ],
        """
CREATE INDEX idx_orders_customer_date
  ON orders (customer_id, created_at);

-- Uses the index:
--   WHERE customer_id = 7
--   WHERE customer_id = 7 AND created_at > '2026-01-01'
-- Cannot seek with it:
--   WHERE created_at > '2026-01-01'
""",
        "Lookup O(log n) instead of O(n). Writes get slower.",
        [
            "Wrapping the column in a function, which hides it from the index",
            "Indexing every column",
            "Forgetting the leftmost-prefix rule",
        ],
        [
            "How does a B-tree index work?",
            "Clustered versus non-clustered index",
            "Why is my query slow even with an index?",
        ],
        language="sql",
        link=("Use The Index, Luke", "https://use-the-index-luke.com/"),
    ),
    "transactions": _l(
        "A transaction makes several changes succeed or fail as one. ACID: atomic, consistent, isolated, durable. Isolation levels decide which side effects of other running transactions you may see.",
        [
            "Money or stock moves between rows",
            "Two users may edit the same record",
            "Partial results would be wrong",
        ],
        """
BEGIN;
UPDATE accounts SET balance = balance - 500 WHERE id = 1;
UPDATE accounts SET balance = balance + 500 WHERE id = 2;
COMMIT;   -- or ROLLBACK if anything failed
""",
        "Stricter isolation is safer and allows less at the same time.",
        [
            "Mixing up dirty, non-repeatable and phantom reads",
            "Locking rows in different orders, which causes deadlocks",
            "Holding a transaction open during a network call",
        ],
        [
            "Explain ACID with a bank transfer",
            "What are the isolation levels?",
            "How do you avoid a lost update?",
        ],
        language="sql",
        link=(
            "Isolation in the PostgreSQL manual",
            "https://www.postgresql.org/docs/current/transaction-iso.html",
        ),
    ),
    "operating-systems": _l(
        "The operating system shares the processor, memory and devices between programs. A process owns its memory; threads inside it share that memory. Virtual memory gives each process its own address space, mapped to real memory a page at a time.",
        [
            "Explaining process versus thread",
            "Reasoning about race conditions and deadlock",
            "Explaining paging, page faults and thrashing",
        ],
        """
from threading import Lock, Thread

count, lock = 0, Lock()

def work():
    global count
    for _ in range(100_000):
        with lock:          # without this, updates can be lost
            count += 1

threads = [Thread(target=work) for _ in range(2)]
[t.start() for t in threads]; [t.join() for t in threads]
print(count)                # 200000
""",
        "Context switches cost time. Switching threads is cheaper than switching processes.",
        [
            "Naming the four deadlock conditions without saying how to break one",
            "Confusing a mutex with a semaphore",
            "Mixing up paging and segmentation",
        ],
        [
            "Process versus thread",
            "The four conditions for deadlock",
            "What happens on a page fault?",
        ],
        link=(
            "Operating Systems: Three Easy Pieces (free book)",
            "https://pages.cs.wisc.edu/~remzi/OSTEP/",
        ),
    ),
    "computer-networks": _l(
        "Each layer relies on the one below. IP delivers packets between machines without guarantees. TCP adds order and reliability. HTTP adds requests and responses. TLS adds privacy.",
        [
            "What happens when you type a web address and press Enter",
            "Choosing TCP or UDP",
            "Debugging: name lookup, connection, encryption, then the response",
        ],
        """
# What happens when you open https://example.com
# 1. DNS     name -> IP address
# 2. TCP     SYN, SYN-ACK, ACK
# 3. TLS     agree on keys, check the certificate
# 4. HTTP    GET / -> 200 with HTML
# 5. Browser parses HTML, then fetches CSS, JS and images
""",
        "Every round trip adds delay, so fewer round trips load faster.",
        [
            "Saying UDP is just worse: it suits live audio and video",
            "Confusing status codes 401 and 403",
            "Forgetting DNS caching",
        ],
        [
            "What happens when you open a website?",
            "TCP versus UDP",
            "How does HTTPS keep data private?",
        ],
        link=(
            "HTTP overview on MDN",
            "https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Overview",
        ),
    ),
    "oop": _l(
        "Objects keep data and the code that uses it together. Encapsulation hides details, abstraction exposes only what matters, inheritance shares behaviour and polymorphism lets different types answer the same call. Prefer composition unless one thing truly is a kind of the other.",
        [
            "Low-level design rounds: parking lot, elevator, splitwise",
            "Several types share an interface but behave differently",
            "Code changes keep breaking unrelated parts",
        ],
        """
from abc import ABC, abstractmethod

class Payment(ABC):
    @abstractmethod
    def pay(self, amount): ...

class Upi(Payment):
    def pay(self, amount): return f"UPI {amount}"

class Card(Payment):
    def pay(self, amount): return f"Card {amount}"

def checkout(method: Payment, amount):   # no if/else per type
    return method.pay(amount)
""",
        "Good design makes a new case a new class, not an edit everywhere.",
        [
            "Confusing overloading with overriding",
            "Deep inheritance chains",
            "Listing SOLID without an example of each",
        ],
        [
            "Explain the four pillars with one example",
            "Abstract class versus interface",
            "Design a parking lot",
        ],
    ),
    "quantitative": _l(
        "Most questions use a few relations: percentages as multipliers, ratios as parts, work as a rate per day, speed as distance over time. Turn the words into one of these and the arithmetic is short.",
        [
            "Percent change: multiply by 1 ± r",
            "Work: add rates, not days",
            "Trains: total distance is the sum of the lengths being crossed",
        ],
        """
Successive change of +20% then -10%
  1.20 x 0.90 = 1.08          -> up 8%

A finishes in 12 days, B in 6
  1/12 + 1/6 = 3/12           -> 4 days together

150 m train at 54 km/h (15 m/s) crosses a 300 m bridge
  (150 + 300) / 15            -> 30 seconds
""",
        "Aim for about a minute a question. Skip and return if stuck.",
        [
            "Adding percentages that apply one after another",
            "Averaging two speeds directly",
            "Forgetting to convert km/h to m/s: multiply by 5/18",
        ],
        ["Time and work", "Profit and loss", "Probability with dice and cards"],
        language="text",
    ),
    "logical-reasoning": _l(
        "Draw it. Put seating, blood relations and directions on paper and fill in the certain facts first. For syllogisms, trust only what the statements force, not what is true in real life.",
        [
            "Arrangements: fix one person, then place the rest",
            "Series: check differences, then ratios, then alternating patterns",
            "Syllogisms: draw circles and look for one counter-example",
        ],
        """
Series  3, 7, 15, 31, ?
  differences 4, 8, 16, 32    -> 63
  (each term is 2n + 1)

All pens are blue. Some blue things are new.
  "Some pens are new"         -> does not follow:
  the new blue things may not be pens
""",
        "A clean diagram saves more time than mental tracking.",
        [
            "Mixing up left and right when people face the centre",
            "Using outside knowledge in a syllogism",
            "Assuming something the text never said",
        ],
        ["Seating arrangements", "Coding and decoding", "Blood relations"],
        language="text",
    ),
    "verbal-ability": _l(
        "Find the subject and the verb first; most grammar errors sit between them. In reading questions, the right answer is supported by a line you can point to, not by what sounds sensible.",
        [
            "Error spotting: agreement, tense, prepositions, then articles",
            "Fill the blank: decide the tone before reading the options",
            "Reading: read the questions first, then the passage",
        ],
        """
"The list of items are on the desk."
  subject: list (singular)    -> "is"

"Neither the manager nor the engineers was told."
  verb follows the nearer one: engineers -> "were"

"He is good in mathematics."  -> "good at"
""",
        "Reading daily helps more than memorising word lists.",
        [
            "Choosing an answer that is true but not in the passage",
            "Matching the verb to the nearest noun instead of the subject",
            "Ignoring words such as not, except and least",
        ],
        ["Subject and verb agreement", "Para jumbles", "Reading comprehension"],
        language="text",
    ),
}


def _reading_minutes(lesson: dict) -> int:
    """Reading at 150 words a minute, a minute for each code block and two for the questions."""
    texts = [lesson["idea"], lesson["cost"], *lesson["when"], *lesson["pitfalls"], *lesson["asked"]]
    texts += [part["text"] for part in lesson["parts"]]
    texts += [lesson["example"]["ask"], *lesson["example"]["steps"], lesson["example"]["answer"]]
    texts += [text for item in lesson["check"] for text in item.values()]
    blocks = 1 + sum(1 for part in lesson["parts"] if part["code"])
    return round(sum(len(text.split()) for text in texts) / 150) + blocks + 2


for _slug, _lesson in LESSONS.items():
    _lesson.update(LESSON_TEXT[_slug])
    _lesson["minutes"] = _reading_minutes(_lesson)
