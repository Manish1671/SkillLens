"""Sheet problems that can be solved here: arrays, hashing, two pointers, windows, prefix sums."""

# ruff: noqa: E501

from app.seed.reference import problem as p

p("rotate-array", "Rotate Array", "arrays", "M", 20,
  "Move every value in `nums` to the right by `k` places. Values that fall off the end come back at the start. Return the rotated list. `k` can be larger than the list.",
  "Rotating by the length changes nothing, so use `k % n`. Reversing the whole list, then each of the two parts, does it in place. O(n) time, O(1) extra space.",
  ["What happens when `k` equals the length of the list?", "Reverse everything, then reverse the first `k` values and the rest."],
  '''
def rotate(nums, k):
    def reverse(left, right):
        while left < right:
            nums[left], nums[right] = nums[right], nums[left]
            left, right = left + 1, right - 1

    k %= len(nums)
    reverse(0, len(nums) - 1)
    reverse(0, k - 1)
    reverse(k, len(nums) - 1)
    return nums
''', [([1, 2, 3, 4, 5, 6, 7], 3), ([-1, -100, 3, 99], 2), ([1, 2], 5), ([9], 4)], [5, 6, 7, 1, 2, 3, 4])

p("sort-colors", "Sort Colors", "arrays two-pointers", "M", 25,
  "`nums` holds only 0, 1 and 2. Sort it in one pass without a library sort, and return it.",
  "Keep three zones: 0s on the left, 2s on the right, and the unknown part between. Swap a 0 to the left zone and a 2 to the right zone. After swapping a 2, look at the same index again. O(n) time, O(1) space.",
  ["Two pointers can mark where the next 0 and the next 2 belong.", "After you swap with the right end, the value that arrives has not been checked yet."],
  '''
def sort_colors(nums):
    low, i, high = 0, 0, len(nums) - 1
    while i <= high:
        if nums[i] == 0:
            nums[low], nums[i] = nums[i], nums[low]
            low, i = low + 1, i + 1
        elif nums[i] == 2:
            nums[high], nums[i] = nums[i], nums[high]
            high -= 1
        else:
            i += 1
    return nums
''', [([2, 0, 2, 1, 1, 0],), ([2, 0, 1],), ([0],), ([1, 1, 0, 0],), ([2, 2, 2, 0],)], [0, 0, 1, 1, 2, 2])

p("next-permutation", "Next Permutation", "arrays", "M", 30,
  "Think of `nums` as one arrangement of its values, with all arrangements listed in dictionary order. Return the arrangement that comes next. If `nums` is the last one, return the first.",
  "From the right, find the first value smaller than its neighbour. Swap it with the smallest larger value to its right, then reverse everything after it. O(n) time, O(1) space.",
  ["A part that only falls, such as 5 4 3, is already its last arrangement.", "Change the position just before that falling part."],
  '''
def next_permutation(nums):
    i = len(nums) - 2
    while i >= 0 and nums[i] >= nums[i + 1]:
        i -= 1
    if i >= 0:
        j = len(nums) - 1
        while nums[j] <= nums[i]:
            j -= 1
        nums[i], nums[j] = nums[j], nums[i]
    nums[i + 1:] = reversed(nums[i + 1:])
    return nums
''', [([1, 2, 3],), ([3, 2, 1],), ([1, 1, 5],), ([1, 3, 2],), ([2, 3, 1],)], [1, 3, 2])

p("merge-sorted-array", "Merge Sorted Array", "arrays two-pointers", "E", 20,
  "`a` and `b` are sorted. Return one sorted list with the values of both. Use the fact that they are sorted instead of sorting again.",
  "Compare the front of both lists and take the smaller one. When one list runs out, add the rest of the other. O(a + b).",
  ["Which value can come first in the answer?", "Keep one index for each list."],
  '''
def merge(a, b):
    out, i, j = [], 0, 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:
            out.append(a[i])
            i += 1
        else:
            out.append(b[j])
            j += 1
    return out + a[i:] + b[j:]
''', [([1, 2, 3], [2, 5, 6]), ([], [1]), ([4], []), ([1, 1], [1, 2]), ([5, 6], [1, 2])], [1, 2, 2, 3, 5, 6])

