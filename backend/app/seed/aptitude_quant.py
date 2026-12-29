"""More quantitative questions. As in `aptitude_bank`, every answer is worked out by the code."""

# ruff: noqa: E501

from fractions import Fraction as F
from itertools import permutations
from math import comb, factorial, gcd, lcm

from app.seed.aptitude_bank import E, H, M, Row, percent, rupees, text, unit
from app.seed.aptitude_bank import _quant as q

ORDINAL = {2: "second", 3: "third", 4: "fourth", 5: "fifth", 6: "sixth"}


def chance_form(value: str) -> str:
    return str(F(value))


def count(number: int, name: str) -> str:
    return f"{number} {name}" if number == 1 else f"{number} {name}s"


def signed_loss(value: str) -> str:
    return f"{value}% loss"


def before_the_rise(rate: int, now: int) -> Row:
    old = F(now * 100, 100 + rate)
    return q(f"Price before a {rate}% rise", E, f"After a {rate}% rise a phone costs ₹{now}. What did it cost before?", old,
             [F(now * (100 - rate), 100), old - rate * 10, old + rate * 5],
             f"₹{now} is {100 + rate}% of the old price, so divide by {text(F(100 + rate, 100))}. Taking {rate}% off the new price is the usual mistake.", rupees)


def less_than_me(rate: int) -> Row:
    back = F(100 * rate, 100 + rate)
    return q(f"{rate}% more, the other way round", M, f"A earns {rate}% more than B. By what per cent does B earn less than A?", back,
             [rate, F(100 * rate, 100 - rate) if rate < 100 else 100, back + 5],
             f"Let B earn 100 and A {100 + rate}. The gap of {rate} is compared with {100 + rate}, not with 100.", percent)


def use_less(rate: int) -> Row:
    cut = F(100 * rate, 100 + rate)
    return q(f"Spending the same after a {rate}% rise", M, f"The price of sugar rises by {rate}%. By what per cent must a family cut its use to spend the same amount?", cut,
             [rate, cut + 2, cut - 4], f"Use must fall to 100/{100 + rate} of what it was, a cut of {rate}/{100 + rate}.", percent)


def pass_mark(low: int, short: int, high: int, over: int) -> Row:
    full = F(100 * (short + over), high - low)
    return q(f"Full marks from {low}% and {high}%", M, f"A student with {low}% of the marks fails by {short}. Another with {high}% gets {over} more than the pass mark. What are the full marks?", full,
             [full / 2, full + 100, F(100 * (over + short), high)], f"The gap of {high - low}% equals {short} + {over} = {short + over} marks, so 1% is {text(F(short + over, high - low))} marks.")


def growth(people: int, rate: int) -> Row:
    after = F(people * (100 + rate) ** 2, 10000)
    return q(f"Town of {people} growing {rate}%", E, f"A town has {people} people and grows by {rate}% a year. How many people will it have after 2 years?", after,
             [people + F(people * 2 * rate, 100), F(people * (100 + rate), 100), after + rate * 10],
             f"{people} × {text(F(100 + rate, 100))} × {text(F(100 + rate, 100))}. The second year grows from the larger number.")


def loss_to_gain(sold: int, loss: int, gain: int) -> Row:
    cost = F(sold * 100, 100 - loss)
    return q(f"From {loss}% loss to {gain}% profit", M, f"Selling a chair for ₹{sold} gives a loss of {loss}%. At what price would the profit be {gain}%?", cost * (100 + gain) / 100,
             [F(sold * (100 + loss + gain), 100), cost, cost * (100 + gain) / 100 + 50], f"The cost is ₹{sold} ÷ {text(F(100 - loss, 100))} = ₹{text(cost)}. Then add {gain}% of the cost.", rupees)


def same_price_twice(rate: int) -> Row:
    return q(f"One up {rate}%, one down {rate}%", M, f"Two bags are sold at the same price, one at a {rate}% profit and the other at a {rate}% loss. What is the overall result?", F(rate * rate, 100),
             [F(rate * rate, 50), F(rate, 2), F(rate * rate, 100) + 2], f"With equal selling prices there is always a loss of ({rate}/10)² per cent, because the bag sold at a loss cost more.", signed_loss)


def buy_get_free(buy: int, free: int) -> Row:
    off = F(100 * free, buy + free)
    return q(f"Buy {buy}, get {free} free", E, f"A shop offers “buy {buy}, get {free} free”. What discount is that when you take all {buy + free}?", off,
             [F(100 * free, buy), off + 5, off / 2], f"You pay for {buy} of {buy + free} items, so {free}/{buy + free} of the price is saved.", percent)


def short_weight(grams: int) -> Row:
    gain = F(100 * (1000 - grams), grams)
    return q(f"Selling {grams} g as a kilogram", M, f"A dishonest seller charges the cost price but gives {grams} g for every kilogram. What is the profit per cent?", gain,
             [F(1000 - grams, 10), gain + 5, gain - 3], f"The gain is {1000 - grams} g on the {grams} g really given, not on 1000 g.", percent)


