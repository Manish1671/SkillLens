"""Sheet problems that can be solved here: graphs, binary search, intervals, greedy and DP."""

# ruff: noqa: E501

from app.seed.reference import problem as p

# Graphs
p("flood-fill", "Flood Fill", "graphs", "E", 15,
  "`image` is a grid of colours. Starting at row `row`, column `column`, paint that cell and every cell joined to it (up, down, left, right) that has the same starting colour. Return the grid painted with `colour`.",
  "Spread out from the start with a stack or a queue and paint as you go. If the new colour equals the old one, there is nothing to do. O(cells).",
  ["What stops you from visiting a cell twice?", "What goes wrong when the new colour is the same as the old one?"],
  '''
def flood_fill(image, row, column, colour):
    old = image[row][column]
    if old == colour:
        return image
    stack = [(row, column)]
    while stack:
        r, c = stack.pop()
        if 0 <= r < len(image) and 0 <= c < len(image[0]) and image[r][c] == old:
            image[r][c] = colour
            stack += [(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)]
    return image
''', [([[1, 1, 1], [1, 1, 0], [1, 0, 1]], 1, 1, 2), ([[0, 0, 0], [0, 0, 0]], 0, 0, 0), ([[3]], 0, 0, 4), ([[1, 0], [0, 1]], 0, 0, 5)], [[2, 2, 2], [2, 2, 0], [2, 0, 1]])

p("course-schedule-ii", "Course Order", "graphs queue", "M", 30,
  "There are `n` courses, numbered from 0. Each pair `[a, b]` in `needs` means course `b` must come before course `a`. Return an order that allows all of them. Whenever several courses are possible, take the smallest number. Return an empty list if it cannot be done.",
  "Count what each course still waits for. Take courses that wait for nothing, and lower the count of those that follow. If some are never freed, there is a circle. A heap gives the smallest number first.",
  ["Which courses can you take on day one?", "Taking a course may free others. When should you add those?"],
  '''
def course_order(n, needs):
    import heapq

    waiting, after = [0] * n, [[] for _ in range(n)]
    for course, before in needs:
        waiting[course] += 1
        after[before].append(course)
    ready = [course for course in range(n) if waiting[course] == 0]
    order = []
    while ready:
        course = heapq.heappop(ready)
        order.append(course)
        for later in after[course]:
            waiting[later] -= 1
            if waiting[later] == 0:
                heapq.heappush(ready, later)
    return order if len(order) == n else []
''', [(4, [[1, 0], [2, 0], [3, 1], [3, 2]]), (2, [[1, 0], [0, 1]]), (3, []), (4, [[0, 3], [1, 3]]), (1, [])], [0, 1, 2, 3])

p("pacific-atlantic-water-flow", "Water to Both Oceans", "graphs", "M", 35,
  "`heights` is a map of land. One ocean touches the top and left edges, another touches the bottom and right edges. Water flows to a neighbour (up, down, left, right) of the same height or lower. Return every cell `[row, column]` whose water can reach both oceans, in any order.",
  "Go backwards: climb from each ocean to cells of equal or greater height, and keep the cells both climbs reach. O(cells).",
  ["Following water from every cell repeats a lot of work.", "Start from the oceans and walk uphill."],
  '''
def reaches_both(heights):
    rows, columns = len(heights), len(heights[0])

    def climb(starts):
        seen, stack = set(starts), list(starts)
        while stack:
            r, c = stack.pop()
            for y, x in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                inside = 0 <= y < rows and 0 <= x < columns
                if inside and (y, x) not in seen and heights[y][x] >= heights[r][c]:
                    seen.add((y, x))
                    stack.append((y, x))
        return seen

    top_left = [(0, c) for c in range(columns)] + [(r, 0) for r in range(rows)]
    bottom_right = [(rows - 1, c) for c in range(columns)] + [(r, columns - 1) for r in range(rows)]
    return [list(cell) for cell in sorted(climb(top_left) & climb(bottom_right))]
''', [([[1, 2, 2, 3, 5], [3, 2, 3, 4, 4], [2, 4, 5, 3, 1], [6, 7, 1, 4, 5], [5, 1, 1, 2, 4]],), ([[1]],), ([[2, 1], [1, 2]],), ([[3, 3, 3], [3, 1, 3], [0, 2, 4]],)], [[0, 4], [1, 3], [1, 4], [2, 2], [3, 0], [3, 1], [4, 0]], compare="sets")

p("surrounded-regions", "Surrounded Regions", "graphs", "M", 30,
  "`board` is a list of strings of `X` and `O`. A group of joined `O`s is captured when none of them is on the edge of the board. Return the board with every captured `O` changed to `X`.",
  "Find the safe ones instead: spread from every `O` on the edge. Everything not reached is captured. O(cells).",
  ["Which groups can never be captured?", "Mark from the edges inwards, then change the rest."],
  '''
def capture(board):
    rows, columns = len(board), len(board[0])
    safe = set()
    stack = [(r, c) for r in range(rows) for c in range(columns)
             if r in (0, rows - 1) or c in (0, columns - 1)]
    while stack:
        r, c = stack.pop()
        inside = 0 <= r < rows and 0 <= c < columns
        if inside and board[r][c] == "O" and (r, c) not in safe:
            safe.add((r, c))
            stack += [(r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)]
    return ["".join("O" if (r, c) in safe else "X" for c in range(columns)) for r in range(rows)]
''', [(["XXXX", "XOOX", "XXOX", "XOXX"],), (["X"],), (["OOO", "OOO", "OOO"],), (["XXX", "XOX", "XXX"],)], ["XXXX", "XXXX", "XXXX", "XOXX"])

