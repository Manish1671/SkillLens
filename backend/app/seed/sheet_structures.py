"""Sheet problems that can be solved here: linked lists, stacks, queues and trees."""

# ruff: noqa: E501

from app.seed.reference import problem as p

# Linked lists
p("linked-list-cycle", "Linked List Cycle", "linked-lists two-pointers", "E", 15,
  "A linked list is given as `next_index`: node `i` points to node `next_index[i]`, and -1 means it ends. The list starts at node 0. Return `true` if following the links goes round forever.",
  "Move one pointer a step at a time and another two steps. In a loop the fast one catches the slow one. If the fast one reaches the end, there is no loop. O(n) time, O(1) space.",
  ["Remembering visited nodes works. Can you do it without extra memory?", "Two runners on a circular track always meet if one is faster."],
  '''
def has_cycle(next_index):
    slow = fast = 0 if next_index else -1
    while fast != -1 and next_index[fast] != -1:
        slow = next_index[slow]
        fast = next_index[next_index[fast]]
        if slow == fast:
            return True
    return False
''', [([1, 2, 3, 1],), ([1, 2, -1],), ([0],), ([],), ([-1],), ([1, 0],)], True)

p("linked-list-cycle-ii", "Where the Cycle Starts", "linked-lists two-pointers", "M", 25,
  "A linked list is given as `next_index`: node `i` points to node `next_index[i]`, and -1 means it ends. The list starts at node 0. Return the first node of the loop, or -1 if there is no loop.",
  "Find a meeting point with a slow and a fast pointer. Then move one pointer from the start and one from the meeting point, a step each: they meet where the loop begins. O(n) time, O(1) space.",
  ["First find out whether there is a loop.", "The start of the list and the meeting point are the same number of steps from the loop's first node."],
  '''
def cycle_start(next_index):
    slow = fast = 0 if next_index else -1
    while fast != -1 and next_index[fast] != -1:
        slow, fast = next_index[slow], next_index[next_index[fast]]
        if slow == fast:
            slow = 0
            while slow != fast:
                slow, fast = next_index[slow], next_index[fast]
            return slow
    return -1
''', [([1, 2, 3, 1],), ([1, 0],), ([-1],), ([1, 2, 3, 4, 2],), ([],), ([1, 2, -1],)], 1)

p("reorder-list", "Reorder List", "linked-lists two-pointers", "M", 30,
  "Reorder a linked list so it reads first, last, second, second last, and so on. Move the nodes rather than copying values.",
  "Three known steps: find the middle, reverse the second half, then weave the halves together. O(n) time, O(1) space.",
  ["Reading from the end is hard in a linked list. How do you turn it round?", "Find the middle with a slow and a fast pointer."],
  '''
def reorder(head):
    if not head:
        return head
    slow = fast = head
    while fast.next and fast.next.next:
        slow, fast = slow.next, fast.next.next
    second, slow.next = slow.next, None
    turned = None
    while second:
        second.next, turned, second = turned, second, second.next
    first = head
    while turned:
        after_first, after_turned = first.next, turned.next
        first.next, turned.next = turned, after_first
        first, turned = after_first, after_turned
    return head
''', [([1, 2, 3, 4],), ([1, 2, 3, 4, 5],), ([1],), ([],), ([1, 2],)], [1, 4, 2, 3], kinds="head=list", returns="list")

p("add-two-numbers", "Add Two Numbers", "linked-lists", "M", 25,
  "Two whole numbers are stored as linked lists with the ones digit first, so 342 is `2 → 4 → 3`. Return their sum in the same form.",
  "Add digit by digit from the front, as on paper, and carry the ten. Do not forget a carry left at the end. O(n) time.",
  ["The ones digit first is exactly the order you need for adding.", "What if one list is longer, or there is a carry at the end?"],
  '''
def add_lists(a, b):
    start = tail = ListNode()
    carry = 0
    while a or b or carry:
        total = carry + (a.val if a else 0) + (b.val if b else 0)
        carry, digit = divmod(total, 10)
        tail.next = ListNode(digit)
        tail = tail.next
        a, b = a.next if a else None, b.next if b else None
    return start.next
''', [([2, 4, 3], [5, 6, 4]), ([0], [0]), ([9, 9, 9, 9], [9, 9]), ([5], [5]), ([1], [9, 9])], [7, 0, 8], kinds="a=list b=list", returns="list")