def single_discount(first: int, second: int) -> Row:
    one = first + second - F(first * second, 100)
    return q(f"{first}% and {second}% as one discount", E, f"Which single discount equals discounts of {first}% and then {second}%?", one,
             [first + second, one - 3, one + 1], f"You pay {text(F(100 - first, 100))} × {text(F(100 - second, 100))} = {text(1 - one / 100)} of the price.", percent)


def list_price(cost: int, gain: int, off: int) -> Row:
    mark = F(cost * (100 + gain), 100 - off)
    return q(f"Marking an item that cost ₹{cost}", M, f"An item costs a shop ₹{cost}. What price should it be marked at to make {gain}% after giving a {off}% discount?", mark,
             [F(cost * (100 + gain + off), 100), F(cost * (100 + gain), 100), mark + 40], f"It must sell for ₹{text(F(cost * (100 + gain), 100))}, which is {100 - off}% of the marked price.", rupees)


def times_itself(times: int, years: int) -> Row:
    rate = F(100 * (times - 1), years)
    return q(f"Money grows to {times} times in {years} years", M, f"At simple interest a sum becomes {times} times as large in {years} years. What is the yearly rate?", rate,
             [F(100 * times, years), rate + 2, rate / 2], f"The interest over {years} years is {'equal to' if times == 2 else f'{times - 1} times'} the sum.", percent)


def simple_from_amounts(first: int, one: int, second: int, two: int) -> Row:
    yearly = F(two - one, second - first)
    start = one - yearly * first
    return q(f"₹{one} after {first} years, ₹{two} after {second}", M, f"At simple interest a sum becomes ₹{one} in {first} years and ₹{two} in {second} years. What was the sum?", start,
             [start - yearly, start + yearly, one - yearly, start - 2 * yearly], f"{second - first} years add ₹{two - one}, so one year adds ₹{text(yearly)}. Take {first} years of interest away from ₹{one}.", rupees)


def compound_amount(sum_: int, rate: int, years: int) -> Row:
    total = F(sum_) * F(100 + rate, 100) ** years
    return q(f"₹{sum_} at {rate}% for {years} years", E, f"What does ₹{sum_} become in {years} years at {rate}% compound interest a year?", total,
             [sum_ + F(sum_ * rate * years, 100), total + rate * 10, F(sum_) * F(100 + rate, 100) ** (years - 1)], f"Multiply by {text(F(100 + rate, 100))} once for each year.", rupees)


def split(amount: int, parts: tuple[int, int, int]) -> Row:
    each = F(amount, sum(parts))
    a, b, c = parts
    return q(f"Sharing ₹{amount} as {a}:{b}:{c}", E, f"₹{amount} is shared between A, B and C in the ratio {a}:{b}:{c}. How much does C get?", each * c,
             [each * b, each * a, *([F(amount, 3)] if amount % 3 == 0 else []), each * (c + 1), each * (c - 1)], f"There are {sum(parts)} parts of ₹{text(each)} each, and C gets {c}.", rupees)


def two_ratios(a: int, b: int, c: int, d: int) -> Row:
    x, y, z = a * c, b * c, b * d
    g = gcd(gcd(x, y), z)
    right = f"{x // g}:{y // g}:{z // g}"
    wrong = list(dict.fromkeys(v for v in (f"{a}:{b}:{d}", f"{a}:{b + c}:{d}", f"{z // g}:{y // g}:{x // g}", f"{a}:{c}:{d}", "1:2:3") if v != right))[:3]
    return ("quantitative", f"Joining {a}:{b} and {c}:{d}", E, f"If A:B = {a}:{b} and B:C = {c}:{d}, what is A:B:C?", right, wrong,
            f"Make B the same in both: {b} × {c} = {b * c}. Then A is {x} and C is {z}.")


def ratio_after(a: int, b: int, add: int, c: int, d: int) -> Row:
    """(ak + add) : (bk + add) = c : d"""
    k = F(add * (c - d), a * d - b * c)
    return q(f"{a}:{b} becomes {c}:{d}", M, f"Two numbers are in the ratio {a}:{b}. Adding {add} to each makes the ratio {c}:{d}. What is the larger number?", k * max(a, b),
             [k * min(a, b), k * max(a, b) + add, k * (a + b)], f"Call them {a} parts and {b} parts, with x in a part. Then {d}({a}x + {add}) = {c}({b}x + {add}) gives x = {text(k)}.")


def ages_later(times_now: int, years: int, times_then: int) -> Row:
    child = F(years * (times_then - 1), times_now - times_then)
    return q(f"{times_now} times as old now", M, f"A mother is {times_now} times as old as her son. In {years} years she will be {'twice' if times_then == 2 else f'{times_then} times'} as old as he is. How old is the son now?", child,
             [child * times_now, child + years, child + 2], f"{times_now}x + {years} = {times_then}(x + {years}), so x = {text(child)}.", unit("years"))