p("word-ladder", "Word Ladder", "graphs queue", "H", 40,
  "Change one letter at a time to turn `begin` into `end`. Every word after the first must be in `words`. Return how many words the shortest chain holds, counting both ends, or 0 if there is none. All words have the same length.",
  "Words are places and one-letter changes are roads, so the shortest chain is a breadth-first search. Try every letter in every position and look it up in a set. O(words × length × 26).",
  ["Shortest number of steps, all steps equal: which search fits?", "Making every possible neighbour is faster than comparing all pairs of words."],
  '''
def ladder_length(begin, end, words):
    left = set(words)
    level, length = [begin], 1
    while level:
        if end in level:
            return length
        found = set()
        for word in level:
            for i in range(len(word)):
                for letter in "abcdefghijklmnopqrstuvwxyz":
                    found.add(word[:i] + letter + word[i + 1:])
        level = found & left
        left -= level
        length += 1
    return 0
''', [("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"]), ("hit", "cog", ["hot", "dot", "dog", "lot", "log"]), ("a", "c", ["a", "b", "c"]), ("ab", "cd", ["ad", "cd"])], 5)

p("network-delay-time", "Network Delay Time", "graphs", "M", 35,
  "Computers are numbered 1 to `n`. Each `[a, b, time]` in `links` means a signal takes `time` to go from `a` to `b`, one way. A signal starts at `start`. Return how long until every computer has it, or -1 if some never get it.",
  "This is the shortest path from one place with different costs, so use Dijkstra's method with a heap. The answer is the largest of the shortest times. O(links × log links).",
  ["The last computer to hear decides the answer.", "Always spread next from the computer with the smallest known time."],
  '''
def delay(links, n, start):
    import heapq

    roads = {}
    for a, b, time in links:
        roads.setdefault(a, []).append((b, time))
    done, heap = {}, [(0, start)]
    while heap:
        time, node = heapq.heappop(heap)
        if node in done:
            continue
        done[node] = time
        for other, cost in roads.get(node, []):
            if other not in done:
                heapq.heappush(heap, (time + cost, other))
    return max(done.values()) if len(done) == n else -1
''', [([[2, 1, 1], [2, 3, 1], [3, 4, 1]], 4, 2), ([[1, 2, 1]], 2, 1), ([[1, 2, 1]], 2, 2), ([[1, 2, 5], [1, 3, 1], [3, 2, 1]], 3, 1)], 2)

p("cheapest-flights-within-k-stops", "Cheapest Flight With Few Stops", "graphs dynamic-programming", "M", 35,
  "Cities are numbered 0 to `n - 1`, and each flight is `[from, to, price]`. Return the lowest price from `source` to `target` with at most `stops` cities in between, or -1 if there is no such trip.",
  "Keep the best price to each city. Repeat `stops + 1` times: try every flight, using the prices from the round before so each round adds one flight only. O(stops × flights).",
  ["At most `k` stops means at most `k + 1` flights.", "Use a copy of the last round's prices. Otherwise one round could use two flights."],
  '''
def cheapest(n, flights, source, target, stops):
    price = [float("inf")] * n
    price[source] = 0
    for _ in range(stops + 1):
        before = price[:]
        for a, b, cost in flights:
            price[b] = min(price[b], before[a] + cost)
    return -1 if price[target] == float("inf") else price[target]
''', [(4, [[0, 1, 100], [1, 2, 100], [2, 0, 100], [1, 3, 600], [2, 3, 200]], 0, 3, 1), (3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 1), (3, [[0, 1, 100], [1, 2, 100], [0, 2, 500]], 0, 2, 0), (2, [], 0, 1, 1)], 700)

p("redundant-connection", "Redundant Connection", "graphs", "M", 30,
  "A tree with nodes 1 to `n` had one extra link added, which made a loop. `links` holds them all in order. Return the link that can go so the rest is a tree again. If several would do, return the one that comes last in the list.",
  "Join groups one link at a time with union-find. The first link whose two ends are already in the same group closes the loop, and it is also the last one that could be removed. Nearly O(n).",
  ["When does adding a link make a loop?", "Union-find tells you quickly whether two nodes are already connected."],
  '''
def extra_link(links):
    parent = list(range(len(links) + 1))

    def find(node):
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    for a, b in links:
        x, y = find(a), find(b)
        if x == y:
            return [a, b]
        parent[x] = y
''', [([[1, 2], [1, 3], [2, 3]],), ([[1, 2], [2, 3], [3, 4], [1, 4], [1, 5]],), ([[1, 2], [2, 3], [3, 1]],)], [2, 3])

p("accounts-merge", "Accounts Merge", "graphs hashing", "M", 35,
  "Each account is `[name, email, email, …]`. Two accounts belong to the same person if they share an email; the same name alone is not enough. Return the merged accounts, each as the name followed by its emails with no repeats. Order does not matter.",
  "Join the emails of each account into one group with union-find, then collect the emails by group. O(emails × log emails) with the sort.",
  ["Emails connect accounts. Think of a graph of emails.", "Join every email in an account to the first one."],
  '''
def merge_accounts(accounts):
    parent, owner = {}, {}

    def find(email):
        while parent[email] != email:
            parent[email] = parent[parent[email]]
            email = parent[email]
        return email

    for name, *emails in accounts:
        for email in emails:
            parent.setdefault(email, email)
            owner[email] = name
            parent[find(email)] = find(emails[0])
    groups = {}
    for email in sorted(parent):
        groups.setdefault(find(email), []).append(email)
    return [[owner[emails[0]], *emails] for emails in groups.values()]
''', [([["Asha", "a@x.in", "b@x.in"], ["Asha", "c@x.in"], ["Asha", "b@x.in", "d@x.in"]],), ([["Ravi", "r@x.in"], ["Ravi", "s@x.in"]],), ([["A", "1@x.in", "2@x.in"], ["A", "3@x.in", "4@x.in"], ["A", "2@x.in", "3@x.in"]],)], [["Asha", "a@x.in", "b@x.in", "d@x.in"], ["Asha", "c@x.in"]], compare="sets")