p("rotate-image", "Rotate Image", "arrays", "M", 25,
  "Turn a square `matrix` a quarter turn clockwise and return it. Try to do it without a second matrix.",
  "Swap each value with the one across the main diagonal, then reverse every row. O(n²) time, O(1) extra space.",
  ["Where does the first row end up?", "Turning is the same as flipping over the diagonal, then left to right."],
  '''
def rotate_image(matrix):
    n = len(matrix)
    for r in range(n):
        for c in range(r + 1, n):
            matrix[r][c], matrix[c][r] = matrix[c][r], matrix[r][c]
    for row in matrix:
        row.reverse()
    return matrix
''', [([[1, 2, 3], [4, 5, 6], [7, 8, 9]],), ([[1, 2], [3, 4]],), ([[5]],)], [[7, 4, 1], [8, 5, 2], [9, 6, 3]])

p("set-matrix-zeroes", "Set Matrix Zeroes", "arrays hashing", "M", 25,
  "Wherever `matrix` holds a 0, its whole row and whole column must become 0. Return the result. Zeros you add must not spread further.",
  "First note every row and column that holds a 0, then clear them in a second pass. O(rows × columns) time. The first row and column can hold the notes if extra space is not allowed.",
  ["Changing cells while you read them mixes old zeros with new ones.", "Do it in two passes: look, then change."],
  '''
def set_zeroes(matrix):
    rows = {r for r, row in enumerate(matrix) if 0 in row}
    columns = {c for row in matrix for c, value in enumerate(row) if value == 0}
    for r, row in enumerate(matrix):
        for c in range(len(row)):
            if r in rows or c in columns:
                row[c] = 0
    return matrix
''', [([[1, 1, 1], [1, 0, 1], [1, 1, 1]],), ([[0, 1, 2, 0], [3, 4, 5, 2], [1, 3, 1, 5]],), ([[1, 2]],)], [[1, 0, 1], [0, 0, 0], [1, 0, 1]])

p("maximum-product-subarray", "Maximum Product Subarray", "arrays dynamic-programming", "M", 25,
  "Return the largest product you can get by multiplying a run of neighbouring values in `nums`. The run must hold at least one value.",
  "A negative number turns the smallest product into the largest, so carry both the best and the worst product ending at each place. O(n) time, O(1) space.",
  ["What does multiplying by a negative number do to the smallest product so far?", "Track two running values, the highest and the lowest."],
  '''
def max_product(nums):
    best = high = low = nums[0]
    for value in nums[1:]:
        options = (value, high * value, low * value)
        high, low = max(options), min(options)
        best = max(best, high)
    return best
''', [([2, 3, -2, 4],), ([-2, 0, -1],), ([-2, 3, -4],), ([-3],), ([2, -5, -2, -4, 3],)], 6)

p("find-the-duplicate-number", "Find the Duplicate Number", "arrays two-pointers", "M", 30,
  "`nums` has `n + 1` values, each from 1 to `n`. Exactly one value repeats, maybe more than twice. Return it. Try it without changing the list or using extra memory.",
  "Read each value as a link to an index. The repeat means two links reach the same place, so there is a cycle, and its entrance is the answer. Find it with a slow and a fast pointer. O(n) time, O(1) space.",
  ["A set solves it with extra memory. How could you avoid the set?", "Follow `nums[0]`, then `nums[nums[0]]`, and so on. Why must you end up in a loop?"],
  '''
def find_duplicate(nums):
    slow = fast = nums[0]
    while True:
        slow, fast = nums[slow], nums[nums[fast]]
        if slow == fast:
            break
    slow = nums[0]
    while slow != fast:
        slow, fast = nums[slow], nums[fast]
    return slow
''', [([1, 3, 4, 2, 2],), ([3, 1, 3, 4, 2],), ([3, 3, 3, 3, 3],), ([1, 1],)], 2)

p("first-missing-positive", "First Missing Positive", "arrays", "H", 35,
  "Return the smallest whole number above 0 that is not in `nums`. Aim for O(n) time and no extra list.",
  "The answer is between 1 and n + 1. Put each value v from 1 to n at index v - 1 by swapping, then find the first index that holds the wrong value. Each swap settles one value, so it stays O(n).",
  ["With `n` values, how large can the answer be?", "Give each value from 1 to `n` its own seat: value 1 at index 0, and so on."],
  '''
def first_missing(nums):
    n = len(nums)
    for i in range(n):
        while 1 <= nums[i] <= n and nums[nums[i] - 1] != nums[i]:
            seat = nums[i] - 1
            nums[seat], nums[i] = nums[i], nums[seat]
    for i, value in enumerate(nums):
        if value != i + 1:
            return i + 1
    return n + 1
''', [([1, 2, 0],), ([3, 4, -1, 1],), ([7, 8, 9],), ([1],), ([1, 1],)], 3)

