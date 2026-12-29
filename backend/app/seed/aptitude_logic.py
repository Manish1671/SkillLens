"""More logical reasoning. Puzzles and syllogisms are solved by trying every possible case."""

# ruff: noqa: E501

from collections.abc import Callable
from datetime import date
from fractions import Fraction as F
from itertools import combinations, permutations, product

from app.seed.aptitude_bank import DAYS, E, H, M, Row, arrange, sequence, text, unit, weekday
from app.seed.aptitude_bank import _logic as q

L = "logical-reasoning"


# Syllogisms: a case is the set of kinds of thing that exist, each inside or outside every group.
def holds(statement: tuple[str, str, str], world: tuple) -> bool:
    kind, a, b = statement
    inside = [thing for thing in world if a in thing]
    if kind == "all":
        return all(b in thing for thing in inside)
    if kind == "no":
        return not any(b in thing for thing in inside)
    if kind == "some":
        return any(b in thing for thing in inside)
    return any(b not in thing for thing in inside)  # "some not"


def say(statement: tuple[str, str, str]) -> str:
    kind, a, b = statement
    return {"all": f"All {a} are {b}", "no": f"No {a} are {b}", "some": f"Some {a} are {b}", "not": f"Some {a} are not {b}"}[kind]


def syllogism(title: str, level, facts: list, choices: list, why: str) -> Row:
    """`choices` holds one conclusion that must follow and three that need not."""
    groups = sorted({name for _, a, b in facts for name in (a, b)})
    things = [frozenset(c) for size in range(1, len(groups) + 1) for c in combinations(groups, size)]
    worlds = [
        world
        for size in range(1, len(things) + 1)
        for world in combinations(things, size)
        if all(any(name in thing for thing in world) for name in groups) and all(holds(fact, world) for fact in facts)
    ]
    must = [choice for choice in choices if all(holds(choice, world) for world in worlds)]
    assert worlds and must == [choices[0]], (title, must)
    given = ". ".join(say(fact) for fact in facts)
    return L, title, level, f"{given}. Which conclusion must be true?", say(choices[0]), [say(c) for c in choices[1:]], why


def painted(size: int, faces: int) -> Row:
    inner = size - 2
    count = {0: inner**3, 1: 6 * inner**2, 2: 12 * inner, 3: 8}[faces]
    word = {0: "no", 1: "exactly one", 2: "exactly two", 3: "exactly three"}[faces]
    why = {
        0: f"The unpainted ones form a cube inside with side {size} − 2 = {inner}.",
        1: f"Each of the 6 faces has {inner} × {inner} small cubes away from its edges.",
        2: f"Each of the 12 edges has {inner} small cube{'s' if inner > 1 else ''} between its corners.",
        3: "Only the 8 corners show three faces, whatever the size.",
    }[faces]
    return q(f"Painted cube of {size}, {word} painted face{'s' if faces != 1 else ''}", M, f"A cube is painted on all sides and cut into {size**3} equal small cubes. How many have {word} painted face{'s' if faces != 1 else ''}?", count,
             [v for v in (12 * inner, 6 * inner**2, inner**3, 8, size**2) if v != count], why)


def mirror(hour: int, minute: int) -> Row:
    def show(total: int) -> str:
        total %= 720
        return f"{total // 60 or 12}:{total % 60:02d}"

    now = hour * 60 + minute
    return (L, f"{hour}:{minute:02d} in a mirror", E, f"A clock with hands shows {hour}:{minute:02d}. What time does its reflection in a mirror seem to show?", show(720 - now),
            [show(720 - now + 60), show(now + 360), show(720 - now - 30)], "Take the time away from 12:00 (11:60). Left and right swap in a mirror, so the hands seem to run backwards.")