p("is-graph-bipartite", "Two Teams", "graphs", "M", 25,
  "`graph[i]` lists the people that person `i` cannot work with. Return `true` if everyone can be put into two teams so that no team holds such a pair. The graph may have separate parts.",
  "Give a person team 0, their neighbours team 1, and so on. If two neighbours ever need the same team, it fails. Start again in each separate part. O(people + pairs).",
  ["Once you choose one person's team, whose teams are decided?", "Do not forget people who are not connected to the first one."],
  '''
def two_teams(graph):
    team = {}
    for start in range(len(graph)):
        if start in team:
            continue
        team[start], stack = 0, [start]
        while stack:
            person = stack.pop()
            for other in graph[person]:
                if other not in team:
                    team[other] = 1 - team[person]
                    stack.append(other)
                elif team[other] == team[person]:
                    return False
    return True
''', [([[1, 3], [0, 2], [1, 3], [0, 2]],), ([[1, 2, 3], [0, 2], [0, 1, 3], [0, 2]],), ([[], [2], [1]],), ([[1], [0], [3, 4], [2, 4], [2, 3]],)], True)

p("word-search", "Word Search", "graphs", "M", 35,
  "`board` is a grid of letters given as strings. Return `true` if `word` can be spelled by moving up, down, left or right from cell to cell, using each cell at most once.",
  "Try every cell as the start. Mark a cell while it is in use, try its neighbours, and unmark it when you step back. O(cells × 3^length).",
  ["When a path fails, what must you undo?", "Stop as soon as a letter does not match."],
  '''
def word_exists(board, word):
    rows, columns, used = len(board), len(board[0]), set()

    def walk(r, c, i):
        if i == len(word):
            return True
        inside = 0 <= r < rows and 0 <= c < columns
        if not inside or (r, c) in used or board[r][c] != word[i]:
            return False
        used.add((r, c))
        found = any(walk(y, x, i + 1) for y, x in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)))
        used.remove((r, c))
        return found

    return any(walk(r, c, 0) for r in range(rows) for c in range(columns))
''', [(["ABCE", "SFCS", "ADEE"], "ABCCED"), (["ABCE", "SFCS", "ADEE"], "SEE"), (["ABCE", "SFCS", "ADEE"], "ABCB"), (["A"], "A"), (["AB"], "ABA")], True)

p("min-cost-to-connect-all-points", "Connect All Points", "graphs greedy", "M", 35,
  "Joining points `[x1, y1]` and `[x2, y2]` costs |x1 - x2| + |y1 - y2|. Return the lowest total cost to connect all `points`.",
  "This is a minimum spanning tree. Start with one point and always add the closest point not yet connected (Prim's method). O(n²).",
  ["You need exactly `n - 1` links and no loops.", "Keep each point's distance to the connected group, and update it as the group grows."],
  '''
def connect_cost(points):
    cost = [float("inf")] * len(points)
    cost[0], left, total = 0, set(range(len(points))), 0
    while left:
        near = min(left, key=lambda i: cost[i])
        left.remove(near)
        total += cost[near]
        x, y = points[near]
        for i in left:
            cost[i] = min(cost[i], abs(points[i][0] - x) + abs(points[i][1] - y))
    return total
''', [([[0, 0], [2, 2], [3, 10], [5, 2], [7, 0]],), ([[3, 12], [-2, 5], [-4, 1]],), ([[0, 0]],), ([[0, 0], [1, 1], [1, 0], [-1, 1]],)], 20)

# Binary search
p("search-insert-position", "Search Insert Position", "binary-search", "E", 15,
  "`nums` is sorted with no repeats. Return the index of `target`, or the index where it should be inserted to keep the order. Use O(log n) time.",
  "Search for the first value that is not smaller than the target. O(log n).",
  ["Both cases have one description: the first index whose value is at least `target`.", "What should you return when every value is smaller?"],
  '''
def insert_position(nums, target):
    low, high = 0, len(nums)
    while low < high:
        middle = (low + high) // 2
        if nums[middle] < target:
            low = middle + 1
        else:
            high = middle
    return low
''', [([1, 3, 5, 6], 5), ([1, 3, 5, 6], 2), ([1, 3, 5, 6], 7), ([1, 3, 5, 6], 0), ([], 4)], 2)