p("pascals-triangle", "Pascal's Triangle", "arrays", "E", 15,
  "Return the first `rows` rows of Pascal's triangle. Each row starts and ends with 1, and every other number is the sum of the two above it.",
  "Build each row from the one before. O(rows²) time.",
  ["Write the first four rows by hand.", "The middle of a row is the sums of neighbours in the previous row."],
  '''
def triangle(rows):
    out = []
    for size in range(1, rows + 1):
        row = [1] * size
        for i in range(1, size - 1):
            row[i] = out[-1][i - 1] + out[-1][i]
        out.append(row)
    return out
''', [(5,), (1,), (2,), (7,)], [[1], [1, 1], [1, 2, 1], [1, 3, 3, 1], [1, 4, 6, 4, 1]])

# Hashing
p("valid-anagram", "Valid Anagram", "hashing", "E", 10,
  "Return `true` if `t` uses exactly the same letters as `s`, each the same number of times.",
  "Count the letters of both and compare the counts. O(n) time.",
  ["Sorting both works. Can you avoid sorting?", "Add one for each letter in `s` and take one away for each in `t`."],
  '''
def is_anagram(s, t):
    counts = {}
    for char in s:
        counts[char] = counts.get(char, 0) + 1
    for char in t:
        if not counts.get(char):
            return False
        counts[char] -= 1
    return len(s) == len(t)
''', [("anagram", "nagaram"), ("rat", "car"), ("a", "ab"), ("", ""), ("aacc", "ccac")], True)

p("top-k-frequent-elements", "Top K Frequent Elements", "hashing arrays", "M", 25,
  "Return the `k` values that appear most often in `nums`, in any order. The answer is always unique.",
  "Count each value, then group values by their count. Counts never exceed n, so walk the groups from the highest count down. O(n) time.",
  ["Start with a table of counts.", "A value can appear at most `n` times. Can the count be used as an index?"],
  '''
def top_k(nums, k):
    counts = {}
    for value in nums:
        counts[value] = counts.get(value, 0) + 1
    groups = [[] for _ in range(len(nums) + 1)]
    for value, count in counts.items():
        groups[count].append(value)
    out = []
    for group in reversed(groups):
        out += group
        if len(out) >= k:
            return out[:k]
''', [([1, 1, 1, 2, 2, 3], 2), ([1], 1), ([4, 4, 5, 5, 6, 4], 1), ([3, 0, 1, 0], 1), ([-1, -1, 2, 2, 3], 2)], [1, 2], compare="sets")

p("ransom-note", "Ransom Note", "hashing", "E", 10,
  "You cut letters out of `magazine` to write `note`. Each letter can be used once. Return `true` if you can write the note.",
  "Count the magazine's letters, then spend them on the note. O(n) time.",
  ["What does each letter of the note cost you?", "Stop as soon as a letter runs out."],
  '''
def can_write(note, magazine):
    left = {}
    for char in magazine:
        left[char] = left.get(char, 0) + 1
    for char in note:
        if not left.get(char):
            return False
        left[char] -= 1
    return True
''', [("aa", "aab"), ("a", "b"), ("aa", "ab"), ("", "x"), ("hello", "olleh")], True)

p("isomorphic-strings", "Isomorphic Strings", "hashing", "E", 15,
  "`s` and `t` have the same length. Return `true` if you can turn `s` into `t` by swapping each letter for a fixed letter. Two different letters may not become the same letter.",
  "Keep two maps, one for each direction, and fail when a pair disagrees with either. O(n) time.",
  ["Is a map from `s` to `t` enough? Try `ab` and `cc`.", "Check the mapping in both directions."],
  '''
def is_isomorphic(s, t):
    forward, back = {}, {}
    for a, b in zip(s, t):
        if forward.setdefault(a, b) != b or back.setdefault(b, a) != a:
            return False
    return True
''', [("egg", "add"), ("foo", "bar"), ("paper", "title"), ("ab", "cc"), ("", "")], True)