p("intersection-of-two-linked-lists", "Where Two Lists Join", "linked-lists two-pointers", "E", 20,
  "All nodes are numbered. Node `i` points to `next_index[i]`, and -1 means the end. One list starts at node `a` and another at node `b`. Return the first node they share, or -1 if they never join.",
  "Walk both. When a pointer reaches an end, send it to the start of the other list. Both then travel the same total distance, so they meet at the shared node or both reach the end. O(n) time, O(1) space.",
  ["The trouble is that the lists can have different lengths.", "Distance a + shared + b is the same as b + shared + a."],
  '''
def join_node(next_index, a, b):
    x, y = a, b
    while x != y:
        x = b if x == -1 else next_index[x]
        y = a if y == -1 else next_index[y]
    return x
''', [([1, 4, 3, 4, 5, -1], 0, 2), ([1, -1, 3, -1], 0, 2), ([1, 2, -1], 0, 2), ([-1], 0, 0), ([3, 2, 3, 4, -1], 0, 1)], 4)

p("palindrome-linked-list", "Palindrome Linked List", "linked-lists two-pointers", "E", 20,
  "Return `true` if the list reads the same from both ends. Aim for O(1) extra space.",
  "Find the middle, reverse the second half, and compare the halves one node at a time. O(n) time, O(1) space.",
  ["Copying the values to an array is easy. How would you avoid the copy?", "You already know how to reverse a list and how to find its middle."],
  '''
def is_palindrome_list(head):
    slow = fast = head
    while fast and fast.next:
        slow, fast = slow.next, fast.next.next
    turned = None
    while slow:
        slow.next, turned, slow = turned, slow, slow.next
    while turned:
        if turned.val != head.val:
            return False
        turned, head = turned.next, head.next
    return True
''', [([1, 2, 2, 1],), ([1, 2],), ([1],), ([1, 2, 1],), ([],), ([1, 1, 2, 1],)], True, kinds="head=list")

p("reverse-nodes-in-k-group", "Reverse Nodes in Groups", "linked-lists", "H", 40,
  "Reverse the list `k` nodes at a time and return it. If fewer than `k` nodes are left at the end, leave them as they are.",
  "Check that `k` nodes remain, reverse exactly those, then join the end of the group to the result of the rest. O(n) time.",
  ["Count ahead before you change anything.", "After reversing, the group's old first node is its last. What should it point to?"],
  '''
def reverse_groups(head, k):
    start = before = ListNode(0, head)
    while True:
        end = before
        for _ in range(k):
            end = end.next
            if not end:
                return start.next
        first, after = before.next, end.next
        turned, node = after, first
        while node is not after:
            node.next, turned, node = turned, node, node.next
        before.next, before = turned, first
''', [([1, 2, 3, 4, 5], 2), ([1, 2, 3, 4, 5], 3), ([1, 2, 3, 4], 4), ([1], 1), ([1, 2], 3)], [2, 1, 4, 3, 5], kinds="head=list", returns="list")

p("merge-k-sorted-lists", "Merge K Sorted Lists", "linked-lists queue", "H", 35,
  "`lists` holds several sorted lists. Return one sorted list with all their values. Do better than joining everything and sorting.",
  "Keep the front value of each list in a heap. Take the smallest and add the next value from the same list. O(n log k) for k lists. Merging lists in pairs costs the same.",
  ["The next value is always at the front of one of the lists.", "A heap finds the smallest of `k` fronts in O(log k)."],
  '''
def merge_all(lists):
    import heapq

    heap = [(items[0], which, 0) for which, items in enumerate(lists) if items]
    heapq.heapify(heap)
    out = []
    while heap:
        value, which, place = heapq.heappop(heap)
        out.append(value)
        if place + 1 < len(lists[which]):
            heapq.heappush(heap, (lists[which][place + 1], which, place + 1))
    return out
''', [([[1, 4, 5], [1, 3, 4], [2, 6]],), ([[]],), ([[5], [], [1, 9]],), ([[1], [1], [1]],)], [1, 1, 2, 3, 4, 4, 5, 6])

