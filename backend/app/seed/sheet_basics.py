"""Warm-up questions from service company tests, recursion, and the last two sheet problems."""

# ruff: noqa: E501

from app.seed.reference import problem as p

p("rotate-list", "Rotate a Linked List", "linked-lists two-pointers", "M", 25,
  "Move every node of a linked list `k` places to the right. Nodes that fall off the end come back at the front. `k` can be larger than the list.",
  "Count the nodes and join the end to the front to make a ring. Then cut the ring n - k % n steps from the old front. O(n) time.",
  ["Use `k % n`, because `n` steps change nothing.", "Which node becomes the new last one?"],
  '''
def rotate_list(head, k):
    if not head:
        return head
    size, tail = 1, head
    while tail.next:
        size, tail = size + 1, tail.next
    tail.next = head
    for _ in range(size - k % size):
        tail = tail.next
    head, tail.next = tail.next, None
    return head
''', [([1, 2, 3, 4, 5], 2), ([0, 1, 2], 4), ([], 3), ([1], 9), ([1, 2], 2)], [4, 5, 1, 2, 3], kinds="head=list", returns="list")

p("number-of-provinces", "Number of Provinces", "graphs", "M", 20,
  "`joined[i][j]` is 1 when there is a road between city `i` and city `j`. Cities you can reach from each other, directly or through others, form one province. Return the number of provinces.",
  "Start from each city not seen yet, mark everything you can reach, and count the starts. O(n²).",
  ["How many times must you start again to visit every city?", "Read row `i` to find the neighbours of city `i`."],
  '''
def provinces(joined):
    seen, count = set(), 0
    for start in range(len(joined)):
        if start in seen:
            continue
        count += 1
        stack = [start]
        while stack:
            city = stack.pop()
            if city not in seen:
                seen.add(city)
                stack += [other for other, road in enumerate(joined[city]) if road]
    return count
''', [([[1, 1, 0], [1, 1, 0], [0, 0, 1]],), ([[1, 0, 0], [0, 1, 0], [0, 0, 1]],), ([[1]],), ([[1, 0, 0, 1], [0, 1, 1, 0], [0, 1, 1, 1], [1, 0, 1, 1]],)], 2)

# Numbers
p("reverse-digits", "Reverse the Digits", "arrays", "E", 10,
  "Return the whole number `n` with its digits in reverse order. Keep a minus sign, and drop zeros that end up in front: 120 becomes 21.",
  "Take the last digit with `% 10`, add it to the answer times 10, and drop it with `// 10`. Work on the positive value and put the sign back. One step for each digit.",
  ["`n % 10` gives the last digit.", "How does `%` treat negative numbers in your language?"],
  '''
def reverse_digits(n):
    left, out = abs(n), 0
    while left:
        out = out * 10 + left % 10
        left //= 10
    return -out if n < 0 else out
''', [(123,), (-450,), (120,), (0,), (7,)], 321)

p("armstrong-number", "Armstrong Number", "arrays", "E", 10,
  "A number is an Armstrong number when raising each digit to the power of the number of digits, and adding them, gives the number again. 153 is one: 1³ + 5³ + 3³ = 153. Return `true` if `n` is one.",
  "Count the digits, then add up the powers. One step for each digit.",
  ["The power is the number of digits, not always 3.", "Keep the original number to compare with at the end."],
  '''
def is_armstrong(n):
    digits = [int(digit) for digit in str(n)]
    return sum(digit ** len(digits) for digit in digits) == n
''', [(153,), (154,), (9,), (9474,), (10,)], True)

p("greatest-common-divisor", "Greatest Common Divisor", "arrays", "E", 10,
  "Return the largest number that divides both `a` and `b` exactly. Both are positive.",
  "Euclid's method: replace the pair by (b, a % b) until the second is 0. O(log of the smaller number).",
  ["Trying every number works but is slow for large values.", "Any number that divides `a` and `b` also divides `a % b`."],
  '''
def gcd(a, b):
    while b:
        a, b = b, a % b
    return a
''', [(48, 18), (7, 5), (10, 10), (1000000, 35), (3, 9)], 6)

