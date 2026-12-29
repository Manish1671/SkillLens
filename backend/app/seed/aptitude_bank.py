"""Aptitude questions whose answers are worked out here, not typed in.

Each function states one kind of question, computes the answer and builds wrong choices from
the mistakes people usually make. Puzzles are solved by trying every arrangement.
"""

# ruff: noqa: E501

from collections.abc import Callable, Iterable
from datetime import date, timedelta
from fractions import Fraction
from itertools import permutations
from math import comb, factorial, gcd, isqrt, lcm

from app.core.enums import Difficulty

E, M, H = Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD
Row = tuple[str, str, Difficulty, str, str, list[str], str]


def text(value) -> str:
    """Whole numbers plainly, short decimals as decimals, anything else as a fraction."""
    number = Fraction(value)
    if number.denominator == 1:
        return str(number.numerator)
    if 100 % number.denominator == 0:
        return f"{float(number):.2f}".rstrip("0").rstrip(".")
    return f"{number.numerator}/{number.denominator}"


def row(
    skill: str,
    title: str,
    level: Difficulty,
    prompt: str,
    answer,
    wrong: Iterable,
    why: str,
    form: Callable[[str], str] = str,
) -> Row:
    right = Fraction(answer)
    choices: list[Fraction] = []
    step = 1
    pool = [Fraction(item) for item in wrong]
    while len(choices) < 3:
        if pool:
            option = pool.pop(0)
        else:  # Two mistakes gave the same number: fill up with near misses.
            option = right + step
            step = -step if step > 0 else 1 - step
        if option != right and option not in choices and (option > 0 or right <= 0):
            choices.append(option)
    return skill, title, level, prompt, form(text(right)), [form(text(c)) for c in choices], why


def _quant(*args, **kwargs) -> Row:
    return row("quantitative", *args, **kwargs)


def _logic(*args, **kwargs) -> Row:
    return row("logical-reasoning", *args, **kwargs)


def percent(value: str) -> str:
    return f"{value}%"


def rupees(value: str) -> str:
    return f"₹{value}"


def unit(name: str) -> Callable[[str], str]:
    return lambda value: f"{value} {name}"


def up_then_down(up: int, down: int) -> Row:
    net = Fraction((100 + up) * (100 - down), 100) - 100
    return _quant(
        f"Up {up}% then down {down}%",
        E,
        f"A price goes up by {up}% and then comes down by {down}%. What is the overall change?",
        net,
        [up - down, -net, net - 2],
        f"1.{up:02d} × 0.{100 - down:02d} = {text((net + 100) / 100)}. The fall applies to the higher price, so the two do not simply subtract.",
        lambda v: (
            "No change"
            if v == "0"
            else f"{v.lstrip('-')}% {'decrease' if v.startswith('-') else 'increase'}"
        ),
    )


def markup_discount(markup: int, discount: int) -> Row:
    gain = Fraction((100 + markup) * (100 - discount), 100) - 100
    return _quant(
        f"Marked up {markup}%, sold at {discount}% off",
        M,
        f"A shopkeeper marks goods {markup}% above cost and gives a {discount}% discount. What is the profit per cent?",
        gain,
        [markup - discount, gain + 5, gain - 4],
        f"Take cost as 100. Marked price is {100 + markup}, and after the discount it sells for {text(gain + 100)}.",
        percent,
    )


def interest_gap(principal: int, rate: int) -> Row:
    gap = Fraction(principal * rate * rate, 10000)
    return _quant(
        f"Interest gap on ₹{principal} at {rate}%",
        M,
        f"What is the difference between compound and simple interest on ₹{principal} at {rate}% a year for 2 years, compounded yearly?",
        gap,
        [gap * 2, Fraction(principal * rate, 100), gap + rate],
        f"For 2 years the gap is P × (r/100)², which is one year's interest on the first year's interest: ₹{text(gap)}.",
        rupees,
    )


def leaves_early(first: int, second: int, together: int) -> Row:
    left = 1 - together * (Fraction(1, first) + Fraction(1, second))
    more = left * second
    return _quant(
        f"One worker leaves after {together} days",
        M,
        f"A finishes a job in {first} days and B in {second} days. They work together for {together} days, then A leaves. How many more days does B need?",
        more,
        [left * first, second - together, more + 2],
        f"In {together} days they finish {text(1 - left)} of the job. B does the remaining {text(left)} at 1/{second} a day.",
        unit("days"),
    )