def slow_clock(loses: int, hours: int) -> Row:
    lost = F(loses * hours)
    shown = 60 * hours - lost
    return q(f"Clock losing {loses} minutes an hour", E, f"A clock loses {loses} minutes in every hour. It was right at noon. How many minutes behind is it when the real time is {hours} hours later?", lost,
             [lost + loses, lost - loses, F(loses * hours, 2)], f"It falls {loses} minutes behind for each of the {hours} hours, and shows only {text(shown)} minutes gone.", unit("minutes"))


def date_to_day(known: date, asked: date) -> Row:
    gap, answer = (asked - known).days, DAYS[asked.weekday()]
    i = asked.weekday()

    def show(day: date) -> str:
        return f"{day.day} {day:%B %Y}"

    return (L, f"Day on {show(asked)}", M, f"{show(known)} was a {DAYS[known.weekday()]}. What day was {show(asked)}?", answer, [DAYS[(i + step) % 7] for step in (1, 6, 3)],
            f"There are {gap} days between them, which leaves {gap % 7} when divided by 7.")


def word_sum(sample: str, word: str) -> Row:
    def value(name: str) -> int:
        return sum(ord(c) - 64 for c in name)

    return q(f"Number for {word}", E, f"If {sample} is coded as {value(sample)}, what is the code for {word}?", value(word), [value(word) + 1, value(word) - 2, len(word) * 26 - value(word)],
             f"Add the places of the letters in the alphabet: A is 1, B is 2 and so on. {' + '.join(str(ord(c) - 64) for c in word)} = {value(word)}.")


def opposite_letters(sample: str, word: str) -> Row:
    def flip(name: str) -> str:
        return "".join(chr(155 - ord(c)) for c in name)

    return (L, f"{word} the other way round", M, f"If {sample} is written as {flip(sample)}, how is {word} written?", flip(word), [flip(word)[::-1], flip(word)[:-1] + word[-1], word[::-1]],
            "Each letter is replaced by the one just as far from the other end of the alphabet: A by Z, B by Y.")


def back_shift(sample: str, word: str, by: int) -> Row:
    def code(name: str) -> str:
        return "".join(chr((ord(c) - 65 + by) % 26 + 65) for c in reversed(name))

    plain = "".join(chr((ord(c) - 65 + by) % 26 + 65) for c in word)
    return (L, f"Two-step code for {word}", H, f"If {sample} is written as {code(sample)}, how is {word} written?", code(word), [plain, word[::-1], code(word)[1:] + code(word)[0]],
            f"The word is reversed, and then every letter moves {by} place{'s' if by > 1 else ''} forward.")


def letter_series(title: str, places: list[int], why: str) -> Row:
    *shown, answer = [chr(64 + p) for p in places]
    index = places[-1]
    wrong = [chr(64 + p) for p in (index - 1, index + 1, index + 2, index - 2) if 1 <= p <= 26][:3]
    return L, title, E, f"Which letter comes next? {', '.join(shown)}, …", answer, wrong, why


def number_pairs(title: str, a: int, x: int, rule: Callable[[int], int], traps: list[int], why: str) -> Row:
    return q(title, E, f"{a} is to {rule(a)} as {x} is to what?", rule(x), traps, why)


def odd_number(title: str, values: list[int], fits: Callable[[int], bool], why: str) -> Row:
    out = [v for v in values if not fits(v)]
    assert len(out) == 1 and len(values) == 4
    return L, title, E, f"Which number does not belong: {', '.join(map(str, values))}?", str(out[0]), [str(v) for v in values if v != out[0]], why


def facing(title: str, start: str, turns: list[str]) -> Row:
    ways = ["north", "east", "south", "west"]
    at = ways.index(start)
    for turn in turns:
        at = (at + {"right": 1, "left": 3, "about": 2}[turn]) % 4
    said = ", then ".join("turns around" if turn == "about" else f"turns {turn}" for turn in turns)
    return L, title, E, f"Kabir faces {start}, {said}. Which way does Kabir face now?", ways[at].capitalize(), [w.capitalize() for w in ways if w != ways[at]], "Two rights, two lefts and one about-turn all mean the same half turn, so pairs can be simplified."