def ages_sum(total: int, ago: int, times: int) -> Row:
    child = F(total - 2 * ago, times + 1) + ago
    return q(f"Ages adding to {total}", M, f"The ages of a father and son add up to {total}. {ago} years ago the father was {times} times as old as the son. How old is the son now?", child,
             [child - ago, total - child, child + ago], f"{ago} years ago the ages added up to {total - 2 * ago}, which is {times + 1} times the son's age then.", unit("years"))


def other_worker(both: int, one: int) -> Row:
    other = 1 / (F(1, both) - F(1, one))
    return q(f"Together {both} days, alone {one}", E, f"A and B finish a job in {both} days. A alone needs {one} days. How long would B need alone?", other,
             [one - both, one + both, other + 3], f"In a day B does 1/{both} − 1/{one} = 1/{text(other)} of the job.", unit("days"))


def more_men(men: int, days: int, target: int) -> Row:
    need = F(men * days, target)
    return q(f"{men} workers for {days} days", E, f"{men} workers finish a wall in {days} days. How many more workers are needed to finish it in {target} days?", need - men,
             [need, F(men * target, days), need - men + 2], f"The work is {men} × {days} = {men * days} worker-days, so {text(need)} are needed in all. You already have {men}.")


def twice_as_fast(times: int, saved: int) -> Row:
    fast = F(saved, times - 1)
    return q(f"{times} times as fast, {saved} days less", M, f"A works {'twice' if times == 2 else f'{times} times'} as fast as B and takes {saved} days less for the same job. How long do they need together?", fast * times / (times + 1),
             [fast, fast * times, fast * times / 2 + 1], f"B needs {times} times as long as A, and the difference of {saved} days is {'exactly' if times == 2 else f'{times - 1} times'} A's time. A needs {text(fast)} days and B {text(fast * times)}.", unit("days"))


def alternate_days(a: int, b: int) -> Row:
    left, day = F(1), 0
    while True:
        rate = F(1, a if day % 2 == 0 else b)
        if rate >= left:
            total = day + left / rate
            break
        left, day = left - rate, day + 1
    return q(f"Taking turns, {a} and {b} days", H, f"A can do a job in {a} days and B in {b} days. They work on alternate days, and A starts. How long does the job take?", total,
             [2 / (F(1, a) + F(1, b)) + 1, 1 / (F(1, a) + F(1, b)), total + 1], f"Two days together do 1/{a} + 1/{b} = {text(F(1, a) + F(1, b))} of the job. Count whole pairs of days, then see who does the rest.", unit("days"))


def three_pipes(a: int, b: int, drain: int) -> Row:
    hours = 1 / (F(1, a) + F(1, b) - F(1, drain))
    return q(f"Pipes of {a} and {b} hours with a drain", M, f"Two pipes fill a tank in {a} and {b} hours, and a drain empties it in {drain} hours. All three are open. How long does the tank take to fill?", hours,
             [1 / (F(1, a) + F(1, b)), a + b - drain if a + b > drain else a, hours + 1], f"Each hour: 1/{a} + 1/{b} − 1/{drain} = {text(1 / hours)} of the tank.", unit("hours"))


def trains_meet(a: int, b: int, first: int, second: int, same_way: bool) -> Row:
    speed = abs(first - second) if same_way else first + second
    seconds = F(a + b) / F(speed * 5, 18)
    way = "the same way" if same_way else "towards each other"
    other = first + second if same_way else abs(first - second)
    return q(f"Trains of {a} m and {b} m going {'the same way' if same_way else 'opposite ways'}", M, f"Trains {a} m and {b} m long run on side by side tracks at {first} and {second} km/h, {way}. How long do they take to pass each other?", seconds,
             [F(a + b) / F(other * 5, 18) if other else seconds + 9, F(max(a, b)) / F(speed * 5, 18), seconds + 4],
             f"{'Subtract' if same_way else 'Add'} the speeds: {speed} km/h is {text(F(speed * 5, 18))} m/s. The distance is both lengths, {a + b} m.", unit("seconds"))


def catch_up(slow: int, fast: int, head_start: int) -> Row:
    hours = F(slow * head_start, fast - slow)
    return q(f"Catching a bus at {slow} km/h", M, f"A bus leaves at {slow} km/h. {count(head_start, 'hour')} later a car follows at {fast} km/h. How long does the car take to catch it?", hours,
             [hours + head_start, F(slow * head_start, fast), hours + 1], f"The bus is {slow * head_start} km ahead and the gap closes at {fast - slow} km/h.", unit("hours"))


def late_early(slow: int, late: int, fast: int, early: int) -> Row:
    far = F(late + early, 60) / (F(1, slow) - F(1, fast))
    return q(f"{late} minutes late or {early} early", H, f"At {slow} km/h a student is {late} minutes late for class. At {fast} km/h the student is {early} minutes early. How far away is the college?", far,
             [F(slow * (late + early), 60), F(fast * (late + early), 60), far + 2], f"The two trips differ by {late + early} minutes: d/{slow} − d/{fast} = {late + early}/60.", unit("km"))