p("happy-number", "Happy Number", "hashing", "E", 15,
  "Replace `n` by the sum of the squares of its digits, again and again. Return `true` if you reach 1, and `false` if it goes round in circles.",
  "Remember every number you have seen. Reaching 1 is a yes; seeing a number twice is a no. The sums stay small, so it ends quickly.",
  ["What tells you that you are going round in circles?", "A set of past values is enough."],
  '''
def is_happy(n):
    seen = set()
    while n != 1 and n not in seen:
        seen.add(n)
        n = sum(int(digit) ** 2 for digit in str(n))
    return n == 1
''', [(19,), (2,), (1,), (7,), (4,)], True)

p("valid-sudoku", "Valid Sudoku", "hashing arrays", "M", 25,
  "`board` is a 9 × 9 sudoku given as nine strings, with `.` for an empty cell. Return `true` if no digit repeats in any row, column or 3 × 3 box. It does not have to be solvable.",
  "Put a mark for each digit in its row, its column and its box. A repeated mark means it is not valid. Box number is `(r // 3, c // 3)`.",
  ["Check three rules in one pass.", "Which box does row `r`, column `c` belong to?"],
  '''
def is_valid_sudoku(board):
    seen = set()
    for r in range(9):
        for c in range(9):
            digit = board[r][c]
            if digit == ".":
                continue
            marks = {("row", r, digit), ("column", c, digit), ("box", r // 3, c // 3, digit)}
            if marks & seen:
                return False
            seen |= marks
    return True
''', [(["53..7....", "6..195...", ".98....6.", "8...6...3", "4..8.3..1", "7...2...6", ".6....28.", "...419..5", "....8..79"],),
      (["83..7....", "6..195...", ".98....6.", "8...6...3", "4..8.3..1", "7...2...6", ".6....28.", "...419..5", "....8..79"],),
      (["11.......", ".........", ".........", ".........", ".........", ".........", ".........", ".........", "........."],),
      (["1........", ".1.......", ".........", ".........", ".........", ".........", ".........", ".........", "........."],)], True)

p("insert-delete-getrandom-o1", "Insert and Delete in O(1)", "hashing arrays", "M", 30,
  "Keep a set of numbers in a plain list so that one could pick a random member instantly. Each entry of `ops` is `[1, x]` to insert or `[2, x]` to delete. For each, return 1 if the set changed and 0 if it did not. Both must run in O(1).",
  "Keep the members in a list and a map from each value to its index. To delete, move the last value into the gap and shorten the list, so nothing shifts.",
  ["Deleting from the middle of a list is slow. Deleting from the end is not.", "A map from value to index tells you where the gap is."],
  '''
def run_set(ops):
    members, place, out = [], {}, []
    for kind, value in ops:
        if kind == 1 and value not in place:
            place[value] = len(members)
            members.append(value)
            out.append(1)
        elif kind == 2 and value in place:
            gap, last = place.pop(value), members.pop()
            if last != value:
                members[gap] = last
                place[last] = gap
            out.append(1)
        else:
            out.append(0)
    return out
''', [([[1, 1], [2, 2], [1, 2], [2, 1], [1, 2]],), ([[1, 5], [1, 5], [2, 5], [2, 5]],), ([[1, 1], [1, 2], [1, 3], [2, 1], [2, 3], [2, 2], [1, 1]],)], [1, 0, 1, 1, 0])

p("word-pattern", "Word Pattern", "hashing", "E", 15,
  "Return `true` if the words of `text` follow `pattern`: the same letter always stands for the same word, and different letters for different words.",
  "Split the text and check that the counts match, then keep a map in each direction. O(n) time.",
  ["`abba` matches `dog cat cat dog`.", "Two letters must not share a word, so check both directions."],
  '''
def follows(pattern, text):
    words = text.split()
    if len(words) != len(pattern):
        return False
    word_of, letter_of = {}, {}
    for letter, word in zip(pattern, words):
        if word_of.setdefault(letter, word) != word or letter_of.setdefault(word, letter) != letter:
            return False
    return True
''', [("abba", "dog cat cat dog"), ("abba", "dog cat cat fish"), ("aaaa", "dog cat cat dog"), ("abba", "dog dog dog dog"), ("abc", "one two")], True)