p("prime-factors", "Prime Factors", "arrays", "E", 15,
  "Return the prime factors of `n` from smallest to largest, repeats included. For 12 that is `[2, 2, 3]`. `n` is at least 2.",
  "Divide by each number from 2 while it fits. Stop once the divisor squared is larger than what is left; if more than 1 is left, that is a prime too. O(√n).",
  ["Divide as often as you can before you try the next number.", "Why can you stop at the square root?"],
  '''
def prime_factors(n):
    out, divisor = [], 2
    while divisor * divisor <= n:
        while n % divisor == 0:
            out.append(divisor)
            n //= divisor
        divisor += 1
    return out + [n] if n > 1 else out
''', [(12,), (13,), (2,), (100,), (999983,)], [2, 2, 3])

p("fast-power", "Fast Power", "arrays", "M", 20,
  "Return the remainder of `base` to the power `exponent` divided by `mod`, without a built-in power function. `exponent` can be as large as one billion, and `mod` is at most 30000.",
  "Square the base and halve the exponent at each step, multiplying into the answer when the exponent is odd. Take the remainder after every multiplication. O(log exponent).",
  ["How many multiplications does 3^16 need if you keep squaring?", "Take the remainder early so the numbers stay small."],
  '''
def power(base, exponent, mod):
    out, base = 1 % mod, base % mod
    while exponent:
        if exponent % 2:
            out = out * base % mod
        base = base * base % mod
        exponent //= 2
    return out
''', [(2, 10, 1000), (3, 0, 7), (7, 1000000000, 13), (5, 3, 1), (10, 9, 30000)], 24)

p("trailing-zeroes", "Zeros at the End of a Factorial", "arrays", "M", 15,
  "Return how many zeros `n!` (1 × 2 × … × n) ends with. `n` can be large, so do not work out the factorial.",
  "Every zero needs a 2 and a 5, and there are fewer 5s. Count the multiples of 5, then 25, then 125 and so on. O(log n).",
  ["What makes a number end in zero?", "25 gives two fives, not one."],
  '''
def trailing_zeroes(n):
    count = 0
    while n:
        n //= 5
        count += n
    return count
''', [(5,), (3,), (0,), (25,), (100,), (1000000,)], 1)

p("roman-to-integer", "Roman to Integer", "hashing", "E", 15,
  "Turn a Roman number into a whole number. I is 1, V 5, X 10, L 50, C 100, D 500 and M 1000. A smaller letter before a larger one is taken away: IV is 4.",
  "Add each letter's value, but take it away when the next letter is larger. O(n).",
  ["Compare each letter with the one after it.", "MCMXCIV is 1000 + 900 + 90 + 4."],
  '''
def roman_value(s):
    values = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    total = 0
    for i, letter in enumerate(s):
        value = values[letter]
        if i + 1 < len(s) and value < values[s[i + 1]]:
            total -= value
        else:
            total += value
    return total
''', [("III",), ("LVIII",), ("MCMXCIV",), ("IX",), ("CD",)], 3)

p("binary-to-decimal", "Binary to Decimal", "arrays", "E", 10,
  "`bits` is a binary number as text, such as `\"1011\"`. Return its value as a normal number without a built-in conversion.",
  "Go left to right: double the value so far and add the next bit. O(n).",
  ["What happens to a binary number when you add a digit at its end?", "`101` is 5 and `1011` is 5 × 2 + 1."],
  '''
def from_binary(bits):
    value = 0
    for bit in bits:
        value = value * 2 + (bit == "1")
    return value
''', [("1011",), ("0",), ("11111111",), ("0001",), ("100000000000000000000",)], 11)

p("count-set-bits", "Count the Ones", "arrays", "E", 10,
  "Return how many 1s the binary form of `n` has. `n` is 0 or more.",
  "`n & (n - 1)` removes the lowest 1, so count how often you can do that before reaching 0. One step for each 1.",
  ["`n % 2` tells you the last bit.", "What does `n & (n - 1)` do to 12, which is 1100?"],
  '''
def count_ones(n):
    count = 0
    while n:
        n &= n - 1
        count += 1
    return count
''', [(11,), (0,), (128,), (1023,), (1000000000,)], 3)

