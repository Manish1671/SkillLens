import { describe, expect, it } from "vitest";

import { checkResume, findBullets, termsIn } from "@/lib/resume";

const STRONG = `Asha Rao
asha@example.com | +91 98765 43210 | linkedin.com/in/asha | github.com/asha
Education
B.Tech CSE, 2026
Technical Skills
Java, Python, SQL, PostgreSQL, Git, REST APIs, data structures, algorithms, OOP, DBMS, operating systems
Projects
• Built a bus tracker used by 1,200 students every day with React and Node.js
• Reduced API response time by 40% with a Redis cache in front of PostgreSQL and
measured it under load with 500 virtual users
• Designed the schema and wrote 85 unit tests covering the booking flow end to end
Experience
• Automated weekly reports, saving the team 6 hours a week across three campuses
• Migrated 14 services to Docker and cut deploy time from 20 minutes to 4
`.concat("Relevant detail about coursework and awards. ".repeat(20));

const status = (text: string, key: string, options = {}) =>
  checkResume(text, options).checks.find((check) => check.key === key)?.status;

describe("resume checks", () => {
  it("passes a strong resume", () => {
    const report = checkResume(STRONG, { target: "product-sde", pages: 1 });
    const weak = report.checks.filter((check) => check.status !== "good");
    expect(weak.map((check) => check.key)).toEqual([]);
  });

  it("points at what is wrong in a weak one", () => {
    const text = `Ravi\nI am a hard working team player and quick learner.\n- Responsible for the website of the college fest\n- Worked on various modules of my project in 2024\n- Python 3 scripts for scraping data from sites\n- The login page and also the signup page`;
    for (const key of ["contact", "sections", "length", "verbs", "numbers", "weak"]) {
      expect(status(text, key), key).toBe("bad");
    }
    expect(checkResume(text).checks.find((check) => check.key === "weak")?.examples).toHaveLength(3);
  });

  it("joins wrapped bullets and ignores fragments", () => {
    expect(findBullets("• Built an API with\nPython and SQL\n• ok\n– Led a team of five people")).toEqual([
      "Built an API with",
      "Led a team of five people",
    ]);
    expect(findBullets("• Built an API with\nfast caching for reads")).toEqual([
      "Built an API with fast caching for reads",
    ]);
  });

  it("tells similar skills apart", () => {
    expect(termsIn("JavaScript and MySQL")).toEqual(["JavaScript", "MySQL"]);
    expect(termsIn("C++, Java")).toEqual(["Java", "C++"]);
    expect(termsIn("going to React Native")).toEqual([]);
  });

  it("compares against a pasted job", () => {
    const report = checkResume(STRONG, { job: "We need Kubernetes, Docker and Python." });
    expect(report.keywords).toEqual({ found: ["Python", "Docker"], missing: ["Kubernetes"] });
  });
});