def train_crossing(length: int, speed: int, platform: int) -> Row:
    seconds = Fraction(length + platform) / Fraction(speed * 5, 18)
    return _quant(
        f"{length} m train, {platform} m platform",
        E,
        f"A train {length} m long runs at {speed} km/h. How long does it take to pass {'an' if str(platform)[0] == '8' else 'a'} {platform} m platform completely?",
        seconds,
        [
            Fraction(length) / Fraction(speed * 5, 18),
            Fraction(platform) / Fraction(speed * 5, 18),
            seconds + 5,
        ],
        f"{speed} km/h is {text(Fraction(speed * 5, 18))} m/s, and it must cover {length} + {platform} = {length + platform} m.",
        unit("seconds"),
    )


def boat_round_trip(boat: int, stream: int, distance: int) -> Row:
    hours = Fraction(distance, boat + stream) + Fraction(distance, boat - stream)
    return _quant(
        f"Round trip of {distance} km by boat",
        M,
        f"A boat does {boat} km/h in still water and the stream flows at {stream} km/h. How long is a trip {distance} km downstream and back?",
        hours,
        [Fraction(2 * distance, boat), Fraction(distance, boat - stream), hours + 1],
        f"Down at {boat + stream} km/h, back at {boat - stream} km/h: {text(Fraction(distance, boat + stream))} + {text(Fraction(distance, boat - stream))} hours.",
        unit("hours"),
    )