p("lru-cache", "LRU Cache", "hashing linked-lists", "M", 40,
  "A cache holds at most `capacity` keys. When it is full, a new key pushes out the one used least recently. Each entry of `ops` is `[1, key, value]` to store or `[2, key]` to read. Reading and storing both count as use. Return the result of every read, with -1 for a missing key. Aim for O(1) each.",
  "Use a hash map for lookup and a doubly linked list for order: most recent at one end, least recent at the other. Python's dictionary keeps insertion order, so removing and re-adding a key moves it to the end.",
  ["You need fast lookup and a fast way to move a key to the front.", "A hash map that points into a doubly linked list gives you both."],
  '''
def lru(capacity, ops):
    cache, out = {}, []
    for op in ops:
        key = op[1]
        if op[0] == 2:
            if key in cache:
                cache[key] = cache.pop(key)
            out.append(cache.get(key, -1))
        else:
            cache.pop(key, None)
            cache[key] = op[2]
            if len(cache) > capacity:
                del cache[next(iter(cache))]
    return out
''', [(2, [[1, 1, 1], [1, 2, 2], [2, 1], [1, 3, 3], [2, 2], [1, 4, 4], [2, 1], [2, 3], [2, 4]]), (1, [[1, 2, 1], [2, 2], [1, 3, 2], [2, 2], [2, 3]]), (2, [[1, 1, 1], [1, 2, 2], [1, 1, 10], [1, 3, 3], [2, 1], [2, 2]])], [1, -1, -1, 3, 4])

# Two pointers
p("container-with-most-water", "Container With Most Water", "two-pointers", "M", 25,
  "Lines of the given `heights` stand one step apart. Choose two that, with the ground, hold the most water. Return that amount: the distance between them times the shorter height.",
  "Start with the widest pair. Moving the taller line can never help, so always move the shorter one inwards. O(n) time.",
  ["Which of the two lines limits the water?", "Start at both ends. Which one is worth moving?"],
  '''
def max_water(heights):
    left, right, best = 0, len(heights) - 1, 0
    while left < right:
        best = max(best, (right - left) * min(heights[left], heights[right]))
        if heights[left] < heights[right]:
            left += 1
        else:
            right -= 1
    return best
''', [([1, 8, 6, 2, 5, 4, 8, 3, 7],), ([1, 1],), ([4, 3, 2, 1, 4],), ([1, 2, 1],), ([2, 3, 10, 5, 7, 8, 9],)], 49)

p("remove-duplicates-from-sorted-array", "Remove Duplicates from Sorted Array", "two-pointers arrays", "E", 15,
  "`nums` is sorted. Return it with each value kept once. Do it in place with a write position rather than a second list.",
  "One pointer reads and one marks where to write. Write a value only when it differs from the last one written. O(n) time, O(1) space.",
  ["In a sorted list, where are the copies of a value?", "Keep a `write` index that only moves when you see something new."],
  '''
def unique(nums):
    write = 0
    for value in nums:
        if write == 0 or value != nums[write - 1]:
            nums[write] = value
            write += 1
    return nums[:write]
''', [([1, 1, 2],), ([0, 0, 1, 1, 1, 2, 2, 3, 3, 4],), ([],), ([5],), ([-1, -1, -1],)], [1, 2])

p("4sum", "Four Sum", "two-pointers", "M", 35,
  "Return every different set of four values in `nums` that adds up to `target`. The order of the sets, and of the values inside them, does not matter.",
  "Sort, fix two values with loops, then close in on the other two with pointers from both ends. Skip equal neighbours at each level so no set repeats. O(n³) time.",
  ["If you can solve three values with one loop and two pointers, what does four need?", "Skip repeated values at every level."],
  '''
def four_sum(nums, target):
    nums.sort()
    out, n = [], len(nums)
    for i in range(n - 3):
        if i and nums[i] == nums[i - 1]:
            continue
        for j in range(i + 1, n - 2):
            if j > i + 1 and nums[j] == nums[j - 1]:
                continue
            left, right = j + 1, n - 1
            while left < right:
                total = nums[i] + nums[j] + nums[left] + nums[right]
                if total < target:
                    left += 1
                elif total > target:
                    right -= 1
                else:
                    out.append([nums[i], nums[j], nums[left], nums[right]])
                    left += 1
                    while left < right and nums[left] == nums[left - 1]:
                        left += 1
    return out
''', [([1, 0, -1, 0, -2, 2], 0), ([2, 2, 2, 2, 2], 8), ([1, 2, 3], 6), ([-3, -1, 0, 2, 4, 5], 2)], [[-2, -1, 1, 2], [-2, 0, 0, 2], [-1, 0, 0, 1]], compare="sets")