# Stacks
p("min-stack", "Min Stack", "stack", "M", 25,
  "Build a stack that always knows its smallest value. Each entry of `ops` is `[1, x]` to push, `[2]` to pop, `[3]` to read the top or `[4]` to read the minimum. Return the results of the reads. All four must take O(1).",
  "Store the minimum so far beside each value. Popping a value also drops the minimum that went with it.",
  ["What was the minimum before the last push? You need it again after a pop.", "Push pairs: the value, and the smallest value up to that point."],
  '''
def min_stack(ops):
    stack, out = [], []
    for op in ops:
        if op[0] == 1:
            low = min(op[1], stack[-1][1]) if stack else op[1]
            stack.append((op[1], low))
        elif op[0] == 2:
            stack.pop()
        else:
            out.append(stack[-1][0 if op[0] == 3 else 1])
    return out
''', [([[1, -2], [1, 0], [1, -3], [4], [2], [3], [4]],), ([[1, 5], [4], [3]],), ([[1, 2], [1, 2], [2], [4]],), ([[1, 1], [1, 3], [1, 2], [4], [3], [2], [3]],)], [-3, 0, -2])

p("evaluate-reverse-polish-notation", "Reverse Polish Notation", "stack", "M", 20,
  "`tokens` is a sum written with the operator after its two numbers, so `2 1 +` means 2 + 1. Return the result. Division drops the fraction, so -7 / 2 is -3.",
  "Push numbers. At an operator, pop two, work it out and push the result. The second value popped is the left side. O(n) time.",
  ["An operator always uses the two most recent results.", "For `-` and `/`, order matters: which popped value is on the left?"],
  '''
def evaluate(tokens):
    stack = []
    for token in tokens:
        if token not in "+-*/":
            stack.append(int(token))
            continue
        right, left = stack.pop(), stack.pop()
        if token == "+":
            stack.append(left + right)
        elif token == "-":
            stack.append(left - right)
        elif token == "*":
            stack.append(left * right)
        else:
            stack.append(int(left / right))
    return stack[0]
''', [(["2", "1", "+", "3", "*"],), (["4", "13", "5", "/", "+"],), (["10", "6", "9", "3", "+", "-11", "*", "/", "*", "17", "+", "5", "+"],), (["7"],), (["-7", "2", "/"],)], 9)

p("next-greater-element-i", "Next Greater Element for Some Values", "stack hashing", "E", 20,
  "`some` is a selection from `nums`, and all values are different. For each value in `some`, return the first larger value to its right in `nums`, or -1.",
  "Solve it for all of `nums` with a stack that only falls, store the answers in a map, then look each one up. O(n) time.",
  ["Work out the answer for every value of `nums` first.", "A new large value answers every smaller one still waiting on the stack."],
  '''
def next_greater_for(some, nums):
    answer, waiting = {}, []
    for value in nums:
        while waiting and waiting[-1] < value:
            answer[waiting.pop()] = value
        waiting.append(value)
    return [answer.get(value, -1) for value in some]
''', [([4, 1, 2], [1, 3, 4, 2]), ([2, 4], [1, 2, 3, 4]), ([5], [5]), ([1, 3], [3, 1, 2])], [-1, 3, -1])

p("largest-rectangle-in-histogram", "Largest Rectangle in Histogram", "stack", "H", 40,
  "Bars of the given `heights` stand side by side, each one unit wide. Return the area of the largest rectangle that fits inside them.",
  "Keep a stack of bars whose heights only rise. A shorter bar ends every taller one on the stack, and at that moment you know how wide each can be. O(n) time.",
  ["For each bar, how far left and right can it stretch at its full height?", "When a shorter bar arrives, the taller ones before it can go no further."],
  '''
def largest_rectangle(heights):
    stack, best = [], 0
    for i, height in enumerate(heights + [0]):
        while stack and heights[stack[-1]] >= height:
            tall = heights[stack.pop()]
            left = stack[-1] if stack else -1
            best = max(best, tall * (i - left - 1))
        stack.append(i)
    return best
''', [([2, 1, 5, 6, 2, 3],), ([2, 4],), ([1, 1, 1],), ([],), ([5, 4, 3, 2, 1],), ([0, 3, 0],)], 10)