p("search-a-2d-matrix", "Search a Sorted Matrix", "binary-search arrays", "M", 20,
  "Each row of `matrix` is sorted, and each row starts with a value larger than the last one of the row above. Return `true` if `target` is in it, in O(log(rows × columns)).",
  "Read the matrix as one long sorted list. Position `i` is row `i // columns`, column `i % columns`. One binary search is enough.",
  ["Join the rows end to end. What do you get?", "Turn one index into a row and a column."],
  '''
def in_matrix(matrix, target):
    columns = len(matrix[0])
    low, high = 0, len(matrix) * columns - 1
    while low <= high:
        middle = (low + high) // 2
        value = matrix[middle // columns][middle % columns]
        if value == target:
            return True
        if value < target:
            low = middle + 1
        else:
            high = middle - 1
    return False
''', [([[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], 3), ([[1, 3, 5, 7], [10, 11, 16, 20], [23, 30, 34, 60]], 13), ([[1]], 1), ([[1], [3]], 3), ([[1, 1]], 2)], True)

p("find-minimum-in-rotated-sorted-array", "Minimum of a Rotated Array", "binary-search", "M", 20,
  "A sorted list with no repeats was rotated: some values moved from the front to the end. Return the smallest value in O(log n).",
  "Compare the middle with the right end. If the middle is larger, the minimum is to its right; otherwise it is the middle or to its left. O(log n).",
  ["The list is two rising parts. Which part is the middle in?", "Comparing with the right end works even when the list was not rotated."],
  '''
def rotated_min(nums):
    low, high = 0, len(nums) - 1
    while low < high:
        middle = (low + high) // 2
        if nums[middle] > nums[high]:
            low = middle + 1
        else:
            high = middle
    return nums[low]
''', [([3, 4, 5, 1, 2],), ([4, 5, 6, 7, 0, 1, 2],), ([11, 13, 15, 17],), ([2, 1],), ([5],)], 1)

p("find-first-and-last-position-of-element-in-sorted-array", "First and Last Position", "binary-search", "M", 25,
  "`nums` is sorted and may hold repeats. Return the first and last index of `target`, or `[-1, -1]` if it is missing, in O(log n).",
  "Find where the target could first go, then where the next larger number could first go. The last index is one before that. Two binary searches, O(log n).",
  ["Finding one copy and walking outwards is O(n) when all values are equal.", "Search for the first value that is at least `target`, then for `target + 1`."],
  '''
def first_and_last(nums, target):
    def first_at_least(value):
        low, high = 0, len(nums)
        while low < high:
            middle = (low + high) // 2
            if nums[middle] < value:
                low = middle + 1
            else:
                high = middle
        return low

    start = first_at_least(target)
    if start == len(nums) or nums[start] != target:
        return [-1, -1]
    return [start, first_at_least(target + 1) - 1]
''', [([5, 7, 7, 8, 8, 10], 8), ([5, 7, 7, 8, 8, 10], 6), ([], 0), ([1], 1), ([2, 2, 2], 2)], [3, 4])

p("find-peak-element", "Find the Peak", "binary-search", "M", 20,
  "`nums` rises to one highest value and then falls. It may also only rise or only fall. Neighbours are never equal. Return the index of the highest value in O(log n).",
  "Compare the middle with the next value. If the next is larger you are still climbing, so go right; otherwise the peak is here or on the left. O(log n).",
  ["Look at two neighbours in the middle. Which way is uphill?", "Keep the half that must hold the peak."],
  '''
def peak(nums):
    low, high = 0, len(nums) - 1
    while low < high:
        middle = (low + high) // 2
        if nums[middle] < nums[middle + 1]:
            low = middle + 1
        else:
            high = middle
    return low
''', [([1, 2, 3, 1],), ([1, 3, 5, 6, 4],), ([1],), ([3, 2, 1],), ([1, 2],)], 2)

p("capacity-to-ship-packages-within-d-days", "Ship Within D Days", "binary-search greedy", "M", 30,
  "Packages of the given `weights` must go in order. Each day the ship takes the next packages up to its capacity. Return the smallest capacity that ships everything within `days` days.",
  "If a capacity works, every larger one does too, so search for the smallest that works. It lies between the heaviest package and the total. O(n log total).",
  ["Given a capacity, can you count the days it needs?", "Search over the answer instead of over the list."],
  '''
def ship_capacity(weights, days):
    def days_needed(capacity):
        used, load = 1, 0
        for weight in weights:
            if load + weight > capacity:
                used, load = used + 1, 0
            load += weight
        return used

    low, high = max(weights), sum(weights)
    while low < high:
        middle = (low + high) // 2
        if days_needed(middle) <= days:
            high = middle
        else:
            low = middle + 1
    return low
''', [([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5), ([3, 2, 2, 4, 1, 4], 3), ([1, 2, 3, 1, 1], 4), ([7], 1)], 15)

p("median-of-two-sorted-arrays", "Median of Two Sorted Arrays", "binary-search", "H", 45,
  "`a` and `b` are sorted and not both empty. Return the median of all their values together. With an even count, it is the average of the two middle values. Aim for O(log n).",
  "Cut both lists so the left parts hold half of all values. The cut is right when each left end is no larger than the other list's right end. Binary search the cut in the shorter list. O(log of the shorter length).",
  ["Merging works in O(n). What does the median really need to know?", "If you take `i` values from `a`, how many must come from `b`?"],
  '''
def median(a, b):
    if len(a) > len(b):
        a, b = b, a
    total = len(a) + len(b)
    half = (total + 1) // 2
    low, high = 0, len(a)
    while True:
        i = (low + high) // 2
        j = half - i
        a_left = a[i - 1] if i else float("-inf")
        a_right = a[i] if i < len(a) else float("inf")
        b_left = b[j - 1] if j else float("-inf")
        b_right = b[j] if j < len(b) else float("inf")
        if a_left > b_right:
            high = i - 1
        elif b_left > a_right:
            low = i + 1
        elif total % 2:
            return float(max(a_left, b_left))
        else:
            return (max(a_left, b_left) + min(a_right, b_right)) / 2
''', [([1, 3], [2]), ([1, 2], [3, 4]), ([], [1]), ([1, 2, 5], [3, 9, 10, 12]), ([4, 5], [1, 2, 3])], 2.0)

p("time-based-key-value-store", "Value at a Time", "binary-search", "M", 25,
  "`changes` lists `[time, value]` pairs in order of time: from that time on, a setting has that value. For each time in `asked`, return the value in force then, or -1 if it was not set yet. Each answer should take O(log n).",
  "Find the last change at or before the time asked, with binary search. O(log n) for each question.",
  ["The changes are already sorted by time.", "Find the first change after the asked time and step back one."],
  '''
def values_at(changes, asked):
    out = []
    for time in asked:
        low, high = 0, len(changes)
        while low < high:
            middle = (low + high) // 2
            if changes[middle][0] <= time:
                low = middle + 1
            else:
                high = middle
        out.append(changes[low - 1][1] if low else -1)
    return out
''', [([[1, 10], [4, 20]], [1, 3, 4, 5, 0]), ([[5, 7]], [4, 5, 6]), ([[1, 1], [2, 2], [3, 3]], [2, 9])], [10, 10, 20, 20, -1])

# Intervals
p("insert-interval", "Insert Interval", "intervals", "M", 25,
  "`intervals` is sorted by start and nothing in it overlaps. Add `extra` and merge whatever it touches. Return the new sorted list.",
  "Keep those that end before the new one starts, merge those that overlap it, then keep the rest. O(n).",
  ["Split the list into three groups: before, touching and after.", "Merging takes the smallest start and the largest end."],
  '''
def insert(intervals, extra):
    before, after = [], []
    start, end = extra
    for low, high in intervals:
        if high < start:
            before.append([low, high])
        elif low > end:
            after.append([low, high])
        else:
            start, end = min(start, low), max(end, high)
    return before + [[start, end]] + after
''', [([[1, 3], [6, 9]], [2, 5]), ([[1, 2], [3, 5], [6, 7], [8, 10], [12, 16]], [4, 8]), ([], [5, 7]), ([[1, 5]], [6, 8]), ([[3, 4]], [1, 2])], [[1, 5], [6, 9]])

p("minimum-number-of-arrows-to-burst-balloons", "Fewest Arrows", "intervals greedy", "M", 25,
  "Each balloon covers `[start, end]` along a wall. An arrow shot at position `x` bursts every balloon with start ≤ x ≤ end. Return the fewest arrows that burst them all.",
  "Sort by end. Shoot at the end of the first balloon left, which bursts everything that has started by then. Repeat. O(n log n).",
  ["The balloon that ends first must be hit somewhere. Where is the best place?", "Sort by end point."],
  '''
def fewest_arrows(balloons):
    arrows, last = 0, float("-inf")
    for start, end in sorted(balloons, key=lambda item: item[1]):
        if start > last:
            arrows, last = arrows + 1, end
    return arrows
''', [([[10, 16], [2, 8], [1, 6], [7, 12]],), ([[1, 2], [3, 4], [5, 6]],), ([[1, 2], [2, 3], [3, 4]],), ([],), ([[1, 9], [2, 3], [4, 5]],)], 2)

p("interval-list-intersections", "Shared Free Time", "intervals two-pointers", "M", 25,
  "`a` and `b` each list the times one person is free as `[start, end]`, sorted and without overlaps. Return the times both are free. A shared single moment counts, such as `[5, 5]`.",
  "Compare the current time of each. The overlap runs from the later start to the earlier end. Then move on whichever ends first. O(a + b).",
  ["When do `[1, 5]` and `[3, 9]` overlap?", "Which of the two can you be finished with?"],
  '''
def shared_time(a, b):
    out, i, j = [], 0, 0
    while i < len(a) and j < len(b):
        start, end = max(a[i][0], b[j][0]), min(a[i][1], b[j][1])
        if start <= end:
            out.append([start, end])
        if a[i][1] < b[j][1]:
            i += 1
        else:
            j += 1
    return out
''', [([[0, 2], [5, 10], [13, 23], [24, 25]], [[1, 5], [8, 12], [15, 24], [25, 26]]), ([[1, 3]], []), ([[1, 7]], [[3, 10]]), ([[1, 2]], [[3, 4]])], [[1, 2], [5, 5], [8, 10], [15, 23], [24, 24], [25, 25]])

# Greedy
p("jump-game-ii", "Fewest Jumps", "greedy arrays", "M", 25,
  "`nums[i]` is the furthest you can jump forward from index `i`. You start at index 0, and the end can always be reached. Return the fewest jumps to the last index.",
  "Think in rounds: all places reachable in one jump, then in two. When you pass the end of the current round, add a jump and extend to the furthest place seen. O(n).",
  ["Which places can you reach with exactly one jump?", "Keep the end of the current round and the furthest reach so far."],
  '''
def fewest_jumps(nums):
    jumps = end = reach = 0
    for i in range(len(nums) - 1):
        reach = max(reach, i + nums[i])
        if i == end:
            jumps, end = jumps + 1, reach
    return jumps
''', [([2, 3, 1, 1, 4],), ([2, 3, 0, 1, 4],), ([0],), ([1, 1, 1],), ([5, 1, 1, 1, 1, 1],)], 2)

p("gas-station", "Gas Station", "greedy", "M", 25,
  "Stations stand in a circle. Station `i` gives `gas[i]`, and driving to the next one uses `cost[i]`. You start with an empty tank. Return the station from which you can drive the full circle, or -1. There is at most one answer.",
  "If the total gas is less than the total cost, it is impossible. Otherwise start again after every station where the tank goes below 0; the last such start works. O(n).",
  ["When is it impossible, whatever the start?", "If you run dry between A and B, can a start between them do better?"],
  '''
def start_station(gas, cost):
    if sum(gas) < sum(cost):
        return -1
    start = tank = 0
    for i in range(len(gas)):
        tank += gas[i] - cost[i]
        if tank < 0:
            start, tank = i + 1, 0
    return start
''', [([1, 2, 3, 4, 5], [3, 4, 5, 1, 2]), ([2, 3, 4], [3, 4, 3]), ([5], [4]), ([3, 1, 1], [1, 2, 2])], 3)

p("candy", "Candy", "greedy arrays", "H", 35,
  "Children stand in a line, each with a rating. Everyone gets at least one sweet, and a child rated higher than a neighbour gets more than that neighbour. Return the fewest sweets you need.",
  "Go left to right to satisfy the left neighbours, then right to left for the right ones, keeping the larger number. O(n).",
  ["Handle the rule for left neighbours alone first.", "In the second pass, never lower what the first pass gave."],
  '''
def fewest_sweets(ratings):
    sweets = [1] * len(ratings)
    for i in range(1, len(ratings)):
        if ratings[i] > ratings[i - 1]:
            sweets[i] = sweets[i - 1] + 1
    for i in range(len(ratings) - 2, -1, -1):
        if ratings[i] > ratings[i + 1]:
            sweets[i] = max(sweets[i], sweets[i + 1] + 1)
    return sum(sweets)
''', [([1, 0, 2],), ([1, 2, 2],), ([1, 3, 2, 2, 1],), ([5],), ([1, 2, 3, 2, 1],)], 5)

p("partition-labels", "Partition Labels", "greedy hashing", "M", 25,
  "Cut `s` into as many pieces as you can so that no letter appears in two pieces. Return the length of each piece.",
  "Note where each letter appears last. Walk along and stretch the current piece to the last place of every letter in it; cut when you get there. O(n).",
  ["The first piece must reach the last `s[0]`, at least.", "What happens when a letter inside the piece appears again further away?"],
  '''
def piece_lengths(s):
    last = {char: i for i, char in enumerate(s)}
    out, start, end = [], 0, 0
    for i, char in enumerate(s):
        end = max(end, last[char])
        if i == end:
            out.append(i - start + 1)
            start = i + 1
    return out
''', [("ababcbacadefegdehijhklij",), ("eccbbbbdec",), ("abc",), ("a",), ("aba",)], [9, 7, 8])

p("task-scheduler", "Task Scheduler", "greedy hashing", "M", 30,
  "`tasks` is a string with one letter for each task, and each takes one unit of time. Two tasks with the same letter need at least `gap` units between them. Return the least time to finish all, counting idle time.",
  "The most common letter sets the frame: (count - 1) blocks of length gap + 1, plus one place for each letter that is equally common. The answer is that or the number of tasks, whichever is larger. O(n).",
  ["Place the most common task first and see the gaps it leaves.", "If there are enough other tasks, there is no idle time at all."],
  '''
def least_time(tasks, gap):
    counts = {}
    for task in tasks:
        counts[task] = counts.get(task, 0) + 1
    most = max(counts.values())
    ties = sum(count == most for count in counts.values())
    return max(len(tasks), (most - 1) * (gap + 1) + ties)
''', [("AAABBB", 2), ("AAABBB", 0), ("AAAAAABCDEFG", 2), ("A", 5), ("ABCABC", 3)], 8)

p("lemonade-change", "Lemonade Change", "greedy", "E", 15,
  "Each lemonade costs 5. Customers pay with a 5, a 10 or a 20 note, in the order of `bills`, and you start with no money. Return `true` if you can give everyone the right change.",
  "For a 20, give back a 10 and a 5 if you can, because 5s are more useful to keep; otherwise three 5s. O(n).",
  ["Which notes are worth counting?", "For a 20 there are two ways to give 15. Which is better?"],
  '''
def can_give_change(bills):
    fives = tens = 0
    for bill in bills:
        if bill == 5:
            fives += 1
        elif bill == 10:
            fives, tens = fives - 1, tens + 1
        elif tens:
            fives, tens = fives - 1, tens - 1
        else:
            fives -= 3
        if fives < 0:
            return False
    return True
''', [([5, 5, 5, 10, 20],), ([5, 5, 10, 10, 20],), ([10],), ([5, 5, 5, 20],), ([5, 5, 20],)], True)

p("hand-of-straights", "Groups in a Row", "greedy hashing", "M", 25,
  "Return `true` if all the `cards` can be split into groups of `size` cards with numbers in a row, such as 4, 5, 6.",
  "The smallest card left must start a group. Count the cards, go through them in order and take the whole run each time. O(n log n).",
  ["Where can the smallest card go?", "If a number starts three groups, the next number is needed three times."],
  '''
def can_group(cards, size):
    counts = {}
    for card in cards:
        counts[card] = counts.get(card, 0) + 1
    for card in sorted(counts):
        times = counts[card]
        if times:
            for number in range(card, card + size):
                if counts.get(number, 0) < times:
                    return False
                counts[number] -= times
    return True
''', [([1, 2, 3, 6, 2, 3, 4, 7, 8], 3), ([1, 2, 3, 4, 5], 4), ([1, 1, 2, 2], 2), ([5], 1), ([1, 3], 2)], True)

p("kth-largest-element-in-an-array", "Kth Largest Element", "greedy arrays", "M", 25,
  "Return the `k`-th largest value in `nums`, counting repeats. Try to do better than sorting everything.",
  "Keep a heap of the `k` largest values seen. When it grows past `k`, drop the smallest. What is left at the top is the answer. O(n log k).",
  ["You only need to remember `k` values at a time.", "Which of those `k` values can be thrown away first?"],
  '''
def kth_largest(nums, k):
    import heapq

    heap = []
    for value in nums:
        heapq.heappush(heap, value)
        if len(heap) > k:
            heapq.heappop(heap)
    return heap[0]
''', [([3, 2, 1, 5, 6, 4], 2), ([3, 2, 3, 1, 2, 4, 5, 5, 6], 4), ([1], 1), ([2, 2, 1], 2), ([-1, -5, -3], 3)], 5)

# Dynamic programming
p("house-robber-ii", "House Robber in a Circle", "dynamic-programming", "M", 25,
  "Houses stand in a circle, so the first and last are neighbours. You cannot take from two neighbours. Return the most you can take from `nums`.",
  "The first and last house cannot both be used, so solve the straight line twice: once without the first and once without the last. O(n).",
  ["You already know the version in a line.", "Leave out one end, then the other, and take the better result."],
  '''
def rob_circle(nums):
    def line(houses):
        before = best = 0
        for value in houses:
            before, best = best, max(best, before + value)
        return best

    return nums[0] if len(nums) == 1 else max(line(nums[1:]), line(nums[:-1]))
''', [([2, 3, 2],), ([1, 2, 3, 1],), ([5],), ([1, 2],), ([4, 1, 2, 7, 5, 3, 1],)], 3)

p("longest-common-subsequence", "Longest Common Subsequence", "dynamic-programming", "M", 30,
  "A subsequence keeps the order of letters but may skip some. Return the length of the longest one that `a` and `b` share.",
  "Compare prefixes. If the last letters match, add 1 to the answer without them; otherwise drop one letter from either side and take the better. O(a × b) time.",
  ["What do you know when the last letters are equal?", "Build a table: rows for letters of `a`, columns for letters of `b`."],
  '''
def common_length(a, b):
    row = [0] * (len(b) + 1)
    for x in a:
        previous = 0
        for j, y in enumerate(b, 1):
            above = row[j]
            row[j] = previous + 1 if x == y else max(row[j], row[j - 1])
            previous = above
    return row[-1]
''', [("abcde", "ace"), ("abc", "abc"), ("abc", "def"), ("", "a"), ("aggtab", "gxtxayb")], 3)

p("unique-paths", "Unique Paths", "dynamic-programming", "M", 20,
  "A robot starts at the top left of a grid with `rows` rows and `columns` columns, and moves only right or down. Return the number of ways to reach the bottom right.",
  "The ways into a cell are the ways into the cell above plus the cell on the left. One row of memory is enough. O(rows × columns).",
  ["From which two cells can you enter a cell?", "There is one way to reach any cell on the top or left edge."],
  '''
def count_paths(rows, columns):
    ways = [1] * columns
    for _ in range(rows - 1):
        for c in range(1, columns):
            ways[c] += ways[c - 1]
    return ways[-1]
''', [(3, 7), (3, 2), (1, 1), (1, 9), (10, 10)], 28)

p("minimum-path-sum", "Minimum Path Sum", "dynamic-programming", "M", 20,
  "Move from the top left to the bottom right of `grid`, only right or down. Return the smallest total of the numbers you pass, including both ends.",
  "The cheapest way into a cell is its own number plus the cheaper of the cells above and on the left. O(rows × columns).",
  ["Always taking the smaller next cell can fail. Can you find a case?", "Work out the cheapest cost to reach every cell in turn."],
  '''
def cheapest_path(grid):
    best = [float("inf")] * len(grid[0])
    best[0] = 0
    for row in grid:
        best[0] += row[0]
        for c in range(1, len(row)):
            best[c] = min(best[c], best[c - 1]) + row[c]
    return best[-1]
''', [([[1, 3, 1], [1, 5, 1], [4, 2, 1]],), ([[1, 2, 3], [4, 5, 6]],), ([[5]],), ([[1, 2], [1, 1]],)], 7)

p("word-break", "Word Break", "dynamic-programming hashing", "M", 25,
  "Return `true` if `s` can be cut into words that are all in `words`. A word can be used more than once.",
  "Mark each position you can reach. A position is reachable if a word ends there and starts at a reachable position. O(n × longest word).",
  ["Taking the longest word first can fail.", "Can the first `i` letters be cut into words? Answer this for every `i`."],
  '''
def can_break(s, words):
    known = set(words)
    longest = max(map(len, known), default=0)
    reach = [True] + [False] * len(s)
    for end in range(1, len(s) + 1):
        for start in range(max(0, end - longest), end):
            if reach[start] and s[start:end] in known:
                reach[end] = True
                break
    return reach[-1]
''', [("leetcode", ["leet", "code"]), ("applepenapple", ["apple", "pen"]), ("catsandog", ["cats", "dog", "sand", "and", "cat"]), ("aaaa", ["aa"]), ("a", ["b"])], True)

p("decode-ways", "Decode Ways", "dynamic-programming", "M", 25,
  "Letters were turned into numbers: A is 1, B is 2, up to Z, which is 26. Return how many ways the digits `s` can be read back as letters. No letter starts with 0, so `06` cannot be read.",
  "The ways for the first i digits are the ways ending in a one-digit letter plus the ways ending in a two-digit letter. Only two earlier results are needed. O(n) time, O(1) space.",
  ["The last letter uses one digit or two.", "Which one-digit and two-digit numbers are letters?"],
  '''
def count_readings(s):
    before, ways = 0, 1
    for i, digit in enumerate(s):
        total = 0
        if digit != "0":
            total += ways
        if i and 10 <= int(s[i - 1:i + 1]) <= 26:
            total += before
        before, ways = ways, total
    return ways
''', [("226",), ("12",), ("06",), ("10",), ("2101",), ("111111",)], 3)

p("target-sum", "Target Sum", "dynamic-programming", "M", 30,
  "Put a + or a - in front of every number in `nums`. Return how many ways give exactly `target`.",
  "Keep a map from each total to the number of ways to reach it. Each number moves every total up and down. O(n × different totals).",
  ["Trying everything is 2^n. How many different totals can there be?", "Many choices give the same total. Count them together."],
  '''
def count_signs(nums, target):
    ways = {0: 1}
    for value in nums:
        following = {}
        for total, count in ways.items():
            for new in (total + value, total - value):
                following[new] = following.get(new, 0) + count
        ways = following
    return ways.get(target, 0)
''', [([1, 1, 1, 1, 1], 3), ([1], 1), ([1], 2), ([0, 0], 0), ([2, 3, 5], 0)], 5)

p("longest-palindromic-substring", "Longest Palindromic Substring", "dynamic-programming two-pointers", "M", 30,
  "Return the longest piece of `s` that reads the same both ways. If several have that length, return the first.",
  "Every such piece has a centre: a letter, or the gap between two letters. Grow outwards from each of the 2n - 1 centres. O(n²) time, O(1) space.",
  ["Checking every piece is O(n³). What do all palindromes have?", "Do not forget pieces of even length, whose centre is between two letters."],
  '''
def longest_palindrome(s):
    best = ""
    for centre in range(len(s)):
        for left, right in ((centre, centre), (centre, centre + 1)):
            while left >= 0 and right < len(s) and s[left] == s[right]:
                left, right = left - 1, right + 1
            if right - left - 1 > len(best):
                best = s[left + 1:right]
    return best
''', [("babad",), ("cbbd",), ("a",), ("",), ("forgeeksskeegfor",), ("abc",)], "bab")

p("palindromic-substrings", "Count Palindromic Substrings", "dynamic-programming two-pointers", "M", 25,
  "Return how many pieces of `s` read the same both ways. Pieces in different places count separately, and a single letter counts.",
  "Grow outwards from each letter and each gap. Every step that still matches is one more. O(n²) time.",
  ["Use the same centres as for the longest one.", "How many palindromes share one centre?"],
  '''
def count_palindromes(s):
    count = 0
    for centre in range(len(s)):
        for left, right in ((centre, centre), (centre, centre + 1)):
            while left >= 0 and right < len(s) and s[left] == s[right]:
                count += 1
                left, right = left - 1, right + 1
    return count
''', [("abc",), ("aaa",), ("",), ("abba",)], 3)

p("best-time-to-buy-and-sell-stock-with-cooldown", "Trading With a Rest Day", "dynamic-programming", "M", 30,
  "Buy and sell one share as often as you like, but after selling you must rest for a day before buying again. You hold one share at most. Return the best profit.",
  "Follow three states each day: holding a share, just sold, and free to buy. Each comes from the states of the day before. O(n) time, O(1) space.",
  ["What can your situation be at the end of a day?", "Write down how you can enter each state."],
  '''
def best_trades(prices):
    holding, sold, free = float("-inf"), 0, 0
    for price in prices:
        holding, sold, free = max(holding, free - price), holding + price, max(free, sold)
    return max(sold, free) if prices else 0
''', [([1, 2, 3, 0, 2],), ([1],), ([5, 4, 3],), ([1, 2, 4],), ([],), ([6, 1, 6, 4, 3, 0, 2],)], 3)

p("coin-change-ii", "Coin Change: Count the Ways", "dynamic-programming", "M", 25,
  "Return how many combinations of `coins` make `amount`. You have as many of each coin as you need, and the order does not matter: 1 + 2 is the same as 2 + 1.",
  "Go through the coins one at a time and add the ways that use it. Putting coins in the outer loop counts each combination once. O(coins × amount).",
  ["There is one way to make 0: take nothing.", "If the amounts were the outer loop, what would you count twice?"],
  '''
def count_ways(amount, coins):
    ways = [1] + [0] * amount
    for coin in coins:
        for total in range(coin, amount + 1):
            ways[total] += ways[total - coin]
    return ways[amount]
''', [(5, [1, 2, 5]), (3, [2]), (0, [7]), (10, [10]), (100, [1, 5, 10, 25, 50])], 4)

p("burst-balloons", "Burst Balloons", "dynamic-programming", "H", 45,
  "Bursting balloon `i` earns left × nums[i] × right, using the balloons next to it at that moment. Past either end, count 1. Return the most you can earn by bursting all of them.",
  "Decide which balloon is burst last between two walls. Then the two sides do not affect each other. best(left, right) tries each last balloon. O(n³).",
  ["Choosing the first balloon changes the neighbours of everything else.", "Choose the last one instead. What are its neighbours then?"],
  '''
def most_coins(nums):
    values = [1, *nums, 1]
    size = len(values)
    best = [[0] * size for _ in range(size)]
    for width in range(2, size):
        for left in range(size - width):
            right = left + width
            for last in range(left + 1, right):
                earned = values[left] * values[last] * values[right]
                total = best[left][last] + earned + best[last][right]
                best[left][right] = max(best[left][right], total)
    return best[0][-1]
''', [([3, 1, 5, 8],), ([1, 5],), ([7],), ([],), ([2, 2, 2],)], 167)

p("maximal-square", "Maximal Square", "dynamic-programming arrays", "M", 25,
  "`grid` holds 0s and 1s. Return the area of the largest square made only of 1s.",
  "For each 1, the largest square ending there is 1 plus the smallest of the squares ending above, on the left and diagonally. Square the best side. O(cells).",
  ["Treat each cell as the bottom right corner of a square.", "Which three neighbours limit how large it can be?"],
  '''
def largest_square(grid):
    side = 0
    row = [0] * (len(grid[0]) + 1)
    for line in grid:
        corner = 0
        for c, cell in enumerate(line, 1):
            above = row[c]
            row[c] = 1 + min(corner, above, row[c - 1]) if cell else 0
            corner = above
            side = max(side, row[c])
    return side * side
''', [([[1, 0, 1, 0, 0], [1, 0, 1, 1, 1], [1, 1, 1, 1, 1], [1, 0, 0, 1, 0]],), ([[0, 1], [1, 0]],), ([[0]],), ([[1, 1], [1, 1]],), ([[1, 1, 1], [1, 1, 1], [1, 1, 0]],)], 4)