def stops(moving: int, overall: int) -> Row:
    minutes = F(60 * (moving - overall), moving)
    return q(f"Stops between {moving} and {overall} km/h", E, f"Without stops a bus averages {moving} km/h, and with stops {overall} km/h. How many minutes an hour does it stop?", minutes,
             [F(60 * (moving - overall), overall), moving - overall, minutes + 3], f"In an hour it loses {moving - overall} km, which takes {moving - overall}/{moving} of an hour at full speed.", unit("minutes"))


def race(length: int, margin: int, second: int) -> Row:
    left = length - F((length - margin) * (length - second), length)
    return q(f"A {length} m race among three", H, f"In a {length} m race A beats B by {margin} m, and B beats C by {second} m. By how much does A beat C?", left,
             [margin + second, abs(margin - second) or margin, left + 5], f"When A finishes, B has run {length - margin} m, and C runs {length - second} m for every {length} m of B.", unit("m"))


def round_track(length: int, a: int, b: int) -> Row:
    seconds = F(length, a - b)
    return q(f"Circling a {length} m track", M, f"Two runners start together on a {length} m circular track at {a} and {b} m/s in the same direction. When does the faster one first pass the other?", seconds,
             [F(length, a + b), F(length, a), seconds + 10], f"The faster runner must gain one full lap, {length} m, at {a - b} m/s.", unit("seconds"))


def still_water(down: int, up: int) -> Row:
    return q(f"Down {down}, up {up} km/h", E, f"A boat goes {down} km/h downstream and {up} km/h upstream. What is the speed of the stream?", F(down - up, 2),
             [F(down + up, 2), down - up, F(down - up, 2) + 1], f"Half the difference: ({down} − {up}) ÷ 2. Half the sum is the boat's own speed.", unit("km/h"))


def wrong_entry(count: int, mean: int, wrong: int, right: int) -> Row:
    real = mean + F(right - wrong, count)
    return q(f"{wrong} written for {right}", E, f"The average of {count} numbers is {mean}, but {right} was read as {wrong}. What is the correct average?", real,
             [mean - F(right - wrong, count), mean + right - wrong if mean + right > wrong else mean + 4, mean], f"The total is {abs(right - wrong)} too {'small' if right > wrong else 'large'}, so the average is off by {abs(right - wrong)} ÷ {count}.")


def next_innings(played: int, scored: int, rise: int) -> Row:
    after = scored - rise * played
    return q(f"{scored} runs in innings {played + 1}", M, f"A batter scores {scored} in innings {played + 1}, and the average rises by {rise}. What is the new average?", after,
             [after - rise, after + rise, F(scored, rise)], f"The old average a gives {played}a + {scored} = {played + 1}(a + {rise}), so a = {after - rise}.")


def joined_groups(a: int, mean_a: int, b: int, mean_b: int) -> Row:
    mean = F(a * mean_a + b * mean_b, a + b)
    return q(f"Classes of {a} and {b}", E, f"A class of {a} averages {mean_a} marks and a class of {b} averages {mean_b}. What is the average of all of them?", mean,
             [F(mean_a + mean_b, 2), mean + 1, mean - 2], f"Add the totals: {a * mean_a} + {b * mean_b}, then divide by {a + b}. The plain average of two averages works only for equal groups.")