p("decode-string", "Decode String", "stack", "M", 30,
  "`3[ab]` means `ab` three times, and brackets can sit inside each other. Return the full text of `s`. For example `2[a3[b]]` is `abbbabbb`.",
  "At `[`, save the text so far and the number. At `]`, repeat the inner text and add it to what you saved. O(length of the answer).",
  ["What must you remember when a bracket opens?", "Numbers can have more than one digit."],
  '''
def decode(s):
    stack, text, number = [], "", 0
    for char in s:
        if char.isdigit():
            number = number * 10 + int(char)
        elif char == "[":
            stack.append((text, number))
            text, number = "", 0
        elif char == "]":
            before, times = stack.pop()
            text = before + text * times
        else:
            text += char
    return text
''', [("3[a]2[bc]",), ("3[a2[c]]",), ("abc",), ("10[x]",), ("2[a3[b]]z",)], "aaabcbc")

p("asteroid-collision", "Asteroid Collision", "stack", "M", 25,
  "Each number is an asteroid: its size is the absolute value, and its sign is the direction (positive moves right). All move at the same speed. When two meet, the smaller one breaks; equal ones both break. Return what is left.",
  "Keep the survivors on a stack. Only a right mover on the stack and a new left mover can meet. Let them fight until one is gone. O(n) time.",
  ["Which two directions can meet?", "A new left mover may break several asteroids before it stops."],
  '''
def collide(asteroids):
    stack = []
    for rock in asteroids:
        alive = True
        while alive and rock < 0 and stack and stack[-1] > 0:
            alive = stack[-1] < -rock
            if stack[-1] <= -rock:
                stack.pop()
        if alive:
            stack.append(rock)
    return stack
''', [([5, 10, -5],), ([8, -8],), ([10, 2, -5],), ([-2, -1, 1, 2],), ([1, 2, 3, -4],)], [5, 10])

p("online-stock-span", "Stock Span", "stack", "M", 25,
  "For each day in `prices`, count the days in a row, ending with that day, on which the price was no higher than that day's price. Return all the counts.",
  "Keep a stack of days with falling prices. Each new price swallows the smaller ones before it, along with their counts. O(n) time.",
  ["If yesterday's price is lower, you can reuse yesterday's count.", "Store the price and its count together."],
  '''
def spans(prices):
    stack, out = [], []
    for price in prices:
        span = 1
        while stack and stack[-1][0] <= price:
            span += stack.pop()[1]
        stack.append((price, span))
        out.append(span)
    return out
''', [([100, 80, 60, 70, 60, 75, 85],), ([10, 20, 30],), ([3, 2, 1],), ([5, 5, 5],)], [1, 1, 1, 2, 1, 4, 6])

p("simplify-path", "Simplify Path", "stack", "M", 20,
  "Return the shortest form of a Unix path. `.` means this folder, `..` means the folder above, and several slashes count as one. The answer starts with `/` and does not end with one, except for the root itself.",
  "Split on `/` and keep a stack of folder names. `..` removes the last name if there is one. O(n) time.",
  ["Split the path at every slash first.", "What should `/../` give at the very top?"],
  '''
def simplify(path):
    stack = []
    for part in path.split("/"):
        if part == "..":
            if stack:
                stack.pop()
        elif part and part != ".":
            stack.append(part)
    return "/" + "/".join(stack)
''', [("/home//foo/",), ("/../",), ("/a/./b/../../c/",), ("/",), ("/a/b/c/..",), ("/...",)], "/home/foo")

# Queues
p("implement-stack-using-queues", "Stack Using Queues", "queue stack", "E", 20,
  "Build a stack from queues: you may only add at the back and remove from the front. Each entry of `ops` is `[1, x]` to push, `[2]` to pop or `[3]` to read the top. Return the result of every pop and read.",
  "After adding a new value, move every older value behind it. The newest is then always at the front. Push takes O(n), and the rest O(1).",
  ["The newest value must be the first to leave.", "Take the older values from the front and add them again at the back."],
  '''
def stack_from_queue(ops):
    from collections import deque

    queue, out = deque(), []
    for op in ops:
        if op[0] == 1:
            queue.append(op[1])
            for _ in range(len(queue) - 1):
                queue.append(queue.popleft())
        else:
            out.append(queue.popleft() if op[0] == 2 else queue[0])
    return out
''', [([[1, 1], [1, 2], [3], [2], [3]],), ([[1, 5], [2]],), ([[1, 1], [1, 2], [1, 3], [2], [2], [2]],)], [2, 2, 1])

