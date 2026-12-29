"""SQL exercises run in the browser on SQLite. Expected rows come from running the solution."""

# ruff: noqa: E501

import sqlite3

from app.core.enums import Difficulty

E, M, H = Difficulty.EASY, Difficulty.MEDIUM, Difficulty.HARD

COMPANY_DB = """
CREATE TABLE departments (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE employees (id INTEGER PRIMARY KEY, name TEXT, department_id INTEGER, manager_id INTEGER, salary INTEGER, joined TEXT);
INSERT INTO departments VALUES (1,'Engineering'),(2,'Sales'),(3,'Design'),(4,'Legal');
INSERT INTO employees VALUES
(1,'Asha',1,NULL,240000,'2018-04-01'),(2,'Ravi',1,1,150000,'2020-07-15'),(3,'Meera',1,1,150000,'2021-01-10'),
(4,'Imran',2,NULL,180000,'2017-09-05'),(5,'Divya',2,4,90000,'2022-03-20'),(6,'Karan',2,4,190000,'2019-11-11'),
(7,'Sara',3,NULL,120000,'2020-02-02'),(8,'Nikhil',3,7,70000,'2023-06-30'),(9,'Tara',NULL,1,60000,'2023-08-01');
"""
SHOP_DB = """
CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT, city TEXT);
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER, amount INTEGER, status TEXT, ordered_on TEXT);
INSERT INTO customers VALUES (1,'Neha','Pune'),(2,'Arjun','Delhi'),(3,'Fatima','Pune'),(4,'Joseph','Kochi'),(5,'Lakshmi','Chennai');
INSERT INTO orders VALUES
(1,1,1200,'paid','2026-01-05'),(2,1,300,'cancelled','2026-01-09'),(3,2,4500,'paid','2026-01-12'),
(4,3,800,'paid','2026-02-01'),(5,3,2200,'paid','2026-02-14'),(6,2,150,'paid','2026-02-20'),
(7,5,990,'cancelled','2026-03-02'),(8,1,1200,'paid','2026-03-03');
"""
LOGIN_DB = """
CREATE TABLE logins (user_id INTEGER, day TEXT);
INSERT INTO logins VALUES (1,'2026-03-01'),(1,'2026-03-02'),(1,'2026-03-03'),(2,'2026-03-01'),(2,'2026-03-03'),
(3,'2026-03-05'),(3,'2026-03-06'),(3,'2026-03-08'),(4,'2026-03-10');
"""


def _q(
    slug, title, difficulty, minutes, skill, setup, prompt, solution, note, hints, ordered=False
) -> dict:
    with sqlite3.connect(":memory:") as db:
        db.executescript(setup)
        cursor = db.execute(solution)
        columns = [item[0] for item in cursor.description]
        rows = [list(row) for row in cursor]
    db.close()
    return {
        "slug": slug,
        "title": title,
        "topic_slug": "core-cs-dbms",
        "difficulty": difficulty,
        "estimated_minutes": minutes,
        "prompt_md": prompt,
        "solution_outline_md": f"{note}\n\n```\n{solution}\n```",
        "skills": [{"skill_slug": skill, "weight": 1.0}],
        "hints": hints,
        "spec": {
            "language": "sql",
            "setup": setup.strip(),
            "columns": columns,
            "rows": rows,
            "ordered": ordered,
        },
    }