def largest_tile(a: int, b: int) -> Row:
    return q(f"Tiles for {a} by {b} cm", E, f"What is the side of the largest square tile that covers a {a} cm by {b} cm floor exactly?", gcd(a, b),
             [gcd(a, b) * 2, F(gcd(a, b), 2), abs(a - b), gcd(a, b) // 3 * 2], f"The side must divide both lengths. The greatest common divisor of {a} and {b} is {gcd(a, b)}.", unit("cm"))


def leaves_remainder(numbers: tuple[int, int, int], left: int) -> Row:
    base = lcm(*numbers)
    a, b, c = numbers
    return q(f"Remainder {left} with {a}, {b} and {c}", E, f"What is the smallest number above {max(numbers)} that leaves {left} when divided by {a}, {b} or {c}?", base + left,
             [base, base - left, a * b * c + left], f"The least common multiple is {base}. Add the remainder.")


def divisor_count(n: int) -> Row:
    count, rest, p, parts = 1, n, 2, []
    while rest > 1:
        power = 0
        while rest % p == 0:
            rest, power = rest // p, power + 1
        if power:
            parts.append(f"{p}^{power}")
            count *= power + 1
        p += 1
    return q(f"Factors of {n}", M, f"How many factors does {n} have, counting 1 and {n}?", count, [count - 2, count + 2, count - 1],
             f"{n} = {' × '.join(parts)}. Add 1 to each power and multiply.")


def last_digit(base: int, power: int) -> Row:
    return q(f"Last digit of {base}^{power}", E, f"What is the last digit of {base}^{power}?", pow(base, power, 10), [d for d in (1, 3, 7, 9, 2, 4, 6, 8) if d % 2 == base % 2],
             f"Last digits of powers repeat every 4 steps, and {power} leaves {power % 4} when divided by 4.")


def multiples_sum(step: int, limit: int) -> Row:
    n = limit // step
    return q(f"Multiples of {step} up to {limit}", E, f"What is the sum of all multiples of {step} from {step} to {limit}?", step * n * (n + 1) // 2,
             [step * n * (n - 1) // 2, n * (n + 1) // 2, step * n * n // 2], f"It is {step} × (1 + 2 + … + {n}) = {step} × {n * (n + 1) // 2}.")


def pens_and_books(p1: int, b1: int, p2: int, b2: int, pen: int, book: int) -> Row:
    return q(f"{count(p1, 'pen')} and {count(b1, 'book')}", M, f"{count(p1, 'pen')} and {count(b1, 'book')} cost ₹{p1 * pen + b1 * book}. {p2} pens and {b2} books cost ₹{p2 * pen + b2 * book}. What does a book cost?", book,
             [pen, book + 5, book - 5], f"Solve the two equations together. A pen costs ₹{pen} and a book ₹{book}.", rupees)


def reversed_digits(total: int, gap: int) -> Row:
    found = [10 * t + u for t in range(1, 10) for u in range(1, 10) if t + u == total and 9 * (t - u) == gap]
    assert len(found) == 1
    n = found[0]
    return q(f"Digits adding to {total}, falling by {gap}", M, f"The digits of a two-digit number add up to {total}. Reversing them makes the number {gap} smaller. What is the number?", n,
             [int(str(n)[::-1]), n + 9, n - 9], f"Reversing changes the number by 9 × (difference of digits), so the digits differ by {gap // 9} and add up to {total}.")


def same_colour(red: int, blue: int) -> Row:
    chance = F(comb(red, 2) + comb(blue, 2), comb(red + blue, 2))
    return q(f"Two balls from {red} red and {blue} blue", M, f"A bag has {red} red and {blue} blue balls. Two are taken together. What is the probability that they have the same colour?", chance,
             [1 - chance, F(1, 2), F(comb(red, 2), comb(red + blue, 2)), F(1, 3)], f"({comb(red, 2)} + {comb(blue, 2)}) good pairs out of {comb(red + blue, 2)}.", chance_form)


def exact_heads(coins: int, heads: int) -> Row:
    chance = F(comb(coins, heads), 2**coins)
    return q(f"{count(heads, 'head')} in {coins} tosses", E, f"A fair coin is tossed {coins} times. What is the probability of exactly {count(heads, 'head')}?", chance,
             [F(heads, coins), F(1, 2**coins), F(comb(coins, heads) + 1, 2**coins), F(3, 4)], f"{comb(coins, heads)} of the {2**coins} equally likely results have {count(heads, 'head')}.", chance_form)


def at_least_one(a: tuple[int, int], b: tuple[int, int]) -> Row:
    x, y = F(*a), F(*b)
    return q(f"Solved with chances {x} and {y}", M, f"A solves a problem with probability {x} and B with probability {y}, independently. What is the probability that it gets solved?", 1 - (1 - x) * (1 - y),
             [x * y, x * (1 - y) + y * (1 - x), (x + y) / 2], f"Both fail with probability {1 - x} × {1 - y} = {(1 - x) * (1 - y)}. Take that away from 1.", chance_form)


def digit_numbers(digits: str, size: int, even: bool) -> Row:
    ways = sum(p[0] != "0" and (not even or int(p[-1]) % 2 == 0) for p in permutations(digits, size))
    kind = "even " if even else ""
    return q(f"{size}-digit {kind}numbers from {digits}", M, f"How many {size}-digit {kind}numbers can you make from the digits {', '.join(digits)} without using a digit twice?", ways,
             [len(digits) ** size, factorial(len(digits)) // factorial(len(digits) - size), ways + size, ways // 2],
             f"Fill the places one by one{', starting with the last digit, which must be even' if even else ''}{'. The first digit cannot be 0' if '0' in digits else ''}. That gives {ways}.")


def handshakes(people: int) -> Row:
    return q(f"Handshakes among {people}", E, f"{people} people each shake hands once with everyone else. How many handshakes are there?", comb(people, 2),
             [people * (people - 1), people * people // 2, people - 1], f"{people} × {people - 1} counts every handshake twice, so halve it.")


def round_table(people: int, together: bool) -> Row:
    ways = factorial(people - 1) if not together else 2 * factorial(people - 2)
    extra = " if two of them insist on sitting together" if together else ""
    return q(f"{people} at a round table{', two together' if together else ''}", M, f"In how many ways can {people} people sit at a round table{extra}?", ways,
             [factorial(people), ways * 2, ways // 2], f"Turning the table changes nothing, so {people} people give {people - 1}!." + (f" Treat the pair as one person, {people - 2}!, and swap them, × 2." if together else ""))


def vowels_together(word: str) -> Row:
    vowels = [c for c in word if c in "AEIOU"]
    assert len(set(word)) == len(word)
    ways = factorial(len(word) - len(vowels) + 1) * factorial(len(vowels))
    return q(f"Vowels together in {word}", M, f"In how many arrangements of the letters of {word} do the vowels stay together?", ways,
             [factorial(len(word)), ways // factorial(len(vowels)), ways * 2], f"Treat {len(vowels)} vowels as one block: {len(word) - len(vowels) + 1}! orders, times {len(vowels)}! inside the block.")


def garden_path(length: int, width: int, path: int) -> Row:
    area = (length + 2 * path) * (width + 2 * path) - length * width
    return q(f"Path around {length} m by {width} m", M, f"A {length} m by {width} m garden has a path {path} m wide all around its outside. What is the area of the path?", area,
             [(length + path) * (width + path) - length * width, 2 * path * (length + width), area + 8], f"({length + 2 * path} × {width + 2 * path}) − ({length} × {width}). The path adds its width on both sides.", unit("m²"))


def bent_wire(radius: int) -> Row:
    side = F(22 * 2 * radius, 7 * 4)
    return q(f"Circle of {radius} cm bent into a square", M, f"A wire makes a circle of radius {radius} cm. It is bent into a square. What is the area of the square? (Take π as 22/7.)", side * side,
             [F(22 * radius * radius, 7), side * 4, side * side + 21], f"The length stays 2 × 22/7 × {radius} = {text(side * 4)} cm, so each side is {text(side)} cm.", unit("cm²"))


def melted_spheres(big: int, small: int) -> Row:
    count = F(big**3, small**3)
    return q(f"Ball of {big} cm into balls of {small} cm", E, f"A metal ball of radius {big} cm is melted into balls of radius {small} cm. How many can be made?", count,
             [F(big, small), F(big**2, small**2), count + 3], f"Volumes go with the cube of the radius: ({big}/{small})³.")


def side_change(length: int, width: int) -> Row:
    net = F((100 + length) * (100 - width), 100) - 100
    word = "increase" if net > 0 else "decrease"
    return q(f"Length up {length}%, width down {width}%", E, f"A rectangle's length grows by {length}% and its width shrinks by {width}%. By what per cent does its area {word}?", abs(net),
             [abs(length - width) or 1, abs(net) + 3, length + width], f"{text(F(100 + length, 100))} × {text(F(100 - width, 100))} = {text((net + 100) / 100)}.", percent)


def ladder(a: int, b: int, c: int) -> Row:
    assert a * a + b * b == c * c
    return q(f"A {c} m ladder", E, f"A {c} m ladder leans on a wall with its foot {a} m from the wall. How high does it reach?", b, [c - a, b - 1, b + 2], f"{c}² − {a}² = {b}².", unit("m"))


def drained_twice(full: int, out: int, times: int) -> Row:
    left = F(full) * F(full - out, full) ** times
    word = {2: "twice", 3: "three times"}[times]
    return q(f"Replacing {out} of {full} litres {word}", H, f"A barrel holds {full} litres of milk. {out} litres are taken out and replaced with water, and this is done {word} in all. How much milk is left?", left,
             [full - out * times, F(full) * F(full - out, full) ** (times - 1), left + 2], f"Each time {full - out}/{full} of the milk stays: {full} × ({text(F(full - out, full))})^{times}.", unit("litres"))


def both_subjects(total: int, a: int, b: int, neither: int) -> Row:
    both = a + b - (total - neither)
    return q(f"{total} students, two subjects", E, f"In a class of {total}, {a} study maths, {b} study physics and {neither} study neither. How many study both?", both,
             [a + b - total if a + b > total else both + 5, both + neither + 1, both - 2], f"{total} − {neither} = {total - neither} study at least one, and {a} + {b} counts those who study both twice.")


def pie_slice(total: int, degrees: int) -> Row:
    return q(f"A {degrees}° slice of ₹{total}", E, f"A pie chart shows how a family spends ₹{total} a month. The slice for rent is {degrees}°. How much is the rent?", F(total * degrees, 360),
             [F(total * degrees, 100) if degrees < 100 else F(total, 2), F(total * degrees, 360) + 500, F(total * (360 - degrees), 360)], f"The slice is {degrees}/360 of the whole.", rupees)


def yearly_sales(title: str, sales: list[int], ask: str) -> Row:
    years = list(range(2021, 2021 + len(sales)))
    shown = ", ".join(f"{year}: {value}" for year, value in zip(years, sales, strict=True))
    if ask == "average":
        return q(title, E, f"Units sold (in thousands): {shown}. What is the average for a year?", F(sum(sales), len(sales)), [sum(sales), F(max(sales) + min(sales), 2) + 1, F(sum(sales), len(sales)) + 4], f"The total is {sum(sales)}, divided by {len(sales)} years.", unit("thousand"))
    if ask == "growth":
        rise = F(100 * (sales[-1] - sales[0]), sales[0])
        return q(title, M, f"Units sold (in thousands): {shown}. By what per cent did sales grow from {years[0]} to {years[-1]}?", rise, [sales[-1] - sales[0], F(100 * (sales[-1] - sales[0]), sales[-1]), rise + 10], f"The rise of {sales[-1] - sales[0]} is compared with the first year, {sales[0]}.", percent)
    rises = {years[i]: F(sales[i] - sales[i - 1], sales[i - 1]) for i in range(1, len(sales))}
    best = max(rises, key=rises.get)
    assert list(rises.values()).count(rises[best]) == 1
    return ("quantitative", title, M, f"Units sold (in thousands): {shown}. In which year was the growth over the year before the highest, in per cent?", str(best), [str(y) for y in years if y != best][:3],
            f"Divide each rise by the year before. {best} grew by {text(round(rises[best] * 100, 1))}%, more than any other.")


def root_facts(p: int, r: int) -> Row:
    """x² − (p + r)x + pr = 0"""
    total, product = p + r, p * r
    return q(f"Roots of x² − {total}x + {product}", M, f"The roots of x² − {total}x + {product} = 0 are a and b. What is a² + b²?", p * p + r * r, [total * total, total * total - product, p * p + r * r + 4],
             f"a + b = {total} and ab = {product}, so a² + b² = {total}² − 2 × {product}.")


def log_value(base: int, power: int, extra: int) -> Row:
    return q(f"Log of {base**power} times {base**extra}", M, f"What is log base {base} of ({base**power} × {base**extra})?", power + extra, [power * extra, abs(power - extra) or 1, power + extra + 1],
             f"Logs turn multiplying into adding: {power} + {extra}.")


def nth_term(first: int, step: int, n: int) -> Row:
    return q(f"Term {n} of {first}, {first + step}, …", E, f"What is term {n} of the sequence {first}, {first + step}, {first + 2 * step}, …?", first + (n - 1) * step, [first + n * step, n * step, first + (n - 2) * step],
             f"Term n is {first} + (n − 1) × {step}.")


def chocolate_cost(rise: int, spend: int, fewer: int) -> Row:
    """A rise of rise% buys `fewer` kg less for `spend`."""
    old = F(spend * rise, 100 + rise) / fewer
    return q(f"{fewer} kg less for ₹{spend}", H, f"A {rise}% rise in the price of rice means ₹{spend} buys {fewer} kg less. What was the old price of a kilogram?", old,
             [old * (100 + rise) / 100, F(spend, fewer * 10), old + 3], f"₹{spend} now buys what ₹{text(F(spend * 100, 100 + rise))} used to buy. The other ₹{text(F(spend * rise, 100 + rise))} is the missing {fewer} kg at the old price.", rupees)


ROWS: list[Row] = [
    *(before_the_rise(*v) for v in ((25, 15000), (20, 9600), (10, 8800), (15, 11500))),
    *(less_than_me(v) for v in (25, 60, 100)),
    *(use_less(v) for v in (25, 60)),
    *(pass_mark(*v) for v in ((30, 20, 45, 10), (35, 15, 50, 30), (25, 40, 40, 20))),
    *(growth(*v) for v in ((20000, 10), (50000, 4), (8000, 5))),
    *(loss_to_gain(*v) for v in ((720, 10, 25), (850, 15, 20), (1200, 20, 10), (570, 5, 15))),
    *(same_price_twice(v) for v in (10, 20, 30)),
    *(buy_get_free(*v) for v in ((3, 1), (4, 1), (2, 2), (3, 2))),
    *(short_weight(v) for v in (800, 640, 625)),
    *(single_discount(*v) for v in ((20, 10), (30, 20), (40, 25), (15, 20))),
    *(list_price(*v) for v in ((800, 20, 20), (450, 20, 10), (600, 26, 16), (900, 10, 25))),
    *(times_itself(*v) for v in ((2, 8), (3, 16), (3, 20), (4, 15))),
    *(simple_from_amounts(*v) for v in ((3, 2360, 5, 2600), (2, 5600, 5, 6500), (4, 1260, 7, 1455))),
    *(compound_amount(*v) for v in ((8000, 10, 2), (10000, 20, 2), (4000, 5, 2), (5000, 10, 3))),
    *(split(*v) for v in ((4500, (2, 3, 4)), (7200, (3, 4, 5)), (2600, (1, 4, 8)), (9900, (2, 4, 5)))),
    *(two_ratios(*v) for v in ((2, 3, 4, 5), (3, 4, 6, 7), (1, 2, 3, 4), (5, 6, 4, 9))),
    *(ratio_after(*v) for v in ((3, 5, 8, 5, 7), (2, 3, 9, 3, 4), (4, 7, 6, 2, 3), (1, 2, 10, 2, 3))),
    *(ages_later(*v) for v in ((4, 10, 2), (5, 6, 3), (3, 12, 2), (7, 5, 4))),
    *(ages_sum(*v) for v in ((50, 5, 3), (60, 6, 5), (45, 5, 4))),
    *(other_worker(*v) for v in ((6, 10), (12, 20), (8, 12), (4, 6))),
    *(more_men(*v) for v in ((12, 15, 9), (20, 18, 12), (16, 10, 8))),
    *(twice_as_fast(*v) for v in ((2, 12), (3, 20), (2, 15), (4, 30))),
    *(alternate_days(*v) for v in ((10, 15), (12, 6), (9, 18), (8, 12))),
    *(three_pipes(*v) for v in ((10, 15, 30), (12, 20, 30), (4, 6, 12))),
    *(trains_meet(*v) for v in ((120, 180, 60, 48, False), (150, 100, 72, 54, True), (200, 160, 80, 64, False), (110, 90, 90, 54, True))),
    *(catch_up(*v) for v in ((40, 60, 3), (50, 75, 2), (45, 60, 1))),
    *(late_early(*v) for v in ((4, 10, 5, 5), (10, 9, 15, 3), (5, 6, 6, 6))),
    *(stops(*v) for v in ((60, 45), (54, 45), (80, 64))),
    *(race(*v) for v in ((100, 10, 10), (200, 20, 10), (1000, 100, 50))),
    *(round_track(*v) for v in ((400, 7, 5), (600, 8, 5), (300, 6, 4))),
    *(still_water(*v) for v in ((18, 10), (15, 9), (21, 13))),
    *(wrong_entry(*v) for v in ((10, 40, 26, 62), (20, 35, 45, 25), (25, 60, 38, 88))),
    *(next_innings(*v) for v in ((11, 85, 4), (16, 90, 3), (9, 100, 6))),
    *(joined_groups(*v) for v in ((30, 60, 20, 70), (40, 45, 60, 55), (25, 80, 75, 60))),
    *(largest_tile(*v) for v in ((420, 560), (225, 300), (396, 540))),
    *(leaves_remainder(*v) for v in (((4, 6, 9), 3), ((5, 8, 12), 2), ((6, 10, 15), 5))),
    *(divisor_count(v) for v in (72, 360, 100, 144)),
    *(last_digit(*v) for v in ((7, 95), (3, 62), (8, 43), (2, 100))),
    *(multiples_sum(*v) for v in ((7, 140), (3, 99), (5, 200))),
    *(pens_and_books(*v) for v in ((3, 2, 5, 4, 15, 60), (4, 3, 2, 5, 20, 45), (6, 1, 2, 3, 12, 80))),
    *(reversed_digits(*v) for v in ((9, 27), (12, 18), (11, 45))),
    *(same_colour(*v) for v in ((4, 3), (5, 3), (6, 4))),
    *(exact_heads(*v) for v in ((3, 2), (4, 2), (5, 3), (4, 1))),
    *(at_least_one(*v) for v in (((1, 2), (1, 3)), ((2, 3), (3, 4)), ((1, 4), (2, 5)))),
    *(digit_numbers(*v) for v in (("12345", 3, False), ("01234", 3, False), ("12345", 3, True), ("23467", 4, True))),
    *(handshakes(v) for v in (10, 15, 24)),
    *(round_table(*v) for v in ((6, False), (7, False), (6, True), (7, True))),
    *(vowels_together(v) for v in ("MATRIX", "CLOUDY", "JUNGLE", "EQUIP")),
    *(garden_path(*v) for v in ((20, 15, 2), (30, 20, 3), (12, 10, 1))),
    *(bent_wire(v) for v in (7, 14, 21, 28)),
    *(melted_spheres(*v) for v in ((6, 2), (8, 2), (9, 3), (10, 2))),
    *(side_change(*v) for v in ((20, 10), (40, 25), (30, 30), (10, 20))),
    *(ladder(*v) for v in ((5, 12, 13), (7, 24, 25), (8, 15, 17), (6, 8, 10))),
    *(drained_twice(*v) for v in ((40, 4, 2), (50, 10, 2), (80, 8, 3), (100, 20, 3))),
    *(both_subjects(*v) for v in ((60, 35, 30, 5), (80, 50, 42, 8), (45, 25, 20, 10))),
    *(pie_slice(*v) for v in ((36000, 90), (45000, 72), (54000, 40), (60000, 108))),
    yearly_sales("Average over five years", [40, 55, 48, 62, 70], "average"),
    yearly_sales("Growth across four years", [80, 92, 104, 116], "growth"),
    yearly_sales("Best year by growth", [50, 60, 75, 84, 98], "best"),
    yearly_sales("Average over four years", [120, 135, 150, 175], "average"),
    yearly_sales("Growth across five years", [40, 44, 50, 58, 70], "growth"),
    yearly_sales("Fastest growing year", [100, 130, 150, 180, 207], "best"),
    *(root_facts(*v) for v in ((3, 5), (2, 7), (4, 9))),
    *(log_value(*v) for v in ((2, 5, 3), (3, 4, 2), (5, 2, 3))),
    *(nth_term(*v) for v in ((7, 4, 25), (3, 6, 40), (11, 9, 15))),
    *(chocolate_cost(*v) for v in ((25, 600, 3), (20, 720, 4), (50, 900, 5))),
]