def between(total: int, left: int, right: int) -> Row:
    gap = total - left - right
    assert gap > 0
    return q(f"Row of {total} with two friends", E, f"In a row of {total} students, Anu is {left}th from the left and Bala is {right}th from the right. Anu is to the left of Bala. How many students sit between them?", gap,
             [gap + 1, gap + 2, gap - 1], f"{total} − {left} − {right}. Both friends are already counted in those numbers.")


def swapped(left: int, right: int, new_left: int) -> Row:
    return q(f"Swapping seats from {left} to {new_left}", M, f"In a row, Ishan is {left}th from the left and Juhi is {right}th from the right. They swap seats, and Ishan is now {new_left}th from the left. How many are in the row?", new_left + right - 1,
             [new_left + right, left + right - 1, new_left + right + 1], f"Ishan now sits where Juhi was: {new_left}th from the left and {right}th from the right. Add them and take away one.")


def who(title: str, level, kinds: list[list[str]], clues: str, fits: Callable[[dict], bool], ask: str, answer: Callable[[dict], str], choices: list[str], why: str) -> Row:
    """Match the first list to the others one to one, and keep the ways that fit the clues."""
    people, *others = kinds
    found = set()
    for way in product(*(permutations(other) for other in others)):
        facts = {}
        for other in way:
            facts |= dict(zip(other, people, strict=True))
        if fits(facts):
            found.add(answer(facts))
    assert len(found) == 1, (title, found)
    right = found.pop()
    return L, title, level, f"{clues} {ask}", right, [c for c in choices if c != right][:3], why


def circle(title: str, people: str, clues: str, fits: Callable[[Callable[[str, str], int]], bool], ask: str, answer: Callable[[list[str]], str], why: str) -> Row:
    """People facing the centre of a round table. `gap(a, b)` is how many seats b is to the left of a."""
    found, size = set(), len(people)
    for rest in permutations(people[1:]):
        seats = [people[0], *rest]  # clockwise, seen from above: the next seat is on your left

        def gap(a: str, b: str, seats=seats) -> int:
            return (seats.index(b) - seats.index(a)) % size

        if fits(gap):
            found.add(answer(seats))
    assert len(found) == 1, (title, found)
    right = found.pop()
    return L, title, H, f"{', '.join(people[:-1])} and {people[-1]} sit at a round table, facing the centre. {clues} {ask}", right, [p for p in people if p != right][:3], why


def liars(title: str, claims: dict[str, Callable[[dict], bool]], said: str, ask: str, answer: Callable[[dict], str], choices: list[str], why: str) -> Row:
    """Everyone either always lies or always tells the truth."""
    found = set()
    for way in product([True, False], repeat=len(claims)):
        honest = dict(zip(claims, way, strict=True))
        if all(claim(honest) == honest[name] for name, claim in claims.items()):
            found.add(answer(honest))
    assert len(found) == 1, (title, found)
    right = found.pop()
    return L, title, H, f"Each person either always lies or always tells the truth. {said} {ask}", right, [c for c in choices if c != right][:3], why


def opposite_face(title: str, first: tuple[int, ...], second: tuple[int, ...]) -> Row:
    (common,) = (n for n in first if n in second) if len(set(first) & set(second)) == 1 else (None,)
    assert common
    seen = set(first) | set(second)
    (answer,) = set(range(1, 7)) - seen
    return q(title, M, f"Two views of the same die show the faces {', '.join(map(str, first))} and then {', '.join(map(str, second))}. Which number is opposite {common}?", answer,
             [n for n in sorted(seen) if n != common], f"{common} touches {', '.join(str(n) for n in sorted(seen - {common}))}, so none of them can be opposite it. Only {answer} is left.")