p("single-number", "Single Number", "arrays hashing", "E", 10,
  "Every value in `nums` appears twice except one. Return that one. Try it without extra memory.",
  "Combine all values with XOR. Equal values cancel, so only the single one is left. O(n) time, O(1) space.",
  ["A set works. What would remove the need for it?", "`x ^ x` is 0, and `x ^ 0` is `x`."],
  '''
def single(nums):
    out = 0
    for value in nums:
        out ^= value
    return out
''', [([2, 2, 1],), ([4, 1, 2, 1, 2],), ([7],), ([-1, 5, -1],)], 1)

# Strings
p("reverse-words", "Reverse the Words", "two-pointers arrays", "E", 15,
  "Return the words of `s` in reverse order, joined by one space. The input may have extra spaces; the answer must not.",
  "Split into words, reverse their order and join. By hand: read from the end and collect a word at a time. O(n).",
  ["What does your language's split do with two spaces in a row?", "Without split: walk from the end and copy one word at a time."],
  '''
def reverse_words(s):
    out, end = [], len(s)
    for i in range(len(s) - 1, -1, -1):
        if s[i] == " ":
            end = i
        elif i == 0 or s[i - 1] == " ":
            out.append(s[i:end])
    return " ".join(out)
''', [("the sky is blue",), ("  hello world  ",), ("a good   example",), ("one",), ("",)], "blue is sky the")

p("longest-common-prefix", "Longest Common Prefix", "arrays", "E", 15,
  "Return the longest start that all the `words` share, or an empty string. There is at least one word.",
  "Compare letter by letter with the first word and stop at the first difference or the end of a word. O(total letters).",
  ["The answer is never longer than the shortest word.", "Check position 0 in every word, then position 1."],
  '''
def common_prefix(words):
    for i, char in enumerate(words[0]):
        for word in words:
            if i == len(word) or word[i] != char:
                return words[0][:i]
    return words[0]
''', [(["flower", "flow", "flight"],), (["dog", "racecar", "car"],), (["same", "same"],), (["a"],), (["ab", "a"],)], "fl")

p("compress-string", "Compress a String", "two-pointers", "E", 15,
  "Replace each run of the same letter by the letter and its count, so `aaabb` becomes `a3b2`. A single letter also gets its count: `abc` becomes `a1b1c1`.",
  "Walk to the end of each run, write the letter and the length, then start the next run. O(n).",
  ["Where does a run end?", "Do not forget the last run."],
  '''
def compress(s):
    out, start = [], 0
    for i in range(1, len(s) + 1):
        if i == len(s) or s[i] != s[start]:
            out.append(s[start] + str(i - start))
            start = i
    return "".join(out)
''', [("aaabb",), ("abc",), ("",), ("zzzzzzzzzzzz",), ("aabbaa",)], "a3b2")

p("string-rotation", "Is It a Rotation?", "arrays", "E", 10,
  "Return `true` if you can get `b` by moving some letters from the front of `a` to its end. `abcde` and `cdeab` are rotations of each other.",
  "If the lengths match, `b` is a rotation exactly when it appears inside `a + a`. O(n) to O(n²), depending on the search.",
  ["Check the lengths first.", "Write `a` twice in a row. What do you see?"],
  '''
def is_rotation(a, b):
    return len(a) == len(b) and b in a + a
''', [("abcde", "cdeab"), ("abcde", "abced"), ("aa", "a"), ("", ""), ("ab", "ba")], True)

p("caesar-shift", "Caesar Shift", "arrays", "E", 15,
  "Move every lowercase letter of `s` forward by `k` places in the alphabet, going from z back to a. Leave everything else as it is. `k` is 0 or more and can be larger than 26.",
  "Turn a letter into 0 to 25, add k, take the remainder by 26 and turn it back. O(n).",
  ["Which remainder brings you from z back to a?", "Letters have number codes. Take away the code of `a`."],
  '''
def shift(s, k):
    out = []
    for char in s:
        if "a" <= char <= "z":
            char = chr((ord(char) - ord("a") + k) % 26 + ord("a"))
        out.append(char)
    return "".join(out)
''', [("xyz", 3), ("hello, world", 1), ("abc", 26), ("a b", 53), ("", 5)], "abc")

