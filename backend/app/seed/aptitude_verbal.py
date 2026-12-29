"""Hand-written verbal questions, and reasoning questions that cannot be computed."""

# ruff: noqa: E501

from app.seed.aptitude_bank import E, H, M, Row

L, V = "logical-reasoning", "verbal-ability"

# (word, meaning, three wrong meanings, a sentence that shows it, level)
_MEANINGS = [
    ("candour", "Honesty in speaking", ["Sweetness", "Bright light", "Slowness"], "“She spoke with candour” means she hid nothing.", E),
    ("frugal", "Careful with money", ["Easily broken", "Very friendly", "Full of fruit"], "A frugal person avoids waste.", E),
    ("obsolete", "No longer used", ["Very strict", "Hard to see", "Newly made"], "Floppy disks are obsolete.", E),
    ("tentative", "Not yet certain", ["Very tight", "Attractive", "Repeated often"], "A tentative date may still change.", E),
    ("resilient", "Able to recover quickly", ["Quiet by nature", "Shining brightly", "Slow to understand"], "A resilient system keeps going after a fault.", E),
    ("mitigate", "To make less severe", ["To move abroad", "To copy exactly", "To argue against"], "Backups mitigate the damage of a crash.", M),
    ("pragmatic", "Practical rather than ideal", ["Fond of grammar", "Easily angered", "Very old"], "A pragmatic choice is the one that works.", M),
    ("ubiquitous", "Found everywhere", ["Very rare", "Impossible to read", "Easily moved"], "Phones are ubiquitous today.", M),
    ("redundant", "More than is needed", ["Growing quickly", "Bright red", "In great danger"], "“Return back” has a redundant word.", E),
    ("concur", "To agree", ["To win", "To hide", "To finish early"], "“I concur” means “I agree”.", E),
    ("ephemeral", "Lasting a very short time", ["Very heavy", "Known by all", "Made by hand"], "Temporary ports are called ephemeral ports.", H),
    ("lucid", "Clear and easy to follow", ["Lucky", "Loose", "Dark"], "A lucid answer leaves no doubt.", M),
    ("impartial", "Not favouring any side", ["Not finished", "Very important", "Badly made"], "A referee must be impartial.", E),
    ("coherent", "Logically connected", ["Sticky", "Frightened", "Repeated"], "A coherent essay moves from point to point.", M),
    ("arduous", "Needing a lot of effort", ["Loving", "Dry", "Highly skilled"], "A climb up a mountain is arduous.", M),
    ("plausible", "Seeming likely to be true", ["Worth clapping for", "Easy to bend", "Pleasant to eat"], "A plausible excuse is one you could believe.", M),
    ("novice", "A beginner", ["A story writer", "A judge", "A close friend"], "Everyone is a novice on the first day.", E),
    ("deter", "To discourage", ["To decide", "To clean", "To bring together"], "Locks deter thieves.", M),
    ("exacerbate", "To make worse", ["To explain", "To measure", "To free"], "Shouting will only exacerbate the quarrel.", H),
    ("succinct", "Brief and clear", ["Coming next", "Full of juice", "Very secret"], "A succinct answer uses few words.", M),
]  # fmt: skip
_OPPOSITES = [
    ("abundant", "Scarce", ["Plentiful", "Heavy", "Ancient"], "Abundant means more than enough.", E),
    ("transparent", "Opaque", ["Clear", "Thin", "Honest"], "You can see through something transparent, but not through something opaque.", E),
    ("humble", "Arrogant", ["Modest", "Poor", "Gentle"], "An arrogant person feels more important than others.", E),
    ("expand", "Contract", ["Enlarge", "Explain", "Export"], "Here “contract” is a verb that means to become smaller.", E),
    ("rigid", "Flexible", ["Stiff", "Broken", "Correct"], "Rigid things do not bend.", E),
    ("voluntary", "Compulsory", ["Willing", "Free", "Paid"], "You choose to do voluntary work; compulsory work you must do.", E),
    ("optimistic", "Pessimistic", ["Hopeful", "Realistic", "Cheerful"], "An optimist expects the best and a pessimist the worst.", E),
    ("conceal", "Reveal", ["Cover", "Cancel", "Steal"], "To conceal is to hide.", E),
    ("hostile", "Friendly", ["Angry", "Foreign", "Brave"], "Hostile means acting like an enemy.", E),
    ("trivial", "Significant", ["Minor", "Simple", "Funny"], "Trivial things matter very little.", M),
    ("diligent", "Lazy", ["Hard-working", "Clever", "Polite"], "A diligent student works steadily.", E),
    ("novel", "Conventional", ["New", "Written", "Long"], "As an adjective, “novel” means new and unusual.", M),
    ("deny", "Admit", ["Refuse", "Reject", "Forget"], "To deny is to say that something is not true.", E),
    ("prudent", "Reckless", ["Wise", "Careful", "Proud"], "A prudent person thinks about risks first.", M),
    ("temporary", "Permanent", ["Brief", "Modern", "Recent"], "Temporary things last for a limited time.", E),
]  # fmt: skip
_BLANKS = [
    ("Depends on", "The result depends ___ the input.", "on", ["of", "from", "at"], "“Depend” is followed by “on”.", E),
    ("Married to", "Her cousin is married ___ a pilot.", "to", ["with", "by", "for"], "You are married “to” someone.", E),
    ("Senior to", "He is senior ___ me by two years.", "to", ["than", "from", "of"], "“Senior”, “junior” and “prior” take “to”, not “than”.", M),
    ("Accused of", "The clerk was accused ___ theft.", "of", ["for", "with", "about"], "You are accused “of” something but charged “with” it.", M),
    ("Between or among", "Share the work ___ the two of you.", "between", ["among", "within", "amongst"], "“Between” is for two, and “among” for three or more.", E),
    ("Since or for", "She has worked here ___ five years.", "for", ["since", "from", "by"], "“For” takes a length of time, and “since” a starting point.", E),
    ("An hour", "We waited for ___ hour.", "an", ["a", "the only", "one of"], "The h is silent, so “hour” begins with a vowel sound.", E),
    ("A university", "He studies at ___ university in Pune.", "a", ["an", "one the", "any of"], "“University” begins with a “y” sound, so it takes “a”.", E),
    ("Their or there", "The students left ___ bags outside.", "their", ["there", "they're", "them"], "“Their” shows whose bags they are.", E),
    ("Affect or effect", "The delay will ___ the whole team.", "affect", ["effect", "effects", "affection"], "“Affect” is usually the verb, and “effect” the noun.", M),
    ("Lose or loose", "Do not ___ your ticket.", "lose", ["loose", "loss", "lost"], "“Lose” is the verb. “Loose” means not tight.", E),
    ("Principal or principle", "The ___ of the college gave a speech.", "principal", ["principle", "principles", "principally"], "The principal is a person. A principle is a rule.", E),
    ("Unless", "You will miss the bus ___ you hurry.", "unless", ["if", "although", "because"], "“Unless” means “if not”.", E),
    ("Hardly and when", "Hardly had we sat down ___ the lights went out.", "when", ["than", "then", "but"], "“Hardly” pairs with “when”, and “no sooner” with “than”.", H),
    ("No sooner and than", "No sooner did the bell ring ___ the class ran out.", "than", ["when", "then", "as"], "“No sooner” pairs with “than”.", M),
    ("Look forward to", "I look forward to ___ you.", "meeting", ["meet", "met", "be meeting"], "This “to” is a preposition, so the -ing form follows.", M),
    ("Used to it", "She is used to ___ early.", "waking up", ["wake up", "woke up", "woken up"], "“Be used to” means to be accustomed to, and takes the -ing form.", M),
    ("Prefer to", "I prefer tea ___ coffee.", "to", ["than", "over than", "from"], "“Prefer” is followed by “to”.", E),
    ("Whose", "The student ___ laptop broke borrowed mine.", "whose", ["who's", "whom", "which"], "“Whose” shows ownership. “Who's” means “who is”.", E),
    ("Had known", "If I ___ about the test, I would have studied.", "had known", ["knew", "have known", "would know"], "A past event that did not happen: “if … had …, … would have …”.", M),
]  # fmt: skip
_CORRECT = [
    ("Either and or", "Either the manager or the clerks are responsible.", ["Either the manager or the clerks is responsible.", "Either the manager nor the clerks are responsible.", "Either the manager and the clerks are responsible."], "With “either … or”, the verb agrees with the nearer noun, “clerks”.", M),
    ("Along with", "The captain, along with the players, is here.", ["The captain, along with the players, are here.", "The captain along with players are here.", "The captain, along with the players, were here."], "“Along with” does not change the subject. The captain is one person.", M),
    ("News is", "The news is good today.", ["The news are good today.", "The new is good today.", "The news were good today."], "“News” looks plural but takes a singular verb.", E),
    ("Better than ever", "This phone is better than that one.", ["This phone is more better than that one.", "This phone is best than that one.", "This phone is gooder than that one."], "“Better” already compares, so it needs no “more”.", E),
    ("Among the best", "He is one of the best players in the team.", ["He is one of the best player in the team.", "He is one of best players in the team.", "He is one of the better player in the team."], "“One of the” is followed by a plural noun.", E),
    ("Discuss it", "We discussed the plan.", ["We discussed about the plan.", "We discussed on the plan.", "We were discussed the plan."], "“Discuss” takes its object directly, without “about”.", M),
    ("Advice", "She gave me some good advice.", ["She gave me a good advice.", "She gave me some good advices.", "She gave me many good advice."], "“Advice” cannot be counted, so it has no plural and no “a”.", E),
    ("Asked a question", "He asked me where I lived.", ["He asked me where did I live.", "He asked me where do I live.", "He asked to me where I lived."], "A reported question uses normal word order and moves the verb into the past.", M),
    ("Said that", "She said that she was tired.", ["She said me that she was tired.", "She told that she was tired.", "She said to that she was tired."], "You tell someone, but you say something.", M),
    ("Not only but also", "He not only sings but also dances.", ["He not only sings but also dance.", "He not only sing but also dances.", "He not only sings but dances also too."], "Both halves must have the same form: “sings” and “dances”.", M),
    ("Parallel list", "She likes reading, swimming and cooking.", ["She likes reading, swimming and to cook.", "She likes to read, swimming and cooking.", "She likes reading, to swim and cooking."], "Items in a list should have the same form.", E),
    ("Past with ago", "They left two hours ago.", ["They have left two hours ago.", "They had left since two hours.", "They are left two hours ago."], "“Ago” goes with the simple past.", E),
    ("Written by the team", "The report was written by the team.", ["The report was wrote by the team.", "The report written by the team was.", "The report has wrote by the team."], "The passive needs “was” and the third form, “written”.", E),
    ("Everyone has", "Everyone has submitted the form.", ["Everyone have submitted the form.", "Everyone are submitted the form.", "Everyone having submitted the form."], "“Everyone” is singular.", E),
    ("Will and when", "I will call you when I reach home.", ["I will call you when I will reach home.", "I call you when I will reach home.", "I will call you when I reached home."], "After “when”, the present is used to talk about the future.", M),
]  # fmt: skip
_IDIOMS = [
    ("once in a blue moon", "Very rarely", ["Every night", "Without warning", "In secret"], E),
    ("a piece of cake", "Something very easy", ["A small reward", "A tasty meal", "A shared job"], E),
    ("to bite the bullet", "To face something hard with courage", ["To start a fight", "To eat quickly", "To speak rudely"], M),
    ("to let the cat out of the bag", "To reveal a secret", ["To set someone free", "To cause a mess", "To lose a chance"], E),
    ("to burn the midnight oil", "To work late into the night", ["To waste money", "To cause an accident", "To cook a late meal"], E),
    ("to beat around the bush", "To avoid the main point", ["To work in a garden", "To win easily", "To search everywhere"], E),
    ("a blessing in disguise", "Something bad that turns out well", ["A hidden enemy", "A gift from a stranger", "A costly mistake"], E),
    ("to cut corners", "To do something badly to save time or money", ["To drive too fast", "To take a short walk", "To share equally"], M),
    ("to be on the same page", "To agree about something", ["To read together", "To work alone", "To be equally tired"], E),
    ("the ball is in your court", "It is your turn to act", ["You have won", "You must stop", "You are in trouble"], M),
]  # fmt: skip
_ONE_WORD = [
    ("a person who can speak two languages", "Bilingual", ["Linguist", "Translator", "Bilateral"], "“Bi” means two and “lingual” refers to language.", E),
    ("something that cannot be avoided", "Inevitable", ["Invisible", "Incredible", "Invincible"], "“Invincible” means impossible to beat.", E),
    ("handwriting that cannot be read", "Illegible", ["Ineligible", "Illiterate", "Illegal"], "“Ineligible” means not allowed to take part.", M),
    ("a person who knows everything", "Omniscient", ["Omnipresent", "Omnivorous", "Optimist"], "“Omni” means all, and “scient” is about knowing.", H),
    ("a speech given without preparation", "Impromptu", ["Rehearsed", "Improper", "Fluent"], "Many group rounds include an impromptu talk.", M),
    ("a person who pretends to be better than they are", "Hypocrite", ["Critic", "Optimist", "Pessimist"], "A hypocrite says one thing and does another.", M),
    ("a government by the people", "Democracy", ["Monarchy", "Autocracy", "Anarchy"], "Autocracy is rule by one person with full power.", E),
    ("a life story written by the person who lived it", "Autobiography", ["Biography", "Bibliography", "Autograph"], "A biography is written by someone else.", E),
]  # fmt: skip
_SPELLING = [
    ("accommodate", ["accomodate", "acommodate", "accommadate"], "Two c's and two m's."),
    ("occurrence", ["occurence", "ocurrence", "occurrance"], "Two c's, two r's, and it ends in -ence."),
    ("separate", ["seperate", "separete", "saperate"], "There is “a rat” in the middle of “separate”."),
    ("definitely", ["definately", "definitly", "defiantly"], "It comes from “finite”. “Defiantly” is another word."),
    ("privilege", ["priviledge", "privelege", "privilage"], "There is no d."),
    ("maintenance", ["maintainance", "maintenence", "maintanance"], "The verb is “maintain”, but the noun has -ten-."),
]  # fmt: skip
_PASSAGES = [
    (
        "“Remote work saves travel time, and many employees say they get more done at home. Managers, however, report that new staff learn more slowly when they rarely meet their team. Some firms now ask new staff to come in for three months and let everyone else choose.”",
        [
            ("Remote work: the worry", "What do managers worry about?", "New staff learn more slowly", ["Employees waste time at home", "Travel costs too much", "Teams meet too often"], "The second sentence gives the managers' concern.", E),
            ("Remote work: the answer", "How do some firms respond?", "They treat new and experienced staff differently", ["They end remote work", "They let everyone choose", "They cut travel payments"], "New staff come in for three months, while others choose.", M),
            ("Remote work: the title", "Which title suits the passage best?", "Working from home: good, but not for everyone at first", ["Why offices should close", "Managers who dislike change", "How to travel less"], "A good title covers both the gains and the concern.", M),
        ],
    ),
    (
        "“When the city made buses free, car use hardly changed. Most new passengers had walked or cycled before. Two years later the city added bus lanes and more frequent services, and only then did car traffic begin to fall.”",
        [
            ("Free buses: who came", "Who were most of the new passengers at first?", "People who used to walk or cycle", ["People who used to drive", "Visitors from other cities", "Students"], "The second sentence says so directly.", E),
            ("Free buses: the lesson", "What does the passage suggest?", "Better service moved drivers more than free tickets did", ["Free buses always cut traffic", "Drivers do not know about buses", "Bus lanes cost too much"], "Traffic fell only after lanes and frequent buses were added.", M),
            ("Free buses: a word", "What does “only then” stress in the last sentence?", "The change did not come earlier", ["The change was small", "The change was planned", "The change was a mistake"], "It ties the fall in traffic to the later step.", M),
        ],
    ),
    (
        "“Honeybees tell each other where food is by dancing. The angle of the dance shows the direction from the sun, and its length shows the distance. A bee that has found nothing worth the trip simply does not dance.”",
        [
            ("Bees: the angle", "What does the angle of the dance show?", "The direction of the food", ["The distance to the food", "The kind of flower", "The danger nearby"], "Angle gives direction, and length gives distance.", E),
            ("Bees: no dance", "Why might a returning bee not dance?", "It found no good food", ["It is too tired", "It has lost its way", "The sun has set"], "The last sentence explains it.", E),
        ],
    ),
    (
        "“The new test was meant to be fairer, since every student saw the same questions. Yet students from schools with coaching did even better than before. The questions were equal; the preparation was not.”",
        [
            ("Fair test: main point", "What is the main point?", "Equal questions do not make a test fair by themselves", ["Coaching should be banned", "The test was too easy", "All students prepared equally"], "The last sentence sets equal questions against unequal preparation.", M),
            ("Fair test: the tone", "What is the writer's attitude to the new test?", "Critical", ["Admiring", "Amused", "Indifferent"], "“Yet” and the last sentence show that it did not do what it promised.", M),
        ],
    ),
]
_ORDER = [
    ("Ordering: making tea", ["She poured it into two cups", "First, Leela boiled the water", "Then she added the leaves and let them stand"], "Q, R, P", ["P, Q, R", "R, Q, P", "Q, P, R"], "“First” opens and “then” follows. Pouring comes last.", E),
    ("Ordering: a fix", ["That change broke the login page", "The team undid it within ten minutes", "On Monday a small change went live"], "R, P, Q", ["P, R, Q", "Q, R, P", "R, Q, P"], "“That change” needs a change to point to, and “undid it” comes after the problem.", M),
    ("Ordering: a river town", ["As a result, many families moved away", "The river changed its course in 1950", "Without water, the farms failed"], "Q, R, P", ["Q, P, R", "R, P, Q", "P, Q, R"], "The river moves, the farms fail, and then people leave “as a result”.", M),
    ("Ordering: a new habit", ["Within a month she no longer needed the alarm", "At first she set an alarm every morning", "Nila wanted to start running"], "R, Q, P", ["Q, R, P", "P, Q, R", "R, P, Q"], "Her name comes first, and “she” follows. “At first” comes before “within a month”.", E),
]  # fmt: skip