def water_added(milk: int, water: int, litres: int, target: int) -> Row:
    """Litres of water that make milk:water equal 1:target."""
    have_milk = Fraction(litres * milk, milk + water)
    add = have_milk * target - (litres - have_milk)
    return _quant(
        f"Diluting {litres} litres {milk}:{water}",
        M,
        f"{litres} litres of a mixture has milk and water in the ratio {milk}:{water}. How much water must be added to make it 1:{target}?",
        add,
        [add / 2, have_milk, add + litres // (milk + water)],
        f"There are {text(have_milk)} litres of milk, so the water must be {text(have_milk * target)} litres. It has {text(litres - have_milk)} now.",
        unit("litres"),
    )


def average_replaced(people: int, change: int, old: int) -> Row:
    new = old + people * change
    return _quant(
        f"One of {people} people replaced",
        E,
        f"The average weight of {people} people goes up by {change} kg when a new person replaces one who weighs {old} kg. What does the new person weigh?",
        new,
        [old + change, old - people * change, new + people],
        f"The total rises by {people} × {change} = {people * change} kg, and that whole rise comes from the new person.",
        unit("kg"),
    )


def two_dice(total: int) -> Row:
    ways = sum(a + b == total for a in range(1, 7) for b in range(1, 7))
    chance = Fraction(ways, 36)
    return _quant(
        f"Two dice adding to {total}",
        E,
        f"Two fair dice are rolled. What is the probability that they add up to {total}?",
        chance,
        [Fraction(1, 11), Fraction(ways + 1, 36), Fraction(1, 12), Fraction(5, 36)],
        f"{ways} of the 36 equally likely rolls add up to {total}.",
    )


def repeated_letters(word: str) -> Row:
    ways = factorial(len(word))
    for letter in set(word):
        ways //= factorial(word.count(letter))
    repeats = " × ".join(
        f"{word.count(letter)}!" for letter in sorted(set(word)) if word.count(letter) > 1
    )
    return _quant(
        f"Arranging {word}",
        M,
        f"In how many different ways can the letters of {word} be arranged?",
        ways,
        [factorial(len(word)), ways * 2, ways // 2],
        f"{len(word)}! arrangements, divided by {repeats} because swapping equal letters changes nothing.",
    )


def committee(men: int, women: int, size: int) -> Row:
    ways = comb(men + women, size) - comb(men, size)
    return _quant(
        f"{size} from {men} men and {women} women",
        M,
        f"How many groups of {size} can be chosen from {men} men and {women} women with at least one woman in each?",
        ways,
        [comb(men + women, size), women * comb(men, size - 1), ways - comb(men, size)],
        f"All groups minus the ones with only men: {comb(men + women, size)} − {comb(men, size)}.",
    )


def bells(times: tuple[int, int, int]) -> Row:
    together = lcm(*times)
    return _quant(
        f"Bells every {times[0]}, {times[1]} and {times[2]}",
        E,
        f"Three bells ring every {times[0]}, {times[1]} and {times[2]} minutes. They ring together now. After how many minutes will they next ring together?",
        together,
        [times[0] * times[1] * times[2], sum(times), together * 2],
        f"The least common multiple of {times[0]}, {times[1]} and {times[2]} is {together}.",
        unit("minutes"),
    )


def power_remainder(base: int, power: int, divisor: int) -> Row:
    left = pow(base, power, divisor)
    cycle = next(k for k in range(1, divisor + 1) if pow(base, k, divisor) == 1)
    return _quant(
        f"{base} to the power {power}, divided by {divisor}",
        H,
        f"What is the remainder when {base}^{power} is divided by {divisor}?",
        left,
        [item for item in range(1, divisor) if item != left],
        f"Powers of {base} repeat every {cycle} steps when divided by {divisor}, and {power} leaves {power % cycle} when divided by {cycle}.",
    )


def trailing_zeros(number: int) -> Row:
    zeros, five = 0, 5
    while five <= number:
        zeros += number // five
        five *= 5
    return _quant(
        f"Zeros at the end of {number}!",
        M,
        f"How many zeros are at the end of {number}! (factorial)?",
        zeros,
        [number // 5, number // 10, zeros + 1],
        "Each zero needs a factor of 5. Count multiples of 5, then again for 25, 125 and so on.",
    )


def shares(first: int, second: int, months: int, profit: int) -> Row:
    part = Fraction(first * 12 * profit, first * 12 + second * months)
    return _quant(
        f"Sharing a profit of ₹{profit}",
        M,
        f"A invests ₹{first} for a year. B joins with ₹{second} for the last {months} months. What is A's share of a ₹{profit} profit?",
        part,
        [Fraction(first * profit, first + second), profit - part, part - 100],
        f"Compare money × time: {first * 12} against {second * months}.",
        rupees,
    )


def blend_price(cheap: int, dear: int, mean: int) -> Row:
    left, right = dear - mean, mean - cheap
    shrink = gcd(left, right)
    answer = f"{left // shrink}:{right // shrink}"
    options = [
        f"{right // shrink}:{left // shrink}",
        f"{cheap // gcd(cheap, dear)}:{dear // gcd(cheap, dear)}",
        "1:1",
        "2:1",
        "4:3",
    ]
    wrong = list(dict.fromkeys(item for item in options if item != answer))[:3]
    return (
        "quantitative",
        f"Mixing rice at ₹{cheap} and ₹{dear}",
        M,
        f"In what ratio should rice at ₹{cheap} a kg be mixed with rice at ₹{dear} a kg so that the mix costs ₹{mean} a kg?",
        answer,
        wrong,
        f"The cheaper share is the gap to the dearer price: ({dear} − {mean}) : ({mean} − {cheap}).",
    )


def leaking_tank(fill: int, drain: int) -> Row:
    hours = 1 / (Fraction(1, fill) - Fraction(1, drain))
    return _quant(
        f"Tank filling in {fill} hours with a leak",
        E,
        f"A pipe fills a tank in {fill} hours. A leak empties the full tank in {drain} hours. With both open, how long does it take to fill?",
        hours,
        [1 / (Fraction(1, fill) + Fraction(1, drain)), drain - fill, hours + 2],
        f"Each hour adds 1/{fill} and loses 1/{drain}, which leaves {text(1 / hours)} of the tank.",
        unit("hours"),
    )


def clock_angle(hour: int, minute: int) -> Row:
    angle = abs(Fraction(60 * hour - 11 * minute, 2))
    angle = min(angle, 360 - angle)
    return _logic(
        f"Clock at {hour}:{minute:02d}",
        M,
        f"What is the smaller angle between the hands of a clock at {hour}:{minute:02d}?",
        angle,
        [abs(30 * hour - 6 * minute), angle + 10, angle + Fraction(15, 2)],
        "The hour hand moves too: half a degree every minute. Use |30h − 5.5m|.",
        lambda v: f"{v}°",
    )


def sequence(title: str, level: Difficulty, terms: list[int], rule: str, traps: list[int]) -> Row:
    *shown, answer = terms
    return _logic(
        title,
        level,
        f"What comes next? {', '.join(map(str, shown))}, …",
        answer,
        traps,
        rule,
    )


def shift_code(word: str, sample: str, shift: int) -> Row:
    def code(value: str, by: int) -> str:
        return "".join(chr((ord(c) - 65 + by) % 26 + 65) for c in value)

    return (
        "logical-reasoning",
        f"Coding {word}",
        E,
        f"If {sample} is written as {code(sample, shift)}, how is {word} written in the same code?",
        code(word, shift),
        [code(word, shift + 1), code(word, shift - 1), code(word, -shift)],
        f"Every letter moves {shift} places forward in the alphabet.",
    )


def walk(title: str, steps: list[tuple[str, int]], who: str) -> Row:
    moves = {"north": (0, 1), "south": (0, -1), "east": (1, 0), "west": (-1, 0)}
    x = sum(moves[way][0] * far for way, far in steps)
    y = sum(moves[way][1] * far for way, far in steps)
    straight = isqrt(x * x + y * y)
    assert straight * straight == x * x + y * y
    route = ", then ".join(f"{far} km {way}" for way, far in steps)
    return _logic(
        title,
        E,
        f"{who} walks {route}. How far is the starting point in a straight line?",
        straight,
        [abs(x) + abs(y), sum(far for _, far in steps), straight + 2],
        f"The net move is {abs(x)} km one way and {abs(y)} km across it. By Pythagoras that is {straight} km.",
        unit("km"),
    )


def rank(top: int, bottom: int, name: str) -> Row:
    total = top + bottom - 1
    return _logic(
        f"Class rank of {name}",
        E,
        f"{name} is {top}th from the top and {bottom}th from the bottom of the class. How many students are there?",
        total,
        [top + bottom, top + bottom + 1, total - 1],
        f"{top} + {bottom} counts {name} twice, so subtract one.",
    )


DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")


def weekday(start: date, after: int) -> Row:
    first, last = DAYS[start.weekday()], DAYS[(start + timedelta(days=after)).weekday()]
    index = DAYS.index(last)
    return (
        "logical-reasoning",
        f"{after} days after a {first}",
        E,
        f"Today is {first}. What day will it be {after} days from now?",
        last,
        [DAYS[(index + step) % 7] for step in (1, 2, 6)],
        f"{after} leaves {after % 7} when divided by 7, so count {after % 7} day{'s' if after % 7 > 1 else ''} on from {first}.",
    )


def arrange(
    title: str,
    level: Difficulty,
    people: str,
    clues: str,
    fits: Callable[[dict[str, int]], bool],
    ask: str,
    answer: Callable[[tuple[str, ...]], str],
    why: str,
) -> Row:
    """People in a row, position 0 on the left. Every arrangement that fits must agree."""
    found = {
        answer(order)
        for order in permutations(people)
        if fits({person: index for index, person in enumerate(order)})
    }
    assert len(found) == 1, (title, found)
    right = found.pop()
    wrong = [person for person in people if person != right][:3]
    prompt = f"{', '.join(people[:-1])} and {people[-1]} sit in a row. Left and right are as you see them. {clues} {ask}"
    return "logical-reasoning", title, level, prompt, right, wrong, why


COMPUTED: list[Row] = [
    up_then_down(25, 20),
    up_then_down(30, 10),
    up_then_down(20, 20),
    markup_discount(40, 15),
    markup_discount(50, 20),
    markup_discount(60, 25),
    interest_gap(5000, 8),
    interest_gap(12000, 10),
    leaves_early(12, 18, 4),
    leaves_early(10, 15, 3),
    leaves_early(20, 30, 6),
    train_crossing(150, 54, 210),
    train_crossing(240, 72, 160),
    boat_round_trip(10, 2, 24),
    boat_round_trip(15, 3, 36),
    water_added(3, 1, 40, 1),
    water_added(4, 1, 30, 1),
    average_replaced(8, 2, 55),
    average_replaced(10, 3, 48),
    two_dice(9),
    two_dice(10),
    repeated_letters("LEVEL"),
    repeated_letters("BANANA"),
    repeated_letters("COFFEE"),
    committee(5, 4, 3),
    committee(6, 3, 4),
    bells((12, 15, 20)),
    bells((8, 12, 18)),
    power_remainder(2, 50, 7),
    power_remainder(3, 40, 5),
    trailing_zeros(60),
    trailing_zeros(125),
    shares(20000, 30000, 10, 9000),
    shares(40000, 60000, 6, 14000),
    blend_price(30, 45, 40),
    blend_price(24, 36, 27),
    leaking_tank(6, 12),
    leaking_tank(8, 24),
    clock_angle(4, 20),
    clock_angle(7, 40),
    clock_angle(9, 30),
    sequence(
        "Squares plus one",
        E,
        [n * n + 1 for n in range(1, 7)],
        "Each term is n² + 1.",
        [36, 38, 35],
    ),
    sequence(
        "Growing gaps",
        E,
        [3, 5, 9, 15, 23, 33],
        "The gaps are 2, 4, 6, 8, so the next gap is 10.",
        [31, 35, 32],
    ),
    sequence(
        "Times two minus one",
        M,
        [3, 5, 9, 17, 33, 65],
        "Each term is twice the one before, minus one.",
        [64, 66, 63],
    ),
    sequence(
        "Cubes in disguise",
        M,
        [n**3 - n for n in range(2, 8)],
        "Each term is n³ − n, starting from n = 2.",
        [343, 330, 342],
    ),
    sequence(
        "Two sequences in one",
        M,
        [2, 50, 4, 45, 8, 40, 16],
        "Odd places double (2, 4, 8, 16). Even places drop by 5.",
        [35, 12, 32],
    ),
    sequence(
        "Sum of the last three",
        H,
        [1, 2, 4, 7, 13, 24, 44],
        "From the fourth term on, each is the sum of the three before it.",
        [37, 48, 42],
    ),
    shift_code("BRIDGE", "CAT", 3),
    shift_code("PLANET", "SUN", 2),
    walk("Two turns", [("north", 6), ("east", 8)], "Asha"),
    walk("Out and partly back", [("east", 15), ("north", 12), ("west", 10)], "Rohit"),
    walk("Four legs", [("south", 9), ("east", 12), ("south", 3), ("west", 7)], "Meera"),
    rank(14, 27, "Kiran"),
    rank(19, 12, "Divya"),
    weekday(date(2024, 1, 3), 100),
    weekday(date(2024, 1, 5), 45),
    arrange(
        "Five in a row",
        M,
        "PQRST",
        "P sits at the left end. T sits right next to P. R is in the middle. S is not at an end.",
        lambda at: at["P"] == 0 and at["T"] == 1 and at["R"] == 2 and at["S"] not in (0, 4),
        "Who sits at the right end?",
        lambda order: order[4],
        "P, T and R fill the first three seats. S cannot be at the end, so S is fourth and Q is last.",
    ),
    arrange(
        "Who is in the middle",
        M,
        "ABCDE",
        "B is directly to the right of A. D is at the right end. C is directly to the left of D. E is at the left end.",
        lambda at: at["B"] == at["A"] + 1 and at["D"] == 4 and at["C"] == 3 and at["E"] == 0,
        "Who sits in the middle?",
        lambda order: order[2],
        "The order is E, A, B, C, D.",
    ),
    arrange(
        "Six seats",
        H,
        "UVWXYZ",
        "U and Z are at the two ends, with U on the left. W is next to Z. X is next to U. V sits directly to the right of Y.",
        lambda at: at["U"] == 0
        and at["Z"] == 5
        and at["W"] == 4
        and at["X"] == 1
        and at["V"] == at["Y"] + 1,
        "Who is third from the left?",
        lambda order: order[2],
        "The order is U, X, Y, V, W, Z.",
    ),
]

_L, _V = "logical-reasoning", "verbal-ability"

WRITTEN: list[Row] = [
    (
        _L,
        "Her mother's only son",
        M,
        "Pointing to a man, Neha says, “His mother is my mother's only daughter.” How is Neha related to the man?",
        "Mother",
        ["Sister", "Aunt", "Grandmother"],
        "Neha's mother's only daughter is Neha, so Neha is the man's mother.",
    ),
    (
        _L,
        "Brother of the father",
        E,
        "Arjun is the son of Vikram. Vikram's sister is Lata. How is Lata related to Arjun?",
        "Aunt",
        ["Mother", "Cousin", "Grandmother"],
        "A father's sister is an aunt.",
    ),
    (
        _L,
        "All, some and none",
        M,
        "All coders are readers. No reader is a sleeper. Which conclusion must be true?",
        "No coder is a sleeper",
        ["Some sleepers are coders", "All readers are coders", "Some coders are sleepers"],
        "Every coder is a reader, and readers and sleepers do not overlap.",
    ),
    (
        _L,
        "Some and all",
        H,
        "Some phones are cameras. All cameras are lenses. Which conclusion must be true?",
        "Some phones are lenses",
        ["All phones are lenses", "All lenses are cameras", "No phone is a lens"],
        "The phones that are cameras are also lenses. Nothing is said about the rest.",
    ),
    (
        _L,
        "Enough to find the age",
        M,
        "How old is Ravi? (1) Ravi is 5 years older than Sita. (2) Sita will be 20 in 3 years. Which statements are needed?",
        "Both together",
        ["Statement 1 alone", "Statement 2 alone", "Even both are not enough"],
        "Statement 2 gives Sita's age, 17. Statement 1 then gives Ravi's, 22.",
    ),
    (
        _L,
        "Enough to know if it is even",
        H,
        "Is the whole number n even? (1) 3n is even. (2) n + 2 is even. Which is correct?",
        "Either statement alone is enough",
        ["Only statement 1 is enough", "Only statement 2 is enough", "Both are needed together"],
        "3 is odd, so 3n is even only when n is. Adding 2 never changes whether a number is even.",
    ),
    (
        _L,
        "The truthful guard",
        H,
        "A always lies and B always tells the truth. One of them says, “The other one would say the left door is safe.” What do you learn?",
        "The left door is not safe",
        ["The left door is safe", "Nothing at all", "The speaker is A"],
        "One truth and one lie are always combined, so the report is always false.",
    ),
    (
        _L,
        "Odd word out",
        E,
        "Which one does not belong with the others?",
        "Keyboard",
        ["Monitor", "Printer", "Speaker"],
        "The others give output. A keyboard takes input.",
    ),
    (
        _L,
        "Pairs that match",
        E,
        "Book is to author as building is to what?",
        "Architect",
        ["Tenant", "Brick", "City"],
        "An author designs a book in the way an architect designs a building.",
    ),
    (
        _L,
        "What the notice assumes",
        M,
        "A notice says, “Submit the form online to avoid queues.” What does it assume?",
        "People can get online",
        ["Queues are always long", "The office is closed", "Forms cost less online"],
        "The advice only makes sense if readers can use the online form.",
    ),
    (
        _V,
        "Subject far from the verb",
        E,
        "Choose the correct sentence.",
        "The list of selected students is on the board.",
        [
            "The list of selected students are on the board.",
            "The list of selected student is on the board.",
            "The lists of selected students is on the board.",
        ],
        "The subject is “list”, which is singular.",
    ),
    (
        _V,
        "Each of the players",
        E,
        "Choose the correct sentence.",
        "Each of the players has a kit.",
        [
            "Each of the players have a kit.",
            "Each of the player has a kit.",
            "Each of the players are having a kit.",
        ],
        "“Each” is singular, so it takes “has”.",
    ),
    (
        _V,
        "Unfinished time",
        M,
        "Choose the correct sentence.",
        "I have lived here since 2019.",
        ["I am living here since 2019.", "I live here since 2019.", "I have lived here from 2019."],
        "Something that began in the past and continues takes “have” with “since”.",
    ),
    (
        _V,
        "If I were",
        M,
        "Choose the correct sentence.",
        "If I were you, I would apply today.",
        [
            "If I was you, I will apply today.",
            "If I were you, I will apply today.",
            "If I am you, I would apply today.",
        ],
        "An unreal condition uses “were” in one half and “would” in the other.",
    ),
    (
        _V,
        "Who or whom",
        H,
        "Choose the correct sentence.",
        "Whom did you invite?",
        ["Who did you invited?", "Whom did you invited?", "Whom you did invite?"],
        "The answer is an object (you invited them), so “whom”. After “did” the verb stays in its base form.",
    ),
    (
        _V,
        "A modifier in the wrong place",
        H,
        "Which sentence says clearly that Priya was walking?",
        "Walking to class, Priya saw the notice.",
        [
            "Walking to class, the notice was seen by Priya.",
            "The notice was seen walking to class.",
            "Priya saw the notice walking to class.",
        ],
        "The opening phrase describes whoever comes right after the comma.",
    ),
    (
        _V,
        "Meaning of meticulous",
        E,
        "What does “meticulous” mean?",
        "Very careful about detail",
        ["Quick to anger", "Easily bored", "Fond of company"],
        "A meticulous person checks every small thing.",
    ),
    (
        _V,
        "Meaning of ambiguous",
        E,
        "What does “ambiguous” mean?",
        "Open to more than one meaning",
        ["Very large", "Full of ambition", "Easy to prove"],
        "An ambiguous sentence can be read in two ways.",
    ),
    (
        _V,
        "Opposite of verbose",
        M,
        "What is the opposite of “verbose”?",
        "Concise",
        ["Wordy", "Loud", "Polite"],
        "Verbose means using too many words. Concise means using few.",
    ),
    (
        _V,
        "Opposite of reluctant",
        E,
        "What is the opposite of “reluctant”?",
        "Willing",
        ["Hesitant", "Tired", "Careless"],
        "A reluctant person does not want to do something.",
    ),
    (
        _V,
        "Interested in",
        E,
        "Fill in the blank: She is interested ___ machine learning.",
        "in",
        ["on", "for", "with"],
        "“Interested” is followed by “in”.",
    ),
    (
        _V,
        "Good at",
        E,
        "Fill in the blank: He is good ___ explaining ideas.",
        "at",
        ["in", "on", "with"],
        "“Good at” goes with a skill or activity.",
    ),
    (
        _V,
        "To hit the nail on the head",
        E,
        "What does “to hit the nail on the head” mean?",
        "To say exactly the right thing",
        ["To work with your hands", "To make a mistake", "To lose your temper"],
        "It is used when someone identifies a point exactly.",
    ),
    (
        _V,
        "Back to the drawing board",
        E,
        "“It failed the review, so it's back to the drawing board.” What will the team do?",
        "Start again with a new plan",
        ["Hire a designer", "Ignore the review", "Celebrate the result"],
        "The phrase means starting over after a failure.",
    ),
    (
        _V,
        "What the passage supports",
        M,
        "“Teams that write tests early fix bugs sooner, but they do not always ship faster.” What does this support?",
        "Early tests help find bugs earlier",
        [
            "Early tests always make teams faster",
            "Teams should not write tests",
            "Bugs do not matter",
        ],
        "It says bugs are fixed sooner and is careful not to promise speed.",
    ),
    (
        _V,
        "Tone of a review",
        M,
        "“The plan is bold, though its budget rests on hope more than numbers.” What is the writer's tone?",
        "Doubtful",
        ["Angry", "Delighted", "Bored"],
        "The writer gives some praise, then questions the budget.",
    ),
    (
        _V,
        "Putting sentences in order",
        M,
        "Put these in order: (P) It then sends the page back. (Q) First, the browser finds the server's address. (R) The server receives the request.",
        "Q, R, P",
        ["P, Q, R", "R, Q, P", "Q, P, R"],
        "“First” opens, and the page can only come back after the request arrives.",
    ),
    (
        _V,
        "Joining two ideas",
        E,
        "Fill in the blank: ___ it was raining, the match went on.",
        "Although",
        ["Because", "Unless", "Despite"],
        "The two facts pull against each other. “Despite” would need “the rain” after it.",
    ),
]