p("add-binary-strings", "Add Two Binary Numbers", "two-pointers", "E", 20,
  "`a` and `b` are binary numbers as text. Return their sum as binary text. They may be too long to turn into a normal number.",
  "Add from the right with a carry, as on paper. O(n).",
  ["Two pointers start at the last digits.", "What is left to do when both strings are finished?"],
  '''
def add_binary(a, b):
    i, j, carry, out = len(a) - 1, len(b) - 1, 0, []
    while i >= 0 or j >= 0 or carry:
        if i >= 0:
            carry += a[i] == "1"
        if j >= 0:
            carry += b[j] == "1"
        out.append(str(carry % 2))
        carry //= 2
        i, j = i - 1, j - 1
    return "".join(reversed(out))
''', [("11", "1"), ("1010", "1011"), ("0", "0"), ("1", "1111111111111111111111111111111111111111")], "100")

p("check-pangram", "Check for a Pangram", "hashing", "E", 10,
  "A pangram uses every letter from a to z at least once. Return `true` if `s` is one. Capital letters count as small ones.",
  "Collect the different letters and see whether there are 26. O(n).",
  ["What should happen to spaces and signs?", "A set removes repeats for you."],
  '''
def is_pangram(s):
    return len({char for char in s.lower() if "a" <= char <= "z"}) == 26
''', [("The quick brown fox jumps over the lazy dog",), ("Hello world",), ("",), ("abcdefghijklmnopqrstuvwxy",)], True)

# Lists and grids
p("leaders-in-array", "Leaders in an Array", "arrays", "E", 15,
  "A value is a leader when it is larger than everything to its right. The last value is always one. Return the leaders in their original order.",
  "Walk from the right and keep the largest value so far. Anything larger is a leader. O(n).",
  ["Going left to right means looking ahead again and again.", "From the right, one number is all you need to remember."],
  '''
def leaders(nums):
    out = []
    for value in reversed(nums):
        if not out or value > out[-1]:
            out.append(value)
    return out[::-1]
''', [([16, 17, 4, 3, 5, 2],), ([1, 2, 3],), ([3, 2, 1],), ([5, 5],), ([7],)], [17, 5, 2])

p("array-intersection", "Values in Both Lists", "hashing", "E", 10,
  "Return the values that appear in both `a` and `b`, each once, in any order.",
  "Put one list in a set, then keep the values of the other that are in it. O(a + b).",
  ["Looking through `b` for each value of `a` is slow.", "How do you make sure each value appears once?"],
  '''
def in_both(a, b):
    known, out = set(a), []
    for value in b:
        if value in known:
            out.append(value)
            known.remove(value)
    return out
''', [([1, 2, 2, 1], [2, 2]), ([4, 9, 5], [9, 4, 9, 8, 4]), ([1], [2]), ([], [1])], [2], compare="sets")

p("diagonal-sum", "Sum of Both Diagonals", "arrays", "E", 10,
  "Return the sum of the values on the two diagonals of a square `matrix`. Count the middle value once.",
  "Row i holds columns i and n - 1 - i. Skip the second when they are the same. O(n).",
  ["Which columns of row `i` are on a diagonal?", "When do the two diagonals share a cell?"],
  '''
def diagonal_sum(matrix):
    n, total = len(matrix), 0
    for i in range(n):
        total += matrix[i][i]
        if i != n - 1 - i:
            total += matrix[i][n - 1 - i]
    return total
''', [([[1, 2, 3], [4, 5, 6], [7, 8, 9]],), ([[5]],), ([[1, 2], [3, 4]],), ([[1, 1, 1, 1], [1, 1, 1, 1], [1, 1, 1, 1], [1, 1, 1, 1]],)], 25)