def _pqr(parts: list[str]) -> str:
    return " ".join(f"({letter}) {part}." for letter, part in zip("PQR", parts, strict=True))


VERBAL_ROWS: list[Row] = [
    *((V, f"Meaning of {w}", lv, f"What does “{w}” mean?", a, x, why) for w, a, x, why, lv in _MEANINGS),
    *((V, f"Opposite of {w}", lv, f"What is the opposite of “{w}”?", a, x, why) for w, a, x, why, lv in _OPPOSITES),
    *((V, t, lv, f"Fill in the blank: {p}", a, x, why) for t, p, a, x, why, lv in _BLANKS),
    *((V, t, lv, "Choose the correct sentence.", a, x, why) for t, a, x, why, lv in _CORRECT),
    *((V, f"Idiom: {i}", lv, f"What does “{i}” mean?", a, x, f"The words are not meant literally. It means: {a[0].lower()}{a[1:]}.") for i, a, x, lv in _IDIOMS),
    *((V, f"One word: {a.lower()}", lv, f"Which one word means “{p}”?", a, x, why) for p, a, x, why, lv in _ONE_WORD),
    *((V, f"Spelling {n}", E, "Which word is spelled correctly?", a, x, why) for n, (a, x, why) in enumerate(_SPELLING, 1)),
    *((V, t, lv, f"{passage} {ask}", a, x, why) for passage, asks in _PASSAGES for t, ask, a, x, why, lv in asks),
    *((V, t, lv, f"Put these in order: {_pqr(parts)}", a, x, why) for t, parts, a, x, why, lv in _ORDER),
]  # fmt: skip