ROWS: list[Row] = [
    syllogism("Cats, pets and dogs", E, [("all", "cats", "pets"), ("no", "pets", "robots")], [("no", "cats", "robots"), ("all", "pets", "cats"), ("some", "cats", "robots"), ("some", "robots", "pets")], "Every cat is a pet, and pets and robots never overlap."),
    syllogism("Roses that fade", M, [("all", "roses", "flowers"), ("some", "flowers", "weeds")], [("some", "flowers", "roses"), ("some", "roses", "weeds"), ("all", "flowers", "roses"), ("no", "roses", "weeds")], "The flowers that are weeds may or may not be roses, so nothing links roses to weeds."),
    syllogism("A chain of three", E, [("all", "pens", "tools"), ("all", "tools", "objects")], [("all", "pens", "objects"), ("all", "objects", "pens"), ("no", "pens", "objects"), ("all", "tools", "pens")], "“All” passes along a chain, but only in one direction."),
    syllogism("Some with none", M, [("some", "books", "novels"), ("no", "novels", "maps")], [("not", "books", "maps"), ("no", "books", "maps"), ("some", "books", "maps"), ("all", "books", "novels")], "The books that are novels cannot be maps. Other books might be."),
    syllogism("None and all", M, [("no", "birds", "fish"), ("all", "sharks", "fish")], [("no", "sharks", "birds"), ("all", "fish", "sharks"), ("some", "birds", "sharks"), ("some", "fish", "birds")], "Sharks sit inside fish, and birds sit outside it."),
    syllogism("Two groups in one", M, [("all", "doctors", "graduates"), ("all", "singers", "graduates")], [("some", "graduates", "doctors"), ("some", "doctors", "singers"), ("no", "doctors", "singers"), ("all", "graduates", "singers")], "Two groups inside a third may overlap or not. Only the part about graduates is certain."),
    syllogism("Four groups", H, [("all", "taps", "pipes"), ("some", "pipes", "valves"), ("all", "valves", "metals")], [("some", "pipes", "metals"), ("some", "taps", "valves"), ("all", "pipes", "metals"), ("some", "taps", "metals")], "The pipes that are valves are metals. Taps may be other pipes."),
    syllogism("Some are not", H, [("some", "players", "captains"), ("all", "captains", "voters"), ("no", "voters", "guests")], [("not", "players", "guests"), ("no", "players", "guests"), ("all", "players", "voters"), ("some", "guests", "captains")], "The players who are captains are voters, so they are not guests. Nothing is said about other players."),
    *(painted(*v) for v in ((3, 2), (4, 1), (4, 0), (5, 2), (5, 3), (6, 1), (5, 0))),
    *(mirror(*v) for v in ((3, 20), (8, 15), (4, 45), (10, 10))),
    *(slow_clock(*v) for v in ((3, 8), (4, 9), (5, 12))),
    date_to_day(date(2024, 1, 26), date(2024, 8, 15)),
    date_to_day(date(2025, 3, 10), date(2025, 6, 1)),
    date_to_day(date(2023, 10, 2), date(2024, 10, 2)),
    date_to_day(date(2022, 7, 4), date(2023, 7, 4)),
    *(weekday(date(2024, 1, 1 + v[0]), v[1]) for v in ((1, 72), (3, 365), (6, 200))),
    *(word_sum(*v) for v in (("BAD", "CAFE"), ("CAB", "NODE"), ("FIG", "LOOP"), ("BED", "QUERY"))),
    *(opposite_letters(*v) for v in (("ACE", "BIG"), ("BED", "CODE"), ("DOG", "HELP"))),
    *(back_shift(*v) for v in (("RAIN", "LAMP", 1), ("GOLD", "FISH", 1), ("TREE", "COIN", 2))),
    letter_series("Skipping two letters", [1, 4, 7, 10, 13, 16], "Each step skips two letters."),
    letter_series("Growing skips", [1, 2, 4, 7, 11, 16], "The steps are 1, 2, 3, 4 and then 5."),
    letter_series("Prime places", [2, 3, 5, 7, 11, 13], "The places in the alphabet are the prime numbers."),
    letter_series("Letters from the end", [26, 23, 20, 17, 14, 11], "Each step goes back three letters."),
    letter_series("Two steps on, one step back", [3, 5, 4, 6, 5, 7], "The steps are +2, −1, +2, −1, +2."),
    letter_series("Square places", [1, 4, 9, 16, 25][:5], "The places are 1, 4, 9 and 16, the squares. The next is 25."),
    number_pairs("Squares in pairs", 6, 9, lambda n: n * n, [72, 90, 18], "Each number is squared."),
    number_pairs("Cube of it", 3, 5, lambda n: n**3, [25, 75, 15], "Each number is cubed."),
    number_pairs("Square plus itself", 5, 8, lambda n: n * n + n, [64, 56, 80], "n² + n, or n × (n + 1)."),
    number_pairs("Double and add three", 7, 12, lambda n: 2 * n + 3, [24, 29, 36], "Twice the number, plus three: 2 × 7 + 3 = 17 and 2 × 12 + 3 = 27."),
    odd_number("One is not a square", [49, 64, 90, 121], lambda n: round(n**0.5) ** 2 == n, "The others are squares: 7², 8² and 11²."),
    odd_number("One is not prime", [31, 47, 51, 61], lambda n: all(n % d for d in range(2, n)), "51 = 3 × 17. The others are prime."),
    odd_number("One is not a cube", [27, 64, 100, 125], lambda n: round(n ** (1 / 3)) ** 3 == n, "The others are 3³, 4³ and 5³."),
    odd_number("Digits that add up", [234, 345, 531, 621], lambda n: sum(map(int, str(n))) == 9, "The digits of the others add up to 9. Those of 345 add up to 12."),
    facing("Three turns", "north", ["right", "right", "left"]),
    facing("Turning around first", "east", ["about", "left", "left"]),
    facing("Five turns", "south", ["left", "left", "right", "about", "left"]),
    facing("Mostly left", "west", ["left", "left", "left"]),
    *(between(*v) for v in ((40, 12, 15), (30, 8, 14), (55, 24, 19))),
    *(swapped(*v) for v in ((8, 14, 15), (11, 9, 18), (6, 20, 13))),
    opposite_face("Die with 3 in both views", (1, 2, 3), (3, 4, 5)),
    opposite_face("Die with 2 in both views", (2, 6, 1), (4, 2, 5)),
    opposite_face("Die with 5 in both views", (5, 1, 4), (6, 5, 3)),
    sequence("Triangular numbers", E, [1, 3, 6, 10, 15, 21], "Add 2, 3, 4, 5 and then 6.", [20, 22, 25]),
    sequence("Factorials", E, [1, 2, 6, 24, 120, 720], "Multiply by 2, 3, 4, 5 and then 6.", [600, 240, 480]),
    sequence("Halving down", E, [960, 480, 240, 120, 60], "Each term is half the one before.", [80, 40, 100]),
    sequence("Prime steps", M, [4, 6, 9, 14, 21, 32], "Add the primes 2, 3, 5, 7 and then 11.", [30, 34, 28]),
    sequence("Times three minus two", M, [2, 4, 10, 28, 82, 244], "Three times the last term, minus two.", [246, 242, 164]),
    sequence("Squares alternately signed", H, [2, 3, 10, 15, 26, 35], "n² + 1 and n² − 1 take turns: 1 + 1, 4 − 1, 9 + 1, 16 − 1, 25 + 1, 36 − 1.", [37, 36, 33]),
    sequence("Adding squares", M, [3, 4, 8, 17, 33, 58], "Add 1, 4, 9, 16 and then 25.", [49, 57, 60]),
    sequence("Digit sums", H, [23, 28, 38, 49, 62, 70], "Add the sum of the digits: 23 + 5, 28 + 10, 38 + 11, 49 + 13, 62 + 8.", [75, 64, 72]),
    sequence("Up two, times two", M, [3, 5, 10, 12, 24, 26, 52], "Add 2, then double, and repeat.", [28, 50, 54]),
    sequence("Falling faster", E, [100, 98, 94, 88, 80, 70], "Take away 2, 4, 6, 8 and then 10.", [72, 68, 71]),
    sequence("Previous two together", E, [2, 5, 7, 12, 19, 31], "Each term is the sum of the two before it.", [26, 29, 38]),
    sequence("Times n plus n", H, [1, 4, 15, 64, 325], "Multiply by n and add n²: 1 × 2 + 2, 4 × 3 + 3, 15 × 4 + 4, 64 × 5 + 5.", [320, 384, 256]),
    arrange("Seat at the end", M, "KLMNO", "L sits exactly between K and M, next to both. N sits at the left end. K is directly to the right of N.", lambda at: at["N"] == 0 and at["K"] == 1 and abs(at["L"] - at["K"]) == 1 and abs(at["L"] - at["M"]) == 1, "Who sits at the right end?", lambda order: order[4], "N, K, L and M take the first four seats in that order, so O is last."),
    arrange("Neighbours of G", M, "FGHIJ", "H is in the middle. F is at the right end. I sits directly to the left of H.", lambda at: at["H"] == 2 and at["F"] == 4 and at["I"] == 1 and at["J"] == 0, "J is at the left end. Who sits between H and F?", lambda order: order[3], "The order is J, I, H, G, F."),
    arrange("Six in a line", H, "ABCDEF", "A is third from the left. D is directly to the right of A. B is at one end and F at the other. C sits directly to the left of A. B is to the left of C.", lambda at: at["A"] == 2 and at["D"] == 3 and {at["B"], at["F"]} == {0, 5} and at["C"] == 1 and at["B"] < at["C"], "Who is fifth from the left?", lambda order: order[4], "The order is B, C, A, D, E, F."),
    circle("Round table of five", "PQRST", "Q sits directly to the left of P. S sits directly to the right of P. R sits directly to the left of Q.", lambda gap: gap("P", "Q") == 1 and gap("P", "S") == 4 and gap("Q", "R") == 1, "Who sits between R and S?", lambda seats: next(p for p in seats if p == seats[(seats.index("R") + 1) % 5]), "Going round to the left from P: Q, R, T, S."),
    circle("Round table of six", "ABCDEF", "A sits opposite D. B sits directly to the left of A. F sits opposite B. C sits directly to the left of B.", lambda gap: gap("A", "D") == 3 and gap("A", "B") == 1 and gap("B", "F") == 3 and gap("B", "C") == 1, "Who sits opposite C?", lambda seats: seats[(seats.index("C") + 3) % 6], "Going round to the left: A, B, C, D, F, E. That puts E opposite C."),
    who("Three jobs", M, [["Asha", "Bilal", "Chitra"], ["doctor", "lawyer", "pilot"]], "Asha, Bilal and Chitra are a doctor, a lawyer and a pilot. Asha is not the doctor. Neither Asha nor Bilal is the pilot.", lambda f: f["doctor"] != "Asha" and f["pilot"] not in ("Asha", "Bilal"), "What does Bilal do?", lambda f: next(j for j in ("doctor", "lawyer", "pilot") if f[j] == "Bilal").capitalize(), ["Doctor", "Lawyer", "Pilot", "It cannot be known"], "Chitra must be the pilot. Asha is not the doctor, so Asha is the lawyer, and that leaves Bilal as the doctor."),
    who("Cities and languages", H, [["Dev", "Esha", "Faiz"], ["Pune", "Kochi", "Delhi"], ["Java", "Go", "Rust"]], "Dev, Esha and Faiz live in Pune, Kochi and Delhi, and each uses one of Java, Go and Rust. Dev lives in Kochi. The Java user lives in Delhi. Faiz uses Go.", lambda f: f["Kochi"] == "Dev" and f["Java"] == f["Delhi"] and f["Go"] == "Faiz", "Who uses Rust?", lambda f: f["Rust"], ["Dev", "Esha", "Faiz", "It cannot be known"], "Faiz uses Go, so the Java user in Delhi is not Faiz. It is not Dev, who lives in Kochi. So Esha uses Java, and Dev uses Rust."),
    who("Ranks in a test", M, [["Gita", "Hari", "Irfan", "Jaya"], ["1", "2", "3", "4"]], "Gita, Hari, Irfan and Jaya got ranks 1 to 4 in a test. Gita did better than Hari. Irfan was last. Jaya did better than Gita.", lambda f: f["4"] == "Irfan" and [f[k] for k in "1234"].index("Jaya") < [f[k] for k in "1234"].index("Gita") < [f[k] for k in "1234"].index("Hari"), "Who came second?", lambda f: f["2"], ["Gita", "Hari", "Irfan", "Jaya"], "The order is Jaya, Gita, Hari, Irfan."),
    who("Four floors", M, [["Kavya", "Leo", "Mohan", "Nadia"], ["1", "2", "3", "4"]], "Kavya, Leo, Mohan and Nadia live on floors 1 to 4, one on each. Leo lives directly above Kavya. Nadia is on the top floor. Mohan is not on floor 1.", lambda f: f["4"] == "Nadia" and f["1"] != "Mohan" and any(f[str(k)] == "Kavya" and f[str(k + 1)] == "Leo" for k in (1, 2, 3)), "Who lives on floor 3?", lambda f: f["3"], ["Kavya", "Leo", "Mohan", "Nadia"], "Nadia has floor 4 and Mohan cannot have floor 1. Kavya and Leo must take 1 and 2, which leaves 3 for Mohan."),
    who("Days for four talks", H, [["AI", "Cloud", "Data", "Web"], ["Monday", "Tuesday", "Wednesday", "Thursday"]], "Talks on AI, Cloud, Data and Web run from Monday to Thursday, one a day. Cloud is right after AI. Web is not on Monday or Thursday. Data is after Web.", lambda f: f["Monday"] != "Web" and f["Thursday"] != "Web" and any(f[a] == "AI" and f[b] == "Cloud" for a, b in (("Monday", "Tuesday"), ("Tuesday", "Wednesday"), ("Wednesday", "Thursday"))) and list(f.values()).index("Data") > -1 and ["Monday", "Tuesday", "Wednesday", "Thursday"].index(next(d for d in f if f[d] == "Data")) > ["Monday", "Tuesday", "Wednesday", "Thursday"].index(next(d for d in f if f[d] == "Web")), "Which talk is on Wednesday?", lambda f: f["Wednesday"], ["AI", "Cloud", "Data", "Web"], "AI and Cloud need two days in a row, and Web needs Tuesday or Wednesday with Data after it. Only AI, Cloud, Web, Data works."),
    liars("Two villagers", {"A": lambda h: not h["A"] and not h["B"], "B": lambda h: h["B"]}, "A says, “We are both liars.”", "What are A and B?", lambda h: ("A lies" if not h["A"] else "A tells the truth") + (" and B lies" if not h["B"] else ", and B tells the truth" if h["A"] else " and B tells the truth"), ["A lies and B tells the truth", "A lies and B lies", "A tells the truth and B lies", "It cannot be known"], "A truth teller could never say it. So A lies, which means they are not both liars, and B tells the truth."),
    liars("Three claims", {"A": lambda h: not h["B"], "B": lambda h: not h["C"], "C": lambda h: not h["A"] and not h["B"]}, "A says, “B lies.” B says, “C lies.” C says, “A and B both lie.”", "Who tells the truth?", lambda h: " and ".join(n for n in "ABC" if h[n]) or "Nobody", ["B", "A", "C", "A and B"], "If C is honest, B lies, but then A's claim is true and A is honest, which breaks C's claim. So C lies, B is honest and A lies."),
]