p("sort-by-frequency", "Sort by Frequency", "hashing arrays", "M", 20,
  "Sort `nums` so the values that appear most often come first. Values with the same count go from smallest to largest.",
  "Count each value, then sort by count (high to low) and value (low to high). O(n log n).",
  ["Count first, sort second.", "Sort by two things: the negative count, then the value."],
  '''
def by_frequency(nums):
    counts = {}
    for value in nums:
        counts[value] = counts.get(value, 0) + 1
    return sorted(nums, key=lambda value: (-counts[value], value))
''', [([1, 1, 2, 2, 2, 3],), ([2, 3, 1, 3, 2],), ([],), ([-1, 1, -6, 4, 5, -6, 1, 4, 1],)], [2, 2, 2, 1, 1, 3])

p("three-largest-product", "Largest Product of Three", "greedy arrays", "E", 15,
  "Return the largest product of any three values in `nums`. There are at least three, and some may be negative.",
  "It is either the three largest values, or the largest one times the two smallest, because two negatives make a positive. O(n log n) with a sort.",
  ["Are the three largest values always best?", "What is the product of two large negative numbers?"],
  '''
def best_three(nums):
    nums.sort()
    return nums[-1] * max(nums[-2] * nums[-3], nums[0] * nums[1])
''', [([1, 2, 3, 4],), ([-10, -10, 5, 2],), ([-1, -2, -3],), ([0, 0, 0, 5],), ([-5, 1, 2, 3],)], 24)

p("minimum-coins-greedy", "Fewest Notes", "greedy", "E", 10,
  "A cash machine has plenty of notes of 500, 200, 100, 50, 20, 10, 5, 2 and 1. Return the fewest notes that make `amount`.",
  "Take as many of the largest note as fit, then move to the next. This works for these values, but not for every set of coins. One step for each kind of note.",
  ["Start with the largest note.", "Try 6 with coins 4, 3 and 1. Why does taking the largest first fail there?"],
  '''
def fewest_notes(amount):
    count = 0
    for note in (500, 200, 100, 50, 20, 10, 5, 2, 1):
        count += amount // note
        amount %= note
    return count
''', [(888,), (0,), (3,), (500,), (999999,)], 9)

p("balance-parentheses", "Fewest Brackets to Add", "stack greedy", "M", 15,
  "`s` holds only `(` and `)`. Return the fewest brackets you must add so that every one has a partner.",
  "Count the open brackets. A closing bracket with none open needs one added; at the end, so does each one still open. O(n), O(1) space.",
  ["With one kind of bracket, a number can replace the stack.", "There are two ways to be left without a partner."],
  '''
def brackets_to_add(s):
    waiting = missing = 0
    for char in s:
        if char == "(":
            waiting += 1
        elif waiting:
            waiting -= 1
        else:
            missing += 1
    return waiting + missing
''', [("())",), ("(((",), ("",), ("()))((",), ("()()",)], 1)

p("sort-a-stack", "Sort a Stack", "stack", "M", 20,
  "`values` is a stack, and its last value is the top. Sort it so the largest value is on top, using only one more stack. Return it from bottom to top.",
  "Take values off one at a time. Before placing one on the second stack, move back every larger value from there. O(n²).",
  ["Keep the second stack sorted at all times.", "Where can you put the larger values while you make room?"],
  '''
def sort_stack(values):
    ordered = []
    while values:
        value = values.pop()
        while ordered and ordered[-1] > value:
            values.append(ordered.pop())
        ordered.append(value)
    return ordered
''', [([34, 3, 31, 98, 92, 23],), ([],), ([1, 2, 3],), ([3, 2, 1],), ([2, 1, 2],)], [3, 23, 31, 34, 92, 98])

p("josephus-problem", "Last One Standing", "queue", "M", 20,
  "`n` people stand in a circle, numbered from 1. Starting with person 1, count to `k`, and the person you reach leaves. Go on from the next person. Return the number of the last one left.",
  "With a queue, move k - 1 people to the back and remove the next: O(n × k). A formula does it in O(n): the survivor's place moves on by k each time a person is added back.",
  ["Act it out with a queue first.", "If you know the answer for `n - 1` people, how do the numbers move for `n`?"],
  '''
def last_standing(n, k):
    place = 0
    for size in range(2, n + 1):
        place = (place + k) % size
    return place + 1
''', [(5, 2), (7, 3), (1, 5), (6, 1), (1000, 7)], 3)