SQL_PROBLEMS = [
    _q(
        "sql-high-earners",
        "High earners",
        E,
        8,
        "sql-basics",
        COMPANY_DB,
        "Return the `name` and `salary` of employees who earn more than 140000, highest salary first. Break ties by name, A to Z.",
        "SELECT name, salary FROM employees WHERE salary > 140000 ORDER BY salary DESC, name;",
        "Filter with WHERE, then sort by two columns.",
        ["WHERE filters rows.", "ORDER BY can take several columns, each with its own direction."],
        True,
    ),
    _q(
        "sql-department-headcount",
        "Department headcount",
        E,
        10,
        "sql-joins",
        COMPANY_DB,
        "Return every department's `name` and its number of employees as `people`, including departments with nobody.",
        "SELECT d.name, COUNT(e.id) AS people FROM departments d LEFT JOIN employees e ON e.department_id = d.id GROUP BY d.id, d.name;",
        "A LEFT JOIN keeps empty departments. Count e.id, not *, so the empty one gives 0.",
        [
            "Which join keeps departments with no employees?",
            "COUNT(*) would give 1 for an empty department. What should you count instead?",
        ],
    ),
    _q(
        "sql-second-highest-salary",
        "Second highest salary",
        M,
        15,
        "sql-basics",
        COMPANY_DB,
        "Return the second highest distinct salary as `salary`.",
        "SELECT MAX(salary) AS salary FROM employees WHERE salary < (SELECT MAX(salary) FROM employees);",
        "The largest salary below the maximum. It also returns NULL, not an error, when there is no second one.",
        ["Find the highest salary first.", "Then find the highest one below it."],
    ),
    _q(
        "sql-earns-more-than-manager",
        "Earns more than the manager",
        M,
        15,
        "sql-joins",
        COMPANY_DB,
        "Return the `name` of each employee who earns more than their own manager.",
        "SELECT e.name FROM employees e JOIN employees m ON m.id = e.manager_id WHERE e.salary > m.salary;",
        "Join the table to itself: one copy for the employee, one for the manager.",
        ["The manager is a row in the same table.", "Give the table two aliases, such as e and m."],
    ),
    _q(
        "sql-no-orders",
        "Customers with no orders",
        E,
        10,
        "sql-joins",
        SHOP_DB,
        "Return the `name` of each customer who has never placed an order.",
        "SELECT c.name FROM customers c LEFT JOIN orders o ON o.customer_id = c.id WHERE o.id IS NULL;",
        "LEFT JOIN, then keep rows where nothing matched. NOT EXISTS also works.",
        ["A LEFT JOIN fills missing matches with NULL.", "Test for that with IS NULL, not = NULL."],
    ),
    _q(
        "sql-paid-by-city",
        "Paid sales by city",
        M,
        15,
        "sql-joins",
        SHOP_DB,
        "For paid orders only, return each `city` and its total `amount` as `total`. Keep cities whose total is above 1000.",
        "SELECT c.city, SUM(o.amount) AS total FROM orders o JOIN customers c ON c.id = o.customer_id WHERE o.status = 'paid' GROUP BY c.city HAVING SUM(o.amount) > 1000;",
        "WHERE removes unpaid orders before grouping. HAVING filters the totals afterwards.",
        ["Filter by status before grouping.", "Conditions on a SUM go in HAVING."],
    ),
    _q(
        "sql-repeat-buyers",
        "Repeat buyers",
        M,
        15,
        "sql-basics",
        SHOP_DB,
        "Return each `customer_id` with two or more paid orders, and that number as `paid_orders`.",
        "SELECT customer_id, COUNT(*) AS paid_orders FROM orders WHERE status = 'paid' GROUP BY customer_id HAVING COUNT(*) >= 2;",
        "Filter, group, count, then filter the groups.",
        ["Group by customer.", "Use HAVING on the count."],
    ),
    _q(
        "sql-top-paid-per-department",
        "Top paid in each department",
        H,
        25,
        "sql-basics",
        COMPANY_DB,
        "Return the `department`, `name` and `salary` of the highest paid person in each department. Include everyone who ties.",
        "SELECT department, name, salary FROM (SELECT d.name AS department, e.name, e.salary, RANK() OVER (PARTITION BY d.id ORDER BY e.salary DESC) AS place FROM employees e JOIN departments d ON d.id = e.department_id) WHERE place = 1;",
        "RANK restarts for each department. Filter on it in an outer query, because window functions run after WHERE.",
        [
            "A window function can rank rows inside each department.",
            "RANK gives equal salaries the same place. You cannot use it in WHERE directly.",
        ],
    ),
    _q(
        "sql-latest-order",
        "Latest order of each customer",
        M,
        20,
        "sql-joins",
        SHOP_DB,
        "Return the `name` of each customer who has ordered, with the date of their latest order as `last_order`.",
        "SELECT c.name, MAX(o.ordered_on) AS last_order FROM customers c JOIN orders o ON o.customer_id = c.id GROUP BY c.id, c.name;",
        "Join, then take the latest date in each group.",
        [
            "Customers who never ordered should not appear. Which join does that?",
            "ISO dates sort correctly as text, so MAX works.",
        ],
    ),
    _q(
        "sql-running-total",
        "Running total of paid sales",
        H,
        25,
        "sql-basics",
        SHOP_DB,
        "For paid orders in date order, return `ordered_on`, `amount` and the running sum as `total`.",
        "SELECT ordered_on, amount, SUM(amount) OVER (ORDER BY ordered_on) AS total FROM orders WHERE status = 'paid' ORDER BY ordered_on;",
        "SUM with OVER and an order gives everything up to the current row.",
        ["An aggregate followed by OVER keeps every row.", "Put ORDER BY inside OVER."],
        True,
    ),
    _q(
        "sql-consecutive-days",
        "Logged in on consecutive days",
        H,
        25,
        "sql-joins",
        LOGIN_DB,
        "Return each distinct `user_id` who logged in on two days in a row at least once.",
        "SELECT DISTINCT a.user_id FROM logins a JOIN logins b ON b.user_id = a.user_id AND b.day = date(a.day, '+1 day');",
        "Join each login to one by the same user on the next day.",
        ["Compare the table with itself.", "In SQLite, date(day, '+1 day') gives the next day."],
    ),
    _q(
        "sql-above-department-average",
        "Above the department average",
        M,
        20,
        "sql-basics",
        COMPANY_DB,
        "Return the `name` and `salary` of employees who earn more than the average of their own department.",
        "SELECT e.name, e.salary FROM employees e WHERE e.salary > (SELECT AVG(x.salary) FROM employees x WHERE x.department_id = e.department_id);",
        "A correlated subquery computes the average for each employee's department.",
        [
            "The average differs per row, so the subquery must refer to the outer row.",
            "Compare department_id inside the subquery.",
        ],
    ),
]
SQL_SPECS = {item["slug"]: item.pop("spec") for item in SQL_PROBLEMS}