p("design-circular-queue", "Circular Queue", "queue arrays", "M", 30,
  "Build a queue in a fixed list of `size` places, reusing places that become free. Each entry of `ops` is `[1, x]` to add, `[2]` to remove, `[3]` to read the front or `[4]` to read the back. Adding and removing give 1 on success and 0 if the queue is full or empty. Reading an empty queue gives -1. Return every result.",
  "Keep the index of the front and the number of values. The back is at `(front + count - 1) % size`. Every step is O(1).",
  ["How do you tell a full queue from an empty one? Keep a count.", "The remainder `%` wraps an index back to the start."],
  '''
def circular_queue(size, ops):
    seats, front, count, out = [0] * size, 0, 0, []
    for op in ops:
        if op[0] == 1:
            ok = count < size
            if ok:
                seats[(front + count) % size] = op[1]
                count += 1
            out.append(int(ok))
        elif op[0] == 2:
            ok = count > 0
            if ok:
                front, count = (front + 1) % size, count - 1
            out.append(int(ok))
        elif count == 0:
            out.append(-1)
        else:
            out.append(seats[front] if op[0] == 3 else seats[(front + count - 1) % size])
    return out
''', [(3, [[1, 1], [1, 2], [1, 3], [1, 4], [4], [2], [1, 4], [4], [3]]), (1, [[3], [2], [1, 7], [4]]), (2, [[1, 1], [1, 2], [2], [1, 3], [3], [4]])], [1, 1, 1, 0, 3, 1, 1, 4, 2])

# Trees
p("same-tree", "Same Tree", "trees", "E", 10,
  "Return `true` if two binary trees have the same shape and the same values.",
  "Compare the two roots, then the left sides and the right sides with the same function. O(n) time.",
  ["When both are empty, the answer is yes. When only one is?", "Trust the function to answer for the two children."],
  '''
def same_tree(a, b):
    if not a or not b:
        return a is b
    return a.val == b.val and same_tree(a.left, b.left) and same_tree(a.right, b.right)
''', [([1, 2, 3], [1, 2, 3]), ([1, 2], [1, None, 2]), ([], []), ([1, 2, 1], [1, 1, 2]), ([1], [])], True, kinds="a=tree b=tree")

p("diameter-of-binary-tree", "Diameter of a Tree", "trees", "E", 20,
  "Return the number of links on the longest path between any two nodes. The path need not pass through the root.",
  "At each node, the longest path that bends there is the left depth plus the right depth. Return the depth upwards and keep the best sum. O(n) time.",
  ["For one node, how long is the longest path that bends at it?", "One function can return the depth and update the best answer."],
  '''
def diameter(root):
    best = 0

    def depth(node):
        nonlocal best
        if not node:
            return 0
        left, right = depth(node.left), depth(node.right)
        best = max(best, left + right)
        return 1 + max(left, right)

    depth(root)
    return best
''', [([1, 2, 3, 4, 5],), ([1, 2],), ([1],), ([1, 2, None, 3, 4, 5, None, None, 6],)], 3, kinds="root=tree")

p("balanced-binary-tree", "Balanced Binary Tree", "trees", "E", 15,
  "A tree is balanced when, at every node, the depths of the two sides differ by at most 1. Return `true` if the tree is balanced.",
  "Work out depths from the bottom up, and return a special value such as -1 as soon as any part is unbalanced. O(n) time.",
  ["Checking only the root is not enough.", "Let the depth function also report that it found a problem."],
  '''
def is_balanced(root):
    def depth(node):
        if not node:
            return 0
        left, right = depth(node.left), depth(node.right)
        if left < 0 or right < 0 or abs(left - right) > 1:
            return -1
        return 1 + max(left, right)

    return depth(root) >= 0
''', [([3, 9, 20, None, None, 15, 7],), ([1, 2, 2, 3, 3, None, None, 4, 4],), ([],), ([1, None, 2, None, 3],)], True, kinds="root=tree")