p("integer-square-root", "Whole Square Root", "binary-search", "E", 15,
  "Return the largest whole number whose square is not above `n`, without a square root function. `n` is 0 or more.",
  "The squares only grow, so search for the last number whose square still fits. O(log n).",
  ["For which numbers between 0 and `n` is `x * x <= n` true?", "In Java and C++, `x * x` can overflow. Use a 64-bit type."],
  '''
def whole_root(n):
    low, high = 0, n
    while low < high:
        middle = (low + high + 1) // 2
        if middle * middle <= n:
            low = middle
        else:
            high = middle - 1
    return low
''', [(8,), (16,), (0,), (1,), (2000000000,)], 2)

p("aggressive-cows", "Stalls as Far Apart as Possible", "binary-search greedy", "M", 30,
  "`stalls` holds positions on a line. Put `cows` cows in different stalls so that the smallest distance between any two is as large as possible. Return that distance. There are at least two cows and enough stalls.",
  "If a distance works, every smaller one does too. Search for the largest that works, and test each by placing cows from the left as soon as they fit. O(n log range).",
  ["For a given distance, how would you place the cows?", "Search over the distance, not over the stalls."],
  '''
def widest_gap(stalls, cows):
    stalls.sort()

    def fits(gap):
        placed, last = 1, stalls[0]
        for stall in stalls:
            if stall - last >= gap:
                placed, last = placed + 1, stall
        return placed >= cows

    low, high = 1, stalls[-1] - stalls[0]
    while low < high:
        middle = (low + high + 1) // 2
        if fits(middle):
            low = middle
        else:
            high = middle - 1
    return low
''', [([1, 2, 4, 8, 9], 3), ([1, 2, 3], 2), ([10, 1], 2), ([0, 3, 4, 7, 10, 9], 4)], 3)

# Recursion
p("tower-of-hanoi", "Tower of Hanoi", "stack", "M", 20,
  "Discs 1 (smallest) to `n` sit on peg 1. Move them all to peg 3, one at a time, never putting a larger disc on a smaller one. Return the shortest list of moves as `[from, to]`.",
  "Move n - 1 discs out of the way to the spare peg, move the largest, then move the n - 1 discs on top of it. That takes 2^n - 1 moves.",
  ["Before the largest disc can move, where must all the others be?", "The same function solves the smaller problem with the pegs in other roles."],
  '''
def hanoi(n):
    moves = []

    def move(size, start, end, spare):
        if size:
            move(size - 1, start, spare, end)
            moves.append([start, end])
            move(size - 1, spare, end, start)

    move(n, 1, 3, 2)
    return moves
''', [(2,), (1,), (3,), (4,)], [[1, 2], [1, 3], [2, 3]])

p("all-subsets", "All Subsets", "dynamic-programming", "M", 20,
  "All values in `nums` are different. Return every subset, including the empty one, in any order.",
  "Each value is either in or out. Start with the empty subset and, for each value, add a copy of every subset so far with the value in it. O(n × 2^n).",
  ["How many subsets do 3 values have?", "What changes when you add one more value?"],
  '''
def subsets(nums):
    out = [[]]
    for value in nums:
        out += [subset + [value] for subset in out]
    return out
''', [([1, 2],), ([0],), ([1, 2, 3],), ([],)], [[], [1], [2], [1, 2]], compare="sets")

