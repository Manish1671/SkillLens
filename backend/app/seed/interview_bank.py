"""Interview practice questions. Learners write, rehearse and rate their own answers."""

# ruff: noqa: E501

INTERVIEW_CATEGORIES = [
    {"key": "hr", "name": "HR & behavioural"},
    {"key": "project", "name": "Project deep dive"},
    {"key": "technical", "name": "Core CS out loud"},
    {"key": "design", "name": "Design basics"},
]


def _q(slug: str, category: str, question: str, looking_for: str, tips: list[str]) -> dict:
    return {
        "slug": slug,
        "category": category,
        "question": question,
        "looking_for": looking_for,
        "tips": tips,
    }


INTERVIEW_QUESTIONS = [
    _q(
        "tell-me-about-yourself",
        "hr",
        "Tell me about yourself.",
        "A 60–90 second summary that leads to why you fit this role.",
        [
            "Present: what you study and what you are good at.",
            "Past: one project or internship with a result.",
            "Future: why this role is the next step.",
        ],
    ),
    _q(
        "why-this-company",
        "hr",
        "Why do you want to work here?",
        "Proof that you looked into the company, tied to something you want to do.",
        [
            "Name one product, team or engineering post you actually read.",
            "Connect it to work you have already done.",
            "Avoid praise that would fit any company.",
        ],
    ),
    _q(
        "strength-weakness",
        "hr",
        "What are your strengths and weaknesses?",
        "Self-awareness, with evidence for both.",
        [
            "Back the strength with one short example.",
            "Pick a real weakness, not a disguised strength.",
            "Say what you are doing about it and what has changed.",
        ],
    ),
    _q(
        "conflict-in-team",
        "hr",
        "Tell me about a disagreement in a team. How did you handle it?",
        "That you listen, stay on the problem and reach a decision.",
        [
            "Use situation, task, action, result.",
            "Describe the other person's view fairly.",
            "End with what was decided and what you learned.",
        ],
    ),
    _q(
        "failure",
        "hr",
        "Tell me about a time you failed.",
        "Ownership, and a change in how you work.",
        [
            "Choose a failure that was partly your fault.",
            "Spend most of the answer on what you did next.",
            "Give an example of using the lesson later.",
        ],
    ),
    _q(
        "five-years",
        "hr",
        "Where do you see yourself in five years?",
        "Direction that fits what the role can offer.",
        [
            "Talk about skills and responsibility, not job titles.",
            "Show that this role is a sensible first step.",
        ],
    ),
    _q(
        "questions-for-us",
        "hr",
        "Do you have any questions for us?",
        "Curiosity about the actual work.",
        [
            "Ask what a new graduate ships in the first three months.",
            "Ask how code gets reviewed and released.",
            "Keep pay and leave for the HR round.",
        ],
    ),
    _q(
        "walk-through-project",
        "project",
        "Walk me through your best project.",
        "Clear thinking: problem, your part, decisions, result.",
        [
            "Start with who has the problem.",
            "Say “I” for your work and “we” for the team's.",
            "Finish with a number or a user's reaction.",
        ],
    ),
    _q(
        "hardest-bug",
        "project",
        "What was the hardest bug you fixed?",
        "A methodical approach to debugging.",
        [
            "Describe the symptom, then how you narrowed it down.",
            "Name the root cause precisely.",
            "Say what you added so it cannot come back.",
        ],
    ),
    _q(
        "tech-choice",
        "project",
        "Why did you choose this tech stack? What was the alternative?",
        "Trade-offs, rather than “it is popular”.",
        [
            "Name the alternative you rejected.",
            "Give the constraint that decided it.",
            "Say when you would choose differently.",
        ],
    ),
    _q(
        "scale-project",
        "project",
        "What breaks first if your project gets 100 times the users?",
        "That you know where your own system is weak.",
        [
            "Follow one request from the browser to the database.",
            "Find the first bottleneck and how you would measure it.",
            "Offer the simplest fix before the clever one.",
        ],
    ),
    _q(
        "improve-project",
        "project",
        "What would you do differently if you started again?",
        "Honest review of your own work.",
        ["Pick one design decision, not ten small ones.", "Explain what it cost you."],
    ),
    _q(
        "explain-indexing",
        "technical",
        "How does a database index work, and when does it hurt?",
        "The B-tree idea, plus the cost on writes.",
        [
            "Compare a full scan with a lookup in a sorted tree.",
            "Mention the extra work on every write.",
            "Explain column order in a composite index.",
        ],
    ),
    _q(
        "explain-deadlock",
        "technical",
        "What is a deadlock and how would you prevent one?",
        "The four conditions and a practical fix.",
        [
            "Use a two-lock example.",
            "Name the four conditions.",
            "Give the usual fix: always take locks in the same order.",
        ],
    ),
    _q(
        "explain-url",
        "technical",
        "What happens when you type a URL and press Enter?",
        "The whole path, at the depth you can defend.",
        [
            "DNS, TCP, TLS, HTTP, server, rendering.",
            "Go deep on the one step you know best.",
            "Mention where caching happens.",
        ],
    ),
    _q(
        "explain-oop",
        "technical",
        "Explain the four pillars of OOP with one example.",
        "Understanding, not definitions.",
        [
            "Use a single example, such as payments, for all four.",
            "Say what problem each one solves.",
            "Mention when you would prefer composition.",
        ],
    ),
    _q(
        "process-thread",
        "technical",
        "What is the difference between a process and a thread?",
        "Memory sharing and what follows from it.",
        [
            "Start with what is shared and what is not.",
            "Compare the cost of creating and switching.",
            "Give a case where you would choose each.",
        ],
    ),
    _q(
        "design-url-shortener",
        "design",
        "Design a URL shortener.",
        "Requirements first, then a simple design that works.",
        [
            "Ask about traffic and link lifetime.",
            "Sketch the API, the table and how you generate the key.",
            "Discuss caching popular links.",
        ],
    ),
    _q(
        "design-rate-limiter",
        "design",
        "How would you limit each user to 100 requests a minute?",
        "One algorithm explained properly.",
        [
            "Compare a fixed window with a token bucket.",
            "Say where the counter lives with several servers.",
            "Say what the client receives when blocked.",
        ],
    ),
    _q(
        "design-parking-lot",
        "design",
        "Design the classes for a parking lot.",
        "Clean objects and responsibilities.",
        [
            "Clarify vehicle types and floors.",
            "Keep pricing separate from slot assignment.",
            "Talk through one full visit, entry to exit.",
        ],
    ),
    _q(
        "leadership",
        "hr",
        "Tell me about a time you led something.",
        "What you did, not your title: a decision you made and what changed.",
        [
            "Name the group and the goal in one line.",
            "Describe one decision that was yours.",
            "End with the result and what you learned.",
        ],
    ),
    _q(
        "pressure-deadline",
        "hr",
        "Describe a time you worked under a tight deadline.",
        "How you choose what matters when there is not enough time.",
        [
            "Say what you dropped and why.",
            "Mention who you told, and when.",
            "Give the outcome with a number if you can.",
        ],
    ),
    _q(
        "why-hire-you",
        "hr",
        "Why should we hire you?",
        "Two or three strengths that match this job, each with proof.",
        [
            "Read the job description and pick its top needs.",
            "Back each point with something you built or did.",
            "Keep it under a minute.",
        ],
    ),
    _q(
        "relocate-shifts",
        "hr",
        "Are you open to relocating or working in shifts?",
        "An honest, clear answer with no surprises later.",
        [
            "Decide before the interview.",
            "If there is a limit, say it plainly.",
            "Ask what the usual pattern is.",
        ],
    ),
    _q(
        "low-marks-gap",
        "hr",
        "Your marks dropped, or there is a gap. What happened?",
        "Ownership without excuses, and what has improved since.",
        [
            "State the reason in one sentence.",
            "Say what you changed.",
            "Point to recent proof that it worked.",
        ],
    ),
    _q(
        "learn-quickly",
        "hr",
        "Tell me about something you had to learn quickly.",
        "How you learn: where you started, how you checked yourself, what you made.",
        [
            "Say why you needed it.",
            "Describe your first two days.",
            "Show what you could do by the end.",
        ],
    ),
    _q(
        "feedback-received",
        "hr",
        "Tell me about criticism you received. What did you do?",
        "Someone who listens and changes, not someone who defends.",
        [
            "Quote the feedback briefly.",
            "Say what you did differently.",
            "Share how you know it worked.",
        ],
    ),
    _q(
        "your-part",
        "project",
        "In your team project, which part was yours?",
        "Clear ownership. Interviewers notice when every sentence starts with “we”.",
        [
            "Start with “I built” or “I decided”.",
            "Name the file, feature or screen.",
            "Give credit to others in one line.",
        ],
    ),
    _q(
        "project-testing",
        "project",
        "How did you test your project?",
        "A real approach: what you checked by hand, what ran automatically, what slipped through.",
        [
            "Give one test that caught a real problem.",
            "Admit what was not tested.",
            "Say what you would test first next time.",
        ],
    ),
    _q(
        "project-users",
        "project",
        "Who used your project, and what did you learn from them?",
        "Contact with real users, even if there were five.",
        [
            "Give the number honestly.",
            "Share one thing that surprised you.",
            "Say what you changed because of it.",
        ],
    ),
    _q(
        "project-database",
        "project",
        "Draw the database for your project. Why this shape?",
        "Tables, keys and one trade-off you can defend.",
        [
            "Name the main tables and how they link.",
            "Point out one index and the query it helps.",
            "Say what you would change with more data.",
        ],
    ),
    _q(
        "project-security",
        "project",
        "How did you handle logins and user data?",
        "Password hashing, sessions or tokens, and checks on the server.",
        [
            "Never say passwords were stored as text without saying it was wrong.",
            "Explain where the token lives.",
            "Mention one check that stops a user from reading another's data.",
        ],
    ),
    _q(
        "project-deploy",
        "project",
        "How does your project get from your laptop to the internet?",
        "The steps you ran, and what broke the first time.",
        [
            "Name the host and the build step.",
            "Say how secrets are kept out of the code.",
            "Mention how you would undo a bad release.",
        ],
    ),
    _q(
        "explain-normalization",
        "technical",
        "Explain normalisation with an example.",
        "Why repeated data causes errors, shown with a small table.",
        [
            "Start with one messy table.",
            "Show the update that goes wrong.",
            "Split it, then say when you would not.",
        ],
    ),
    _q(
        "explain-transactions",
        "technical",
        "What is a transaction, and what does ACID mean?",
        "All-or-nothing, shown with money moving between two accounts.",
        [
            "Use the transfer example.",
            "One short sentence for each letter.",
            "Mention isolation levels if you know them.",
        ],
    ),
    _q(
        "explain-tcp-udp",
        "technical",
        "What is the difference between TCP and UDP? When do you use each?",
        "Reliability against speed, with an example of each.",
        [
            "TCP: order and delivery are guaranteed.",
            "UDP: no waiting, some loss is fine.",
            "Give web pages and live video as examples.",
        ],
    ),
    _q(
        "explain-virtual-memory",
        "technical",
        "What is virtual memory?",
        "Each process sees its own memory, and pages map it to the real one.",
        [
            "Say what problem it solves.",
            "Explain a page fault simply.",
            "Mention what happens when memory runs out.",
        ],
    ),
    _q(
        "explain-hash-map",
        "technical",
        "How does a hash map work inside?",
        "Hash, bucket, collision and resize.",
        [
            "Follow one key from hash to bucket.",
            "Say what happens when two keys collide.",
            "Give average and worst-case times.",
        ],
    ),
    _q(
        "sql-vs-nosql",
        "technical",
        "When would you choose NoSQL over SQL?",
        "A choice based on the data and the queries, not on fashion.",
        [
            "Start with what SQL gives you.",
            "Name one case that suits documents or key-value.",
            "Say what you give up.",
        ],
    ),
    _q(
        "explain-rest",
        "technical",
        "What makes an API RESTful?",
        "Resources, HTTP methods, status codes and no state kept between calls.",
        [
            "Use one resource, such as orders.",
            "Match GET, POST, PUT and DELETE to actions.",
            "Mention which are safe to repeat.",
        ],
    ),
    _q(
        "explain-complexity",
        "technical",
        "Explain Big O to someone who has never coded.",
        "How work grows as input grows, without formulas first.",
        [
            "Use finding a name in a list.",
            "Compare checking each one with halving.",
            "Then give the notation.",
        ],
    ),
    _q(
        "design-chat",
        "design",
        "Design a simple chat app for two people.",
        "Sending, storing, delivering and what happens when someone is offline.",
        [
            "Ask how many users first.",
            "Draw client, server and database.",
            "Explain how a new message reaches the other person.",
        ],
    ),
    _q(
        "design-notification",
        "design",
        "Design a service that sends notifications.",
        "A queue, retries and not sending the same thing twice.",
        [
            "List the channels: email, SMS, push.",
            "Say why sending should not block the request.",
            "Explain what happens when a provider fails.",
        ],
    ),
    _q(
        "design-bookmyshow",
        "design",
        "Design seat booking for a cinema.",
        "Two people must never get the same seat.",
        [
            "Start with the tables.",
            "Explain how a seat is held while someone pays.",
            "Say what frees the seat again.",
        ],
    ),
    _q(
        "design-leaderboard",
        "design",
        "Design a leaderboard for a game with a million players.",
        "Fast updates, fast top 10, and a player's own rank.",
        [
            "Say how often scores change.",
            "Compare sorting each time with a sorted set.",
            "Decide how fresh it needs to be.",
        ],
    ),
    _q(
        "design-file-upload",
        "design",
        "Design a service where students upload their resumes.",
        "Size and type checks, storage away from the database, and private links.",
        [
            "Say where the file goes and where its details go.",
            "Explain who may open it.",
            "Mention limits and scanning.",
        ],
    ),
]

INTERVIEW_BY_SLUG = {item["slug"]: item for item in INTERVIEW_QUESTIONS}