p("lowest-common-ancestor-of-a-binary-search-tree", "Lowest Shared Parent in a Search Tree", "trees", "M", 15,
  "In a binary search tree with different values, return the value of the lowest node that has both `p` and `q` in the part below it. A node counts as being below itself.",
  "Start at the root. If both values are smaller, go left; if both are larger, go right. Where they split is the answer. O(height) time.",
  ["Use the order of a search tree: smaller on the left, larger on the right.", "Stop when `p` and `q` go different ways."],
  '''
def shared_parent(root, p, q):
    while True:
        if p < root.val and q < root.val:
            root = root.left
        elif p > root.val and q > root.val:
            root = root.right
        else:
            return root.val
''', [([6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 8), ([6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 2, 4), ([2, 1], 2, 1), ([6, 2, 8, 0, 4, 7, 9, None, None, 3, 5], 3, 5)], 6, kinds="root=tree")

p("lowest-common-ancestor-of-a-binary-tree", "Lowest Shared Parent", "trees", "M", 25,
  "All values in the tree are different, and `p` and `q` are both in it. Return the value of the lowest node that has both below it. A node counts as being below itself. The tree is not sorted.",
  "Ask each side whether it holds `p` or `q`. If both sides say yes, this node is the answer; otherwise pass up whichever was found. O(n) time.",
  ["What do you know when one value is on the left and the other on the right?", "Return the node you found, or nothing."],
  '''
def lowest_shared(root, p, q):
    def find(node):
        if not node or node.val in (p, q):
            return node
        left, right = find(node.left), find(node.right)
        return node if left and right else left or right

    return find(root).val
''', [([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 1), ([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 5, 4), ([1, 2], 1, 2), ([3, 5, 1, 6, 2, 0, 8, None, None, 7, 4], 6, 4)], 3, kinds="root=tree")

p("kth-smallest-element-in-a-bst", "Kth Smallest in a Search Tree", "trees", "M", 20,
  "Return the `k`-th smallest value in a binary search tree, counting from 1.",
  "Visiting left, node, right gives the values in order. Stop at the k-th one. O(height + k) time.",
  ["In which order do you visit a search tree to see its values sorted?", "A stack lets you stop early."],
  '''
def kth_smallest(root, k):
    stack, node = [], root
    while True:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        k -= 1
        if k == 0:
            return node.val
        node = node.right
''', [([3, 1, 4, None, 2], 1), ([5, 3, 6, 2, 4, None, None, 1], 3), ([1], 1), ([2, 1, 3], 3)], 1, kinds="root=tree")

p("binary-tree-right-side-view", "Right Side View", "trees queue", "M", 20,
  "You look at a tree from its right side. Return the values you can see, from top to bottom.",
  "Go through the tree level by level and keep the last value of each level. O(n) time.",
  ["One node is visible on each level. Which one?", "Always going right is wrong: a longer left side can stick out below."],
  '''
def right_view(root):
    out, level = [], [root] if root else []
    while level:
        out.append(level[-1].val)
        level = [child for node in level for child in (node.left, node.right) if child]
    return out
''', [([1, 2, 3, None, 5, None, 4],), ([1, None, 3],), ([],), ([1, 2, 3, 4],)], [1, 3, 4], kinds="root=tree")

p("path-sum", "Path Sum", "trees", "E", 15,
  "Return `true` if some path from the root down to a leaf adds up to `target`. A leaf has no children.",
  "Take the node's value away from the target on the way down. At a leaf, nothing should be left. O(n) time.",
  ["Pass down what is still needed.", "Only a leaf can end the path. A node with one child is not a leaf."],
  '''
def has_path(root, target):
    if not root:
        return False
    left = target - root.val
    if not root.left and not root.right:
        return left == 0
    return has_path(root.left, left) or has_path(root.right, left)
''', [([5, 4, 8, 11, None, 13, 4, 7, 2, None, None, None, 1], 22), ([1, 2, 3], 5), ([], 0), ([1, 2], 1), ([-2, None, -3], -5)], True, kinds="root=tree")

p("construct-binary-tree-from-preorder-and-inorder-traversal", "Rebuild a Tree from Two Orders", "trees hashing", "M", 35,
  "`preorder` lists a tree's values as node, left, right. `inorder` lists them as left, node, right. All values are different. Return the tree.",
  "The first value of the preorder is the root. Its place in the inorder tells you how many values lie on its left. Do the same for each side. A map of inorder places makes it O(n).",
  ["Which value is the root?", "Once you find the root in `inorder`, everything before it belongs to the left side."],
  '''
def rebuild(preorder, inorder):
    place = {value: i for i, value in enumerate(inorder)}
    values = iter(preorder)

    def build(low, high):
        if low > high:
            return None
        node = TreeNode(next(values))
        middle = place[node.val]
        node.left = build(low, middle - 1)
        node.right = build(middle + 1, high)
        return node

    return build(0, len(inorder) - 1)
''', [([3, 9, 20, 15, 7], [9, 3, 15, 20, 7]), ([-1], [-1]), ([1, 2, 3], [3, 2, 1]), ([1, 2, 3], [1, 2, 3])], [3, 9, 20, None, None, 15, 7], returns="tree")

p("binary-tree-zigzag-level-order-traversal", "Zigzag Levels", "trees queue", "M", 20,
  "Return the values of a tree level by level. Read the first level left to right, the next right to left, and keep switching.",
  "Collect the levels as usual and reverse every second one. O(n) time.",
  ["Solve the plain level order first.", "Keep the walk the same and change only how you write a level down."],
  '''
def zigzag(root):
    out, level = [], [root] if root else []
    while level:
        values = [node.val for node in level]
        out.append(values[::-1] if len(out) % 2 else values)
        level = [child for node in level for child in (node.left, node.right) if child]
    return out
''', [([3, 9, 20, None, None, 15, 7],), ([1],), ([],), ([1, 2, 3, 4, None, None, 5],)], [[3], [20, 9], [15, 7]], kinds="root=tree")

p("binary-tree-maximum-path-sum", "Best Path in a Tree", "trees", "H", 35,
  "A path joins nodes by links and uses each node at most once. It can start and end anywhere. Values can be negative. Return the largest sum a path can have, with at least one node.",
  "At each node, the best path that bends there is the node plus the best of each side, ignoring sides below 0. Pass up only one side, because a path cannot split. O(n) time.",
  ["A side with a negative sum is better left out.", "The best path through a node uses both sides, but its parent can use only one."],
  '''
def best_path(root):
    best = root.val

    def reach(node):
        nonlocal best
        if not node:
            return 0
        left, right = max(0, reach(node.left)), max(0, reach(node.right))
        best = max(best, node.val + left + right)
        return node.val + max(left, right)

    reach(root)
    return best
''', [([1, 2, 3],), ([-10, 9, 20, None, None, 15, 7],), ([-3],), ([2, -1],), ([5, 4, 8, 11, None, 13, 4, 7, 2, None, None, None, 1],)], 6, kinds="root=tree")

p("serialize-and-deserialize-binary-tree", "Read a Tree from Text", "trees", "H", 35,
  "A tree was saved as text in the order node, left, right, with `#` for an empty place and commas between. For example `1,2,#,#,3,#,#` is a root 1 with children 2 and 3. Return the tree.",
  "Read the parts one at a time. A number makes a node and then reads its left and right sides in the same way; `#` is an empty side. O(n) time.",
  ["The marks for empty places mean one order is enough.", "Use one shared position that moves forward as each part is read."],
  '''
def read_tree(text):
    parts = iter(text.split(","))

    def build():
        part = next(parts)
        if part == "#":
            return None
        node = TreeNode(int(part))
        node.left = build()
        node.right = build()
        return node

    return build()
''', [("1,2,#,#,3,#,#",), ("#",), ("1,2,3,#,#,#,#",), ("5,#,-7,#,#",)], [1, 2, 3], returns="tree")

p("implement-trie-prefix-tree", "Prefix Tree", "trees hashing", "M", 30,
  "Store `words` in a prefix tree. Return two lists: for each entry of `searches`, whether that whole word is stored, and for each entry of `prefixes`, whether any word starts with it.",
  "Each node maps a letter to the next node and marks where a word ends. A search follows the letters; a full word must also end at a marked node. O(length) for each question.",
  ["Words that start the same way share the start of their path.", "`app` can be a prefix without being a stored word. How will you tell?"],
  '''
def prefix_tree(words, searches, prefixes):
    root = {}
    for word in words:
        node = root
        for char in word:
            node = node.setdefault(char, {})
        node["end"] = True

    def follow(text):
        node = root
        for char in text:
            if char not in node:
                return None
            node = node[char]
        return node

    found = [follow(word) for word in searches]
    return [
        [node is not None and "end" in node for node in found],
        [follow(prefix) is not None for prefix in prefixes],
    ]
''', [(["apple", "app"], ["apple", "ap", "app"], ["app", "b"]), (["tea"], ["te"], ["te", "tea", "teas"]), (["a", "ab"], ["b"], ["ab"])], [[True, False, True], [True, False]])
