"""Timed mock tests. Sections name skills; questions come from the bank, unseen first.

Cut-offs are SkillLens practice bars. Companies do not publish theirs. The full TCS test follows
the reported 2026 pattern (65 questions in 75 minutes, 15 in 25 and two problems in 90), and the
Amazon one the length on its own hiring pages. The other company tests are practice shapes.
"""

# ruff: noqa: E501

from app.seed.companies import COMPANIES, COMPANY_BY_SLUG

APTITUDE = ("quantitative", "logical-reasoning", "verbal-ability")
CS = ("sql-basics", "sql-joins", "operating-systems", "computer-networks", "oop", "normalization")
DSA = (
    "arrays",
    "hashing",
    "two-pointers",
    "sliding-window",
    "linked-lists",
    "stack",
    "trees",
    "graphs",
    "binary-search",
    "dynamic-programming",
)


# What a pass needs in each kind of section, as a share of its marks.
CUTOFFS = {"aptitude": 0.6, "core_cs": 0.6, "dsa": 0.6}
# One problem of two is often enough in mass hiring. Elsewhere it rarely is.
CODING_CUTOFF, MASS_CODING_CUTOFF = 0.7, 0.5


def _quiz(dimension: str, skills: tuple[str, ...], count: int) -> dict:
    return {
        "kind": "quiz",
        "dimension": dimension,
        "skills": skills,
        "count": count,
        "cutoff": CUTOFFS[dimension],
    }


def _coding(
    skills: tuple[str, ...],
    levels: tuple[str, ...],
    *,
    dimension: str = "dsa",
    cutoff: float = CODING_CUTOFF,
) -> dict:
    """One problem for each level, in that order. Marks are the share of tests passed."""
    return {
        "kind": "coding",
        "dimension": dimension,
        "skills": skills,
        "levels": levels,
        "count": len(levels),
        "cutoff": cutoff,
    }


def _mock(key: str, name: str, minutes: int, summary: str, sections: list, company=None) -> dict:
    return {
        "key": key,
        "name": name,
        "minutes": minutes,
        "summary": summary,
        "sections": sections,
        "company": company,
    }


ALL_DSA = (*DSA, "prefix-sum", "queue", "intervals", "greedy")

MOCKS = [
    _mock(
        "full-length",
        "Full online test",
        90,
        "Aptitude, core CS and two coding problems in one sitting. Take one every week or two.",
        [
            _quiz("aptitude", APTITUDE, 16),
            _quiz("core_cs", CS, 10),
            _quiz("dsa", DSA, 6),
            _coding(ALL_DSA, ("easy", "medium"), cutoff=MASS_CODING_CUTOFF),
        ],
    ),
    _mock(
        "coding-round",
        "Coding round",
        60,
        "Two problems, one hour. Partial marks for each test you pass.",
        [_coding(ALL_DSA, ("easy", "medium"))],
    ),
    _mock(
        "service-screening",
        "Service company screening",
        30,
        "Mostly aptitude, with some computer science. The shape of most mass hiring tests.",
        [_quiz("aptitude", APTITUDE, 18), _quiz("core_cs", CS, 7), _quiz("dsa", DSA, 5)],
    ),
    _mock(
        "product-screening",
        "Product company screening",
        25,
        "Data structures and computer science at speed, like the first online round.",
        [_quiz("dsa", DSA, 13), _quiz("core_cs", CS, 9)],
    ),
    _mock(
        "aptitude-sprint",
        "Aptitude sprint",
        15,
        "Fifteen questions in fifteen minutes. Trains you to skip and move on.",
        [_quiz("aptitude", APTITUDE, 15)],
    ),
    _mock(
        "core-cs-check",
        "Core CS check",
        15,
        "Databases, operating systems, networks and OOP: the usual technical interview topics.",
        [_quiz("core_cs", (*CS, "indexing", "transactions"), 16)],
    ),
]

SQL = ("sql-basics", "sql-joins")


def _by_weight(company: dict, wanted: tuple[str, ...]) -> tuple[str, ...]:
    weights = company["weights"]
    return tuple(sorted((slug for slug in wanted if slug in weights), key=lambda s: -weights[s]))


def _company_mock(company: dict) -> dict:
    """A practice test in the shape that company's online round usually takes."""
    aptitude = _by_weight(company, APTITUDE)
    cs = _by_weight(company, (*CS, "indexing", "transactions"))
    dsa = _by_weight(company, ALL_DSA)
    kind = company["kind"]
    if kind == "Service":
        minutes, summary = 75, "Aptitude and core CS first, then an easy and a medium problem."
        sections = [_quiz("aptitude", aptitude, 18), _quiz("core_cs", cs, 8)]
        sections.append(_coding(ALL_DSA, ("easy", "medium"), cutoff=MASS_CODING_CUTOFF))
    elif kind == "Startup":
        minutes, summary = 60, "One coding problem, one SQL query and questions on the basics."
        sections = [
            _quiz("core_cs", cs, 10),
            _coding(dsa, ("easy",)),
            _coding(SQL, ("medium",), dimension="core_cs"),
        ]
    else:
        minutes, summary = 85, "Two medium problems, then quick questions on theory."
        sections = [_coding(dsa, ("medium", "medium")), _quiz("dsa", dsa, 8)]
        if cs:
            sections.append(_quiz("core_cs", cs, 6))
        if aptitude:
            sections.append(_quiz("aptitude", aptitude, 6))
    return _mock(
        f"company-{company['slug']}",
        f"{company['name']}-style test",
        minutes,
        summary,
        sections,
        company["slug"],
    )


AMAZON = COMPANY_BY_SLUG["amazon"]
# Lengths that could be checked replace the general shape.
CHECKED = {
    "amazon": _mock(
        "company-amazon",
        "Amazon-style test",
        90,
        "Two problems in 90 minutes, as in the real coding part. The work-style survey is left out.",
        [_coding(_by_weight(AMAZON, ALL_DSA), ("medium", "medium"))],
        "amazon",
    )
}
TCS_FULL = _mock(
    "company-tcs-full",
    "TCS-style test, full length",
    190,
    "80 aptitude questions and two coding problems in 190 minutes, like the whole NQT. The real one times each part separately: aim to finish the questions in 100 minutes.",
    [
        _quiz("aptitude", APTITUDE, 80),
        _coding(ALL_DSA, ("easy", "medium"), cutoff=MASS_CODING_CUTOFF),
    ],
    "tcs",
)

for _company in COMPANIES:
    MOCKS.append(CHECKED.get(_company["slug"]) or _company_mock(_company))
    if _company["slug"] == "tcs":
        MOCKS.append(TCS_FULL)
MOCK_BY_KEY = {item["key"]: item for item in MOCKS}
