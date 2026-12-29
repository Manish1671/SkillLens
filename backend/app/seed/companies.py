"""Company tracks: how the process usually looks and which skills to weight.

Rounds change every season and by campus, so these are study guides, not official rules.
"""

# ruff: noqa: E501

COMPANY_NOTE = (
    "Rounds are what candidates commonly describe. They change by year, role and campus, so "
    "check the official notice before your test. SkillLens is not linked to these companies."
)

DSA_CORE = [
    "arrays",
    "hashing",
    "two-pointers",
    "sliding-window",
    "trees",
    "graphs",
    "binary-search",
    "dynamic-programming",
]
CS_CORE = ["sql-basics", "sql-joins", "operating-systems", "computer-networks", "oop"]
APTITUDE = ["quantitative", "logical-reasoning", "verbal-ability"]


def _c(slug, name, kind, summary, rounds, skills, tips, *, projects=1, interview=1) -> dict:
    return {
        "slug": slug,
        "name": name,
        "kind": kind,
        "summary": summary,
        "rounds": [{"name": title, "detail": detail} for title, detail in rounds],
        # skill slug -> weight; "projects" and "interview" use those whole areas.
        "weights": {**skills, "projects": projects, "interview": interview},
        "tips": tips,
    }


def _w(**groups) -> dict[str, int]:
    names = {"dsa": DSA_CORE, "cs": CS_CORE, "apt": APTITUDE}
    return {slug: weight for key, weight in groups.items() for slug in names[key]}


