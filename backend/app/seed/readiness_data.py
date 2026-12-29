from app.core.enums import ReadinessDimension as D

TARGET_PROFILE_DISCLAIMER = (
    "SkillLens target profiles are internal readiness models, not official "
    "company hiring requirements."
)


def _req(
    dimension: D, min_score: str, weight: str, *, critical: bool = False, confidence: str = "0.5000"
) -> dict:
    return {
        "dimension": dimension.value,
        "skill_slug": None,
        "min_score": min_score,
        "min_confidence": confidence,
        "weight": weight,
        "is_critical": critical,
    }


# Weights in each profile add up to 1.
TARGET_PROFILES = [
    {
        "slug": "product-sde",
        "name": "Product SDE",
        "description": "Product companies. Coding rounds decide most of it, then CS fundamentals.",
        "is_system": True,
        "sort_order": 10,
        "requirements": [
            _req(D.DSA, "0.7000", "0.4000", critical=True, confidence="0.5500"),
            _req(D.CORE_CS, "0.6000", "0.2500", critical=True),
            _req(D.PROJECTS, "0.6000", "0.1500"),
            _req(D.INTERVIEW, "0.6000", "0.1000"),
            _req(D.APTITUDE, "0.5000", "0.0500"),
            _req(D.PROFILE, "0.7000", "0.0500"),
        ],
    },
    {
        "slug": "service-sde",
        "name": "Service & mass hiring",
        "description": (
            "Large campus drives. An aptitude test filters most candidates before any interview."
        ),
        "is_system": True,
        "sort_order": 20,
        "requirements": [
            _req(D.APTITUDE, "0.6500", "0.3000", critical=True),
            _req(D.CORE_CS, "0.6000", "0.2500", critical=True),
            _req(D.INTERVIEW, "0.6000", "0.1500"),
            _req(D.DSA, "0.5000", "0.1500"),
            _req(D.PROJECTS, "0.5000", "0.1000"),
            _req(D.PROFILE, "0.7000", "0.0500"),
        ],
    },
    {
        "slug": "startup-fullstack",
        "name": "Startup engineer",
        "description": "Small teams. What you have built matters most, backed by solid coding.",
        "is_system": True,
        "sort_order": 30,
        "requirements": [
            _req(D.PROJECTS, "0.7500", "0.3500"),
            _req(D.DSA, "0.6000", "0.2500", critical=True),
            _req(D.CORE_CS, "0.6000", "0.1500"),
            _req(D.INTERVIEW, "0.6000", "0.1500"),
            _req(D.PROFILE, "0.8000", "0.1000"),
        ],
    },
]