p("squares-of-a-sorted-array", "Squares of a Sorted Array", "two-pointers arrays", "E", 15,
  "`nums` is sorted and may hold negative numbers. Return the squares of its values, sorted from smallest to largest, in O(n).",
  "The largest square is at one of the two ends. Take the larger, fill the answer from the back, and move that pointer in. O(n) time.",
  ["Where can the largest square be?", "Fill the answer from the end."],
  '''
def sorted_squares(nums):
    left, right = 0, len(nums) - 1
    out = [0] * len(nums)
    for place in range(len(nums) - 1, -1, -1):
        if abs(nums[left]) > abs(nums[right]):
            out[place] = nums[left] ** 2
            left += 1
        else:
            out[place] = nums[right] ** 2
            right -= 1
    return out
''', [([-4, -1, 0, 3, 10],), ([-7, -3, 2, 3, 11],), ([-2, -1],), ([5],)], [0, 1, 9, 16, 100])

p("is-subsequence", "Is Subsequence", "two-pointers", "E", 10,
  "Return `true` if you can get `s` from `t` by deleting some letters of `t` and keeping the rest in order.",
  "Walk through `t` once and move forward in `s` each time the letters match. O(length of t).",
  ["Take the earliest match every time. Can that ever hurt?", "One pointer in each string."],
  '''
def is_subsequence(s, t):
    i = 0
    for char in t:
        if i < len(s) and s[i] == char:
            i += 1
    return i == len(s)
''', [("abc", "ahbgdc"), ("axc", "ahbgdc"), ("", "abc"), ("b", ""), ("aaa", "aa")], True)

# Sliding window
p("longest-repeating-character-replacement", "Longest Run After Replacements", "sliding-window hashing", "M", 30,
  "You may change at most `k` letters of `s`. Return the length of the longest run of one repeated letter you can make.",
  "In a window, keep the most common letter and change the rest. Grow the window, and shrink it when more than `k` letters would need changing. O(n) time.",
  ["In a window of length 7 whose most common letter appears 5 times, how many changes do you need?", "Changes needed = window length - highest count."],
  '''
def longest_after_changes(s, k):
    counts, left, most, best = {}, 0, 0, 0
    for right, char in enumerate(s):
        counts[char] = counts.get(char, 0) + 1
        most = max(most, counts[char])
        while right - left + 1 - most > k:
            counts[s[left]] -= 1
            left += 1
        best = max(best, right - left + 1)
    return best
''', [("ABAB", 2), ("AABABBA", 1), ("AAAA", 0), ("ABCDE", 1), ("", 2)], 4)

p("permutation-in-string", "Permutation in String", "sliding-window hashing", "M", 25,
  "Return `true` if some piece of `text` is a rearrangement of `word`.",
  "Slide a window as long as `word` over `text` and compare letter counts, updating the count by one letter in and one out. O(n) time.",
  ["How long must the piece be?", "Keep the count of the window instead of recounting it."],
  '''
def contains_shuffle(word, text):
    size, need, have = len(word), {}, {}
    for char in word:
        need[char] = need.get(char, 0) + 1
    for i, char in enumerate(text):
        have[char] = have.get(char, 0) + 1
        if i >= size:
            old = text[i - size]
            have[old] -= 1
            if not have[old]:
                del have[old]
        if have == need:
            return True
    return False
''', [("ab", "eidbaooo"), ("ab", "eidboaoo"), ("abc", "ab"), ("a", "a"), ("aab", "cabaa")], True)

p("sliding-window-maximum", "Sliding Window Maximum", "sliding-window queue", "H", 35,
  "A window of `k` values slides over `nums` one step at a time. Return the largest value in each position of the window, in O(n).",
  "Keep indexes in a queue whose values only fall. Drop smaller values from the back before adding, and drop the front when it leaves the window. The front is always the maximum. O(n) time.",
  ["When a larger value arrives, can the smaller ones before it ever be the answer again?", "Use a double-ended queue of indexes."],
  '''
def max_in_windows(nums, k):
    from collections import deque

    queue, out = deque(), []
    for i, value in enumerate(nums):
        while queue and nums[queue[-1]] <= value:
            queue.pop()
        queue.append(i)
        if queue[0] == i - k:
            queue.popleft()
        if i >= k - 1:
            out.append(nums[queue[0]])
    return out
''', [([1, 3, -1, -3, 5, 3, 6, 7], 3), ([1], 1), ([9, 8, 7], 2), ([1, 2, 3], 3), ([4, 4, 4, 1], 2)], [3, 3, 5, 5, 6, 7])