p("all-permutations", "All Orders", "dynamic-programming", "M", 25,
  "`nums` is sorted and all its values are different. Return every order of them, listed in dictionary order: `[1, 2, 3]`, then `[1, 3, 2]`, and so on.",
  "Fill the places from left to right. At each, try every unused value in order, go on, then take it back. O(n × n!).",
  ["Which values can go in the first place? And after that?", "Taking a value back before trying the next is called backtracking."],
  '''
def permutations(nums):
    out, path = [], []

    def fill():
        if len(path) == len(nums):
            out.append(path[:])
            return
        for value in nums:
            if value not in path:
                path.append(value)
                fill()
                path.pop()

    fill()
    return out
''', [([1, 2, 3],), ([1, 2],), ([7],)], [[1, 2, 3], [1, 3, 2], [2, 1, 3], [2, 3, 1], [3, 1, 2], [3, 2, 1]])

p("combination-sum", "Combination Sum", "dynamic-programming", "M", 25,
  "All `numbers` are positive and different, and each can be used many times. Return every combination that adds up to `target`, in any order. `[2, 2, 3]` and `[2, 3, 2]` are the same combination.",
  "At each step, use the current number again or move on to the next for good. Never going back stops the same combination from appearing twice. Exponential in the worst case.",
  ["How can you avoid counting the same numbers in another order?", "Stop when the total passes the target."],
  '''
def combinations(numbers, target):
    out = []

    def build(start, left, path):
        if left == 0:
            out.append(path)
        for i in range(start, len(numbers)):
            if numbers[i] <= left:
                build(i, left - numbers[i], path + [numbers[i]])

    build(0, target, [])
    return out
''', [([2, 3, 6, 7], 7), ([2, 3, 5], 8), ([2], 1), ([4, 2], 8)], [[2, 2, 3], [7]], compare="sets")

p("generate-parentheses", "Generate Brackets", "stack dynamic-programming", "M", 25,
  "Return every way to write `n` pairs of round brackets so that each one is closed properly, in any order.",
  "Build the text one bracket at a time. Open while fewer than n are open in total, and close only when something is open. Every finished text is then valid.",
  ["Making every text of length 2n and testing each is wasteful.", "When may you add `(`? When may you add `)`?"],
  '''
def brackets(n):
    out = []

    def build(text, opened, closed):
        if closed == n:
            out.append(text)
        if opened < n:
            build(text + "(", opened + 1, closed)
        if closed < opened:
            build(text + ")", opened, closed + 1)

    build("", 0, 0)
    return out
''', [(2,), (1,), (3,), (4,)], ["(())", "()()"], compare="sets")

p("n-queens-count", "Count the N Queens", "dynamic-programming", "H", 35,
  "Return the number of ways to place `n` queens on an `n` × `n` board so that no two share a row, a column or a diagonal.",
  "Place one queen in each row and remember the columns and both kinds of diagonal in use. Take each queen back before trying the next column. About n! steps in the worst case.",
  ["Each row holds exactly one queen, so go row by row.", "Cells on a diagonal share `row + column` or `row - column`."],
  '''
def count_queens(n):
    columns, down, up = set(), set(), set()

    def place(row):
        if row == n:
            return 1
        total = 0
        for column in range(n):
            if column in columns or row - column in down or row + column in up:
                continue
            columns.add(column)
            down.add(row - column)
            up.add(row + column)
            total += place(row + 1)
            columns.remove(column)
            down.remove(row - column)
            up.remove(row + column)
        return total

    return place(0)
''', [(4,), (1,), (2,), (6,), (8,)], 2)

p("zero-one-knapsack", "Knapsack", "dynamic-programming", "M", 30,
  "Item `i` has `weights[i]` and `values[i]`, and you can take each item once. Return the most value that fits in a bag that holds `capacity`.",
  "best[c] is the most value within capacity c. For each item, go through the capacities from high to low so that the item is used once. O(items × capacity).",
  ["For each item there are two choices.", "With one row, what goes wrong if you go from low to high?"],
  '''
def knapsack(weights, values, capacity):
    best = [0] * (capacity + 1)
    for weight, value in zip(weights, values):
        for room in range(capacity, weight - 1, -1):
            best[room] = max(best[room], best[room - weight] + value)
    return best[capacity]
''', [([1, 3, 4, 5], [1, 4, 5, 7], 7), ([5], [10], 4), ([1, 1, 1], [3, 2, 1], 2), ([2, 2, 3], [6, 6, 10], 4), ([], [], 5)], 9)