COMPANIES = [
    _c(
        "tcs",
        "TCS",
        "Service",
        "One national test decides which band you interview for. Aptitude first, then coding.",
        [
            (
                "TCS NQT",
                "Numerical, verbal and reasoning sections, then advanced aptitude and coding problems.",
            ),
            (
                "Technical interview",
                "Projects, one language in depth, SQL and basic data structures.",
            ),
            ("Managerial and HR", "Location, shifts and why TCS. Often in the same sitting."),
        ],
        {**_w(apt=3, cs=2), "arrays": 2, "hashing": 1, "linked-lists": 1},
        [
            "The coding section separates the higher bands from the standard offer",
            "Practise full-length timed aptitude, not single questions",
            "Be ready to write a simple SQL query on paper",
        ],
    ),
    _c(
        "infosys",
        "Infosys",
        "Service",
        "Standard roles test aptitude and pseudocode. Specialist roles are decided by a harder coding round.",
        [
            ("Online test", "Quantitative, reasoning, verbal, pseudocode and puzzles."),
            (
                "Coding round (specialist roles)",
                "A few problems of rising difficulty, up to dynamic programming and greedy.",
            ),
            ("Interview", "Projects, OOP, DBMS and communication."),
        ],
        {**_w(apt=3, cs=2), "arrays": 2, "greedy": 2, "dynamic-programming": 2},
        [
            "Trace loops and recursion by hand for the pseudocode section",
            "For specialist roles, practise greedy and DP",
            "Keep project answers under two minutes",
        ],
    ),
    _c(
        "wipro",
        "Wipro",
        "Service",
        "Aptitude, a written task and coding, followed by one combined interview.",
        [
            ("Online assessment", "Aptitude, reasoning and verbal ability."),
            ("Written communication", "A short essay marked for grammar and structure."),
            ("Coding", "Two basic to medium problems."),
            ("Interview", "Technical and HR, usually together."),
        ],
        {**_w(apt=3, cs=2), "arrays": 2, "hashing": 1},
        [
            "Write one timed 200-word essay a week",
            "Get basic array and string problems fully correct",
        ],
    ),
    _c(
        "accenture",
        "Accenture",
        "Service",
        "Elimination stages one after another. Speed matters more than depth.",
        [
            (
                "Cognitive and technical test",
                "Reasoning, English, pseudocode, networking and cloud basics.",
            ),
            ("Coding", "Two problems in the language you choose."),
            ("Communication assessment", "Spoken English, marked automatically."),
            ("Interview", "Projects and behaviour."),
        ],
        {**_w(apt=3, cs=2), "arrays": 2},
        [
            "Revise networking and cloud basics for the technical section",
            "Read aloud for ten minutes a day before the communication round",
        ],
        interview=2,
    ),
    _c(
        "cognizant",
        "Cognizant",
        "Service",
        "Tracks differ by coding level, from GenC to GenC Next.",
        [
            (
                "Aptitude and communication",
                "Quantitative, reasoning and spoken or written English.",
            ),
            ("Technical assessment", "Coding, SQL and web basics that depend on the track."),
            ("Interview", "Projects, OOP and DBMS."),
        ],
        {**_w(apt=3, cs=2), "sql-basics": 3, "sql-joins": 3, "arrays": 2},
        [
            "SQL is tested more here than at similar companies",
            "Know every line of the project on your resume",
        ],
    ),
    _c(
        "capgemini",
        "Capgemini",
        "Service",
        "Known for pseudocode questions and game-based reasoning.",
        [
            ("Pseudocode test", "Predict output and find errors."),
            ("English test", "Reading and grammar."),
            ("Game-based aptitude", "Short puzzle games on memory, logic and planning."),
            ("Interview", "Technical and HR."),
        ],
        {**_w(apt=3, cs=2), "arrays": 1, "stack": 1},
        [
            "Practise tracing recursion, bit operations and nested loops",
            "Play grid and deduction puzzles against a clock",
        ],
    ),
    _c(
        "zoho",
        "Zoho",
        "Product",
        "Long hands-on programming rounds. No emphasis on theory or college.",
        [
            ("Written round", "Aptitude and predicting the output of programs."),
            (
                "Programming round",
                "Several problems solved on a computer, patterns to matrices to strings.",
            ),
            (
                "Advanced programming",
                "Build a small console application, such as a booking system.",
            ),
            ("Technical and HR", "Your code, your choices and your projects."),
        ],
        {
            "arrays": 3,
            "hashing": 2,
            "linked-lists": 2,
            "stack": 1,
            "oop": 3,
            "quantitative": 1,
            "logical-reasoning": 1,
            "sql-basics": 1,
        },
        [
            "Practise building a console app in three hours, with clean classes",
            "Solve matrix and string problems without library helpers",
        ],
        projects=2,
    ),
    _c(
        "amazon",
        "Amazon",
        "Product",
        "Medium coding problems plus behaviour, judged against its Leadership Principles.",
        [
            ("Online assessment", "Two coding problems and a work-style survey."),
            (
                "Coding interviews",
                "Two or three rounds, each with coding and behavioural questions.",
            ),
            ("Bar raiser", "A senior interviewer from another team checks the overall bar."),
        ],
        {**_w(dsa=3), "stack": 2, "queue": 2, "oop": 1, "operating-systems": 1},
        [
            "Prepare two stories for each major Leadership Principle, with numbers",
            "Trees, graphs and heaps come up often",
            "Talk through the brute force before improving it",
        ],
        interview=3,
    ),
    _c(
        "microsoft",
        "Microsoft",
        "Product",
        "Coding with clean code and edge cases, and some computer science depth.",
        [
            ("Online assessment", "Two or three coding problems."),
            ("Technical interviews", "Data structures, code quality and a little design."),
            ("Final round", "Projects, motivation and a harder problem."),
        ],
        {**_w(dsa=3), "linked-lists": 3, "operating-systems": 2, "oop": 2, "sql-basics": 1},
        [
            "Test your own code aloud before saying it is finished",
            "Linked lists, trees and strings are common",
        ],
        interview=2,
    ),
    _c(
        "google",
        "Google",
        "Product",
        "The hardest algorithm rounds here. Reasoning counts as much as the answer.",
        [
            ("Online assessment", "Two problems, often graphs or dynamic programming."),
            (
                "Coding interviews",
                "Several rounds in a shared document, with follow-ups that change the problem.",
            ),
            ("Googleyness", "How you work with others and handle uncertainty."),
        ],
        {
            **_w(dsa=3),
            "graphs": 4,
            "dynamic-programming": 4,
            "greedy": 2,
            "intervals": 2,
            "prefix-sum": 2,
        },
        [
            "Practise in a plain document without autocomplete",
            "Always state time and space before being asked",
            "Do contests: they train you for unseen problems",
        ],
        interview=2,
    ),
    _c(
        "flipkart",
        "Flipkart",
        "Product",
        "A machine coding round sets it apart: working, extensible code in about ninety minutes.",
        [
            ("Online coding round", "Three problems, medium to hard."),
            ("Machine coding", "Design and build a small system with clean classes."),
            ("Problem solving", "Data structures and algorithms."),
            ("Hiring manager", "Projects and behaviour."),
        ],
        {**_w(dsa=3), "oop": 4, "greedy": 2, "sql-basics": 1},
        [
            "Build splitwise, a parking lot and a cache from scratch, timed",
            "Leave time to demonstrate a working main function",
        ],
        projects=2,
    ),
    _c(
        "adobe",
        "Adobe",
        "Product",
        "Coding with strong computer science questions.",
        [
            ("Online test", "Aptitude, computer science questions and coding."),
            ("Technical interviews", "Data structures, OOP, operating systems and puzzles."),
            ("Director or HR round", "Projects and motivation."),
        ],
        {**_w(dsa=2, cs=2), "linked-lists": 2, "stack": 2, "logical-reasoning": 1},
        [
            "Revise operating systems and OOP as seriously as DSA",
            "Know memory layout and pointers if you use C or C++",
        ],
    ),
    _c(
        "goldman-sachs",
        "Goldman Sachs",
        "Finance",
        "Maths, coding and computer science in one test, then several technical rounds.",
        [
            ("Aptitude and technical test", "Quantitative, computer science and coding."),
            ("CoderPad interview", "Live coding, usually two problems."),
            ("Super day", "Back-to-back interviews on data structures, systems and behaviour."),
        ],
        {**_w(dsa=3, cs=2), "quantitative": 3},
        [
            "Practise probability and expected value",
            "Be ready to explain hash maps and concurrency in depth",
        ],
        interview=2,
    ),
    _c(
        "startup",
        "Early-stage startup",
        "Startup",
        "Your projects are the interview. Expect a take-home task and a deep walk through your code.",
        [
            ("Screening call", "What you have built and why."),
            ("Take-home or live build", "A small feature in a real stack."),
            ("Technical deep dive", "Your code, trade-offs and database design."),
            ("Founder chat", "Ownership, speed and fit."),
        ],
        {
            "arrays": 1,
            "hashing": 2,
            "trees": 1,
            "sql-basics": 2,
            "sql-joins": 2,
            "indexing": 2,
            "computer-networks": 2,
            "oop": 1,
        },
        [
            "Have one deployed project with real users, even ten",
            "Write a README that a stranger can follow",
            "Ask what the team shipped last month",
        ],
        projects=5,
        interview=2,
    ),
]
COMPANY_BY_SLUG = {item["slug"]: item for item in COMPANIES}