p("max-consecutive-ones-iii", "Longest Run of Ones", "sliding-window", "M", 20,
  "`bits` holds 0s and 1s. You may turn at most `k` zeros into ones. Return the length of the longest run of ones you can get.",
  "This is the longest window with at most `k` zeros. Grow it to the right and shrink from the left when it holds too many. O(n) time.",
  ["Say it another way: the longest piece with at most `k` zeros.", "Count the zeros in the window."],
  '''
def longest_ones(bits, k):
    left = zeros = best = 0
    for right, bit in enumerate(bits):
        zeros += bit == 0
        while zeros > k:
            zeros -= bits[left] == 0
            left += 1
        best = max(best, right - left + 1)
    return best
''', [([1, 1, 1, 0, 0, 0, 1, 1, 1, 1, 0], 2), ([0, 0, 1, 1, 0, 0, 1, 1, 1, 0, 1, 1, 0, 0, 0, 1, 1, 1, 1], 3), ([0, 0], 0), ([1, 1], 1)], 6)

p("fruit-into-baskets", "Fruit Into Baskets", "sliding-window hashing", "M", 20,
  "`trees[i]` is the kind of fruit on tree `i`. You have two baskets, and each holds one kind only. Start anywhere, walk right and take one fruit from every tree until you cannot. Return the most fruit you can collect.",
  "Find the longest window with at most two different values. Count the kinds and shrink from the left when there are three. O(n) time.",
  ["Forget the fruit: which piece of the list are you looking for?", "Keep a count of each kind inside the window."],
  '''
def most_fruit(trees):
    counts, left, best = {}, 0, 0
    for right, kind in enumerate(trees):
        counts[kind] = counts.get(kind, 0) + 1
        while len(counts) > 2:
            counts[trees[left]] -= 1
            if not counts[trees[left]]:
                del counts[trees[left]]
            left += 1
        best = max(best, right - left + 1)
    return best
''', [([1, 2, 1],), ([0, 1, 2, 2],), ([1, 2, 3, 2, 2],), ([3, 3, 3, 1, 2, 1, 1, 2, 3, 3, 4],), ([7],)], 3)

p("find-all-anagrams-in-a-string", "Find All Anagrams in a String", "sliding-window hashing", "M", 25,
  "Return every index in `text` where a rearrangement of `word` starts, from left to right.",
  "Slide a window of the word's length and compare letter counts at every step. O(n) time.",
  ["Every match has the same length.", "Update the window's count with one letter in and one letter out."],
  '''
def anagram_starts(text, word):
    size, need, have, out = len(word), {}, {}, []
    for char in word:
        need[char] = need.get(char, 0) + 1
    for i, char in enumerate(text):
        have[char] = have.get(char, 0) + 1
        if i >= size:
            old = text[i - size]
            have[old] -= 1
            if not have[old]:
                del have[old]
        if have == need:
            out.append(i - size + 1)
    return out
''', [("cbaebabacd", "abc"), ("abab", "ab"), ("aaaa", "b"), ("a", "ab")], [0, 6])

# Prefix sums
p("range-sum-query-immutable", "Range Sum Query", "prefix-sum", "E", 15,
  "Answer many questions about one list. For each `[left, right]` in `queries`, return the sum of `nums` from index `left` to `right`, both included. Each answer should take O(1).",
  "Store running totals once. The sum from left to right is the total up to right minus the total before left. O(n) to prepare, O(1) for each query.",
  ["Adding the numbers again for each query repeats work.", "If you know the total up to every index, what does subtracting two of them give?"],
  '''
def range_sums(nums, queries):
    totals = [0]
    for value in nums:
        totals.append(totals[-1] + value)
    return [totals[right + 1] - totals[left] for left, right in queries]
''', [([-2, 0, 3, -5, 2, -1], [[0, 2], [2, 5], [0, 5]]), ([5], [[0, 0]]), ([1, 2, 3, 4], [[1, 1], [1, 3], [0, 3]])], [1, -1, -3])