_DATA = ["Statement 1 alone is enough", "Statement 2 alone is enough", "Both are needed together", "Each one alone is enough", "Even both are not enough"]


def _enough(title: str, level, ask: str, one: str, two: str, right: int, why: str) -> Row:
    wrong = [choice for i, choice in enumerate(_DATA) if i != right]
    # Drop the furthest choice so that four remain, keeping the tempting ones.
    wrong.pop(4 - 1 if right != 4 else 3)
    return L, title, level, f"{ask} (1) {one} (2) {two} What do you need?", _DATA[right], wrong, why


REASONING_ROWS: list[Row] = [
    _enough("Enough for the price", E, "What does one pen cost?", "Three pens cost ₹45.", "A pen costs ₹5 less than a pencil.", 0, "45 ÷ 3 = 15. Statement 2 needs the price of a pencil."),
    _enough("Enough for the speed", M, "What is the car's average speed?", "It travelled 120 km.", "The trip took 2.5 hours.", 2, "Speed is distance divided by time, so both are needed: 48 km/h."),
    _enough("Enough for the taller one", M, "Is Amit taller than Bina?", "Bina is taller than Charu.", "Charu is taller than Amit.", 2, "Together: Bina, Charu, Amit from the tallest. The answer is a certain “no”, and that is enough."),
    _enough("Enough for the total", M, "How many students are in the class?", "Forty per cent of them are girls.", "There are 6 more boys than girls.", 2, "Boys are 60% and girls 40%, so the gap of 20% is 6 students and the class has 30."),
    _enough("Enough for x", H, "What is the value of x?", "x² = 49.", "x is a negative number.", 2, "Statement 1 allows 7 and −7. Statement 2 picks −7."),
    _enough("Enough for the remainder", H, "What is the remainder when n is divided by 4?", "n leaves 3 when divided by 8.", "n is odd.", 0, "8 is a multiple of 4, so n leaves 3. An odd number could leave 1 or 3."),
    _enough("Not enough for the ages", M, "How old is Farah?", "Farah is twice as old as Gopal.", "The ratio of Farah's age to Gopal's is 2:1.", 4, "Both statements say the same thing, and neither gives an actual age."),
    _enough("Enough for the winner", E, "Who won the election between Uma and Vir?", "Uma got 60% of the votes.", "Vir got 40% of the votes.", 3, "There were two candidates, so either share tells you the other."),
    (L, "Ladder and steps", E, "Page is to book as step is to what?", "Staircase", ["Shoe", "Walk", "Floor"], "A book is made of pages, and a staircase of steps."),
    (L, "Tool and worker", E, "Scalpel is to surgeon as chisel is to what?", "Sculptor", ["Marble", "Hammer", "Statue"], "Each is a tool and the person who uses it."),
    (L, "Cause and effect pair", M, "Drought is to famine as spark is to what?", "Fire", ["Wire", "Water", "Light bulb"], "The first can cause the second."),
    (L, "Degree of feeling", M, "Warm is to hot as cool is to what?", "Cold", ["Fan", "Mild", "Weather"], "The second word is a stronger form of the first."),
    (L, "Four words, one stranger", E, "Which one does not belong with the others?", "Violin", ["Flute", "Trumpet", "Whistle"], "The others are blown. A violin has strings."),
    (L, "Three of one kind", E, "Which one does not belong with the others?", "Python the snake", ["Java the language", "Ruby the language", "Swift the language"], "The others are programming languages."),
    (L, "Shapes with corners", E, "Which one does not belong with the others?", "Circle", ["Triangle", "Square", "Pentagon"], "A circle has no corners or straight sides."),
    (L, "Uncle or cousin", M, "Pointing to a photo, Ravi says, “She is the daughter of my grandfather's only son.” How is she related to Ravi, whose father is that son?", "Sister", ["Cousin", "Aunt", "Mother"], "Ravi's father is the only son, so she is his daughter and Ravi's sister."),
    (L, "Family of four", M, "P is the brother of Q. Q is the mother of R. S is the father of R. How is P related to S?", "Brother-in-law", ["Brother", "Uncle", "Father-in-law"], "Q and S are R's parents. P is Q's brother, so P is S's brother-in-law."),
    (L, "Counting generations", H, "A is the father of B. C is the daughter of B. D is the brother of C. How is A related to D?", "Grandfather", ["Father", "Uncle", "Great-grandfather"], "C and D are both children of B, and A is B's father."),
    (L, "Mother's brother", E, "Tara's mother has one brother, Omar. Omar has a son, Zain. How are Tara and Zain related?", "Cousins", ["Brother and sister", "Aunt and nephew", "Uncle and niece"], "The children of a brother and a sister are cousins."),
    (L, "Assumption in an advert", M, "An advert says, “Learn to code in 30 days and change your career.” What does it assume?", "Coding skills can help people change careers", ["Everyone wants to be a programmer", "Thirty days is enough for any skill", "Other careers are bad"], "The promise only makes sense if knowing how to code can lead to a new career."),
    (L, "Strong or weak argument", M, "Should colleges end written exams? Which is the strongest argument for keeping them?", "They test every student under the same conditions", ["They have always been held", "Students dislike them", "Exam halls already exist"], "A strong argument gives a relevant reason. “We have always done it” is not one."),
    (L, "What to do first", E, "A website goes down during a sale. What is the best first step?", "Get it running again, then look for the cause", ["Find out who is to blame", "End the sale for good", "Wait for complaints"], "Limit the damage first. The cause can be studied once users are served."),
    (L, "A hasty conclusion", M, "“Two students from that college were rude, so its students are rude.” What is wrong?", "It judges a whole group from very few cases", ["It repeats its conclusion as a reason", "It confuses cause and effect", "Nothing is wrong"], "Two people say little about thousands."),
    (L, "After, so because", H, "“I wore my red shirt and we won, so the shirt brings luck.” What is the mistake?", "It treats what came before as the cause", ["It uses a word in two senses", "It attacks a person", "It leaves out the score"], "One thing following another does not mean that it was caused by it."),
    (L, "What would weaken it", H, "“Sales rose after we changed the logo, so the logo caused it.” Which fact weakens this most?", "Prices were cut by half in the same week", ["The logo cost a lot of money", "Some people liked the old logo", "Sales are counted every week"], "The price cut is another likely cause of the rise."),
    (L, "If it rains", M, "“If it rains, the match is cancelled.” The match was not cancelled. What must be true?", "It did not rain", ["It rained", "It may have rained", "The match was delayed"], "Rain would have cancelled it, so there was no rain."),
    (L, "Turning a rule around", H, "“If a number is divisible by 6, it is even.” A number is even. What must be true?", "It may or may not be divisible by 6", ["It is divisible by 6", "It is not divisible by 6", "It is divisible by 3"], "The rule works in one direction only: 6 fits, but 4 does not."),
]  # fmt: skip

ROWS = [*VERBAL_ROWS, *REASONING_ROWS]