p("find-pivot-index", "Find Pivot Index", "prefix-sum", "E", 15,
  "Return the first index where the values on its left add up to the same as the values on its right. The value at the index belongs to neither side. Return -1 if there is none.",
  "Take the total once. Walk along with the left sum; the right sum is total - left - current. O(n) time, O(1) space.",
  ["An empty side adds up to 0.", "If you know the total and the left sum, you know the right sum."],
  '''
def pivot(nums):
    total, left = sum(nums), 0
    for i, value in enumerate(nums):
        if left == total - left - value:
            return i
        left += value
    return -1
''', [([1, 7, 3, 6, 5, 6],), ([1, 2, 3],), ([2, 1, -1],), ([0],), ([-1, -1, 0, 1, 1, 0],)], 3)

p("contiguous-array", "Equal Zeros and Ones", "prefix-sum hashing", "M", 25,
  "`bits` holds 0s and 1s. Return the length of the longest run of neighbours with as many 0s as 1s.",
  "Count 1 as +1 and 0 as -1. Two places with the same running total have equal zeros and ones between them, so remember where each total first appeared. O(n) time.",
  ["Turn each 0 into -1. What does a balanced piece add up to?", "Store the first index of every running total."],
  '''
def longest_balanced(bits):
    first, total, best = {0: -1}, 0, 0
    for i, bit in enumerate(bits):
        total += 1 if bit else -1
        if total in first:
            best = max(best, i - first[total])
        else:
            first[total] = i
    return best
''', [([0, 1],), ([0, 1, 0],), ([0, 1, 1, 0, 1, 1, 1, 0],), ([1, 1],), ([0, 0, 1, 0, 0, 0, 1, 1],)], 2)

p("subarray-sums-divisible-by-k", "Subarray Sums Divisible by K", "prefix-sum hashing", "M", 25,
  "Return how many runs of neighbouring values in `nums` have a sum that `k` divides exactly.",
  "Two running totals with the same remainder differ by a multiple of `k`. Count how often each remainder has appeared. Make remainders positive when values can be negative. O(n) time.",
  ["When does subtracting two totals give a multiple of `k`?", "In Java and C++, `-1 % 5` is -1. Add `k` to fix it."],
  '''
def count_divisible(nums, k):
    seen, total, count = {0: 1}, 0, 0
    for value in nums:
        total = (total + value) % k
        count += seen.get(total, 0)
        seen[total] = seen.get(total, 0) + 1
    return count
''', [([4, 5, 0, -2, -3, 1], 5), ([5], 9), ([-1, 2, 9], 2), ([3, 3, 3], 3)], 7)

p("range-sum-query-2d-immutable", "Range Sum Query 2D", "prefix-sum arrays", "M", 30,
  "For each `[r1, c1, r2, c2]` in `queries`, return the sum of the rectangle of `matrix` with those corners, both included. Each answer should take O(1).",
  "Store the sum of the rectangle from the top left to every cell. A query adds two of them and subtracts two, because the overlap is taken away twice. O(rows × columns) to prepare.",
  ["Extend running totals to two directions.", "Add the big rectangle, subtract the two strips, then put back the corner you removed twice."],
  '''
def rectangle_sums(matrix, queries):
    rows, columns = len(matrix), len(matrix[0])
    total = [[0] * (columns + 1) for _ in range(rows + 1)]
    for r in range(rows):
        for c in range(columns):
            total[r + 1][c + 1] = matrix[r][c] + total[r][c + 1] + total[r + 1][c] - total[r][c]
    return [
        total[r2 + 1][c2 + 1] - total[r1][c2 + 1] - total[r2 + 1][c1] + total[r1][c1]
        for r1, c1, r2, c2 in queries
    ]
''', [([[3, 0, 1, 4, 2], [5, 6, 3, 2, 1], [1, 2, 0, 1, 5], [4, 1, 0, 1, 7], [1, 0, 3, 0, 5]], [[2, 1, 4, 3], [1, 1, 2, 2], [1, 2, 2, 4]]), ([[7]], [[0, 0, 0, 0]]), ([[1, -1], [2, 3]], [[0, 0, 1, 1], [0, 1, 1, 1]])], [8, 11, 12])
