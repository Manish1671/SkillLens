"""More SQL exercises, in the same format as `sql_bank`."""

# ruff: noqa: E501

from app.seed.sql_bank import COMPANY_DB, LOGIN_DB, SHOP_DB, E, H, M
from app.seed.sql_bank import _q as q

COLLEGE_DB = """
CREATE TABLE students (id INTEGER PRIMARY KEY, name TEXT, branch TEXT, year INTEGER, email TEXT);
CREATE TABLE courses (id INTEGER PRIMARY KEY, title TEXT, credits INTEGER);
CREATE TABLE marks (student_id INTEGER, course_id INTEGER, score INTEGER);
INSERT INTO students VALUES (1,'Aarav','CSE',4,'aarav@college.in'),(2,'Bhavya','CSE',4,'team@college.in'),(3,'Chetan','ECE',4,'chetan@college.in'),
(4,'Deepa','ECE',3,'team@college.in'),(5,'Esha','ME',4,NULL),(6,'Farhan','CSE',3,'farhan@college.in');
INSERT INTO courses VALUES (1,'Databases',4),(2,'Networks',3),(3,'Operating Systems',4),(4,'Compilers',3);
INSERT INTO marks VALUES (1,1,91),(1,2,78),(1,3,85),(2,1,85),(2,2,88),(3,1,64),(3,3,39),(4,2,71),(4,1,85),(6,1,35),(6,2,52),(6,3,70);
"""
WORLD_DB = """
CREATE TABLE countries (name TEXT PRIMARY KEY, continent TEXT, area INTEGER, population INTEGER);
INSERT INTO countries VALUES ('India','Asia',3287000,1428000000),('Nepal','Asia',147000,31000000),('Brazil','South America',8516000,216000000),
('France','Europe',552000,68000000),('Malta','Europe',316,540000),('Kenya','Africa',580000,55000000),('Algeria','Africa',2382000,45000000),('Bhutan','Asia',38000,780000);
"""
STORE_DB = """
CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT, category TEXT, price INTEGER);
CREATE TABLE sales (id INTEGER PRIMARY KEY, product_id INTEGER, quantity INTEGER, sold_on TEXT);
INSERT INTO products VALUES (1,'Notebook','Paper',60),(2,'Pen','Writing',20),(3,'Marker','Writing',45),(4,'Folder','Paper',90),(5,'Stapler','Desk',150);
INSERT INTO sales VALUES (1,1,10,'2026-01-03'),(2,2,40,'2026-01-03'),(3,1,5,'2026-01-20'),(4,3,8,'2026-02-02'),(5,4,3,'2026-02-11'),(6,2,25,'2026-02-15'),(7,1,12,'2026-03-01'),(8,4,6,'2026-03-09');
"""
WEATHER_DB = """
CREATE TABLE weather (day TEXT PRIMARY KEY, temperature INTEGER);
INSERT INTO weather VALUES ('2026-05-01',31),('2026-05-02',34),('2026-05-03',33),('2026-05-04',36),('2026-05-06',38),('2026-05-07',35);
"""
LOG_DB = """
CREATE TABLE readings (id INTEGER PRIMARY KEY, value INTEGER);
INSERT INTO readings VALUES (1,5),(2,5),(3,5),(4,2),(5,7),(6,2),(7,2),(8,9),(9,9),(10,9),(11,9);
"""

MORE_SQL_PROBLEMS = [
    # The rest of the sheet
    q("sql-duplicate-emails", "Duplicate emails", E, 8, "sql-basics", COLLEGE_DB,
      "Return each `email` that more than one student uses.",
      "SELECT email FROM students WHERE email IS NOT NULL GROUP BY email HAVING COUNT(*) > 1;",
      "Group by the email and keep groups with more than one row. HAVING filters groups; WHERE filters rows.",
      ["Rows that share an email belong in one group.", "Can WHERE use COUNT(*)?"]),
    q("sql-rank-scores", "Rank the scores", M, 15, "sql-basics", COLLEGE_DB,
      "For course 1, return each `score` with its rank as `place`, highest first. Equal scores share a place, and no place is skipped after a tie.",
      "SELECT score, DENSE_RANK() OVER (ORDER BY score DESC) AS place FROM marks WHERE course_id = 1 ORDER BY score DESC;",
      "DENSE_RANK gives equal rows the same number and does not skip. RANK would skip after a tie, and ROW_NUMBER never ties.",
      ["Three window functions number rows. How do they treat ties?", "The order goes inside OVER ( )."], ordered=True),
    q("sql-big-countries", "Big countries", E, 6, "sql-basics", WORLD_DB,
      "Return the `name`, `area` and `population` of countries with an area of at least 3000000 or a population of at least 60000000.",
      "SELECT name, area, population FROM countries WHERE area >= 3000000 OR population >= 60000000;",
      "Two conditions joined by OR. A row that meets both still appears once.",
      ["Which word joins two conditions when one is enough?", "\"At least\" includes the number itself."]),
    q("sql-three-in-a-row", "Same value three times in a row", M, 20, "sql-basics", LOG_DB,
      "Return each distinct `value` that appears in at least three readings in a row, by `id`.",
      "SELECT DISTINCT a.value FROM readings a JOIN readings b ON b.id = a.id + 1 JOIN readings c ON c.id = a.id + 2 WHERE a.value = b.value AND b.value = c.value;",
      "Join the table to itself to put three neighbouring rows side by side. LEAD(value, 1) and LEAD(value, 2) do the same with a window.",
      ["How do you compare a row with the next one?", "Four in a row gives two matches. Which word removes the repeat?"]),
    q("sql-employee-departments", "Everyone with their department", E, 8, "sql-joins", COMPANY_DB,
      "Return each employee's `name` and their department's name as `department`. Keep employees with no department, with NULL there.",
      "SELECT e.name, d.name AS department FROM employees e LEFT JOIN departments d ON d.id = e.department_id;",
      "A LEFT JOIN keeps every row of the left table, matched or not. An inner join would lose Tara.",
      ["Who disappears with a plain JOIN?", "Put the table whose rows must all stay on the left."]),
    q("sql-top-two-salaries", "Top two salaries in each department", H, 25, "sql-joins", COMPANY_DB,
      "Return `department`, `name` and `salary` for everyone whose salary is among the two highest **different** salaries of their department.",
      "SELECT department, name, salary FROM (SELECT d.name AS department, e.name, e.salary, DENSE_RANK() OVER (PARTITION BY d.id ORDER BY e.salary DESC) AS place FROM employees e JOIN departments d ON d.id = e.department_id) WHERE place <= 2;",
      "PARTITION BY starts the ranking again for each department, and DENSE_RANK counts different salaries. Filter outside, because WHERE runs before window functions.",
      ["Which ranking counts different values?", "You cannot use a window function in WHERE. Wrap the query."]),
    # Basics
    q("sql-distinct-branches", "Different branches", E, 5, "sql-basics", COLLEGE_DB,
      "Return each different `branch` once, A to Z.",
      "SELECT DISTINCT branch FROM students ORDER BY branch;",
      "DISTINCT removes repeated rows from the result.",
      ["One word after SELECT removes repeats.", "Finish with the order."], ordered=True),
    q("sql-missing-email", "Students without an email", E, 5, "sql-basics", COLLEGE_DB,
      "Return the `name` of students who have no email.",
      "SELECT name FROM students WHERE email IS NULL;",
      "NULL is not equal to anything, not even to NULL, so `= NULL` never matches. Use IS NULL.",
      ["What does `email = NULL` return?", "There is a special test for missing values."]),
    q("sql-name-pattern", "Courses with a word in the title", E, 5, "sql-basics", COLLEGE_DB,
      "Return the `title` of courses that contain `ing` or start with `D`.",
      "SELECT title FROM courses WHERE title LIKE '%ing%' OR title LIKE 'D%';",
      "In LIKE, % stands for any number of characters and _ for exactly one.",
      ["LIKE compares text with a pattern.", "Where must the % go when text may come before and after?"]),
    q("sql-students-per-branch", "Students in each branch", E, 6, "sql-basics", COLLEGE_DB,
      "Return each `branch` with its number of students as `students`, most students first, then branch A to Z.",
      "SELECT branch, COUNT(*) AS students FROM students GROUP BY branch ORDER BY students DESC, branch;",
      "GROUP BY makes one row for each branch, and COUNT(*) counts the rows in it.",
      ["One row for each branch: which clause does that?", "You can sort by a name you gave in SELECT."], ordered=True),
    q("sql-average-per-course", "Average score by course", E, 10, "sql-joins", COLLEGE_DB,
      "Return each course `title` with its average score, rounded to one decimal, as `average`. Leave out courses nobody took.",
      "SELECT c.title, ROUND(AVG(m.score), 1) AS average FROM courses c JOIN marks m ON m.course_id = c.id GROUP BY c.id, c.title;",
      "Join, group by course, then average each group. An inner join drops courses without marks.",
      ["The title and the scores are in different tables.", "ROUND takes the number of decimals as its second value."]),
    q("sql-grade-labels", "Turn scores into grades", E, 10, "sql-basics", COLLEGE_DB,
      "For course 1, return `student_id` and `grade`: `A` from 85 up, `B` from 60 up, `F` below 40, and `C` for the rest.",
      "SELECT student_id, CASE WHEN score >= 85 THEN 'A' WHEN score >= 60 THEN 'B' WHEN score < 40 THEN 'F' ELSE 'C' END AS grade FROM marks WHERE course_id = 1;",
      "CASE checks its conditions in order and uses the first that is true.",
      ["CASE works like if and else.", "Because the first match wins, the order of the conditions matters."]),
    q("sql-pass-rate", "Pass rate by course", M, 15, "sql-basics", COLLEGE_DB,
      "A score of 40 or more is a pass. Return each `course_id` with the percentage of passes, rounded to a whole number, as `pass_rate`.",
      "SELECT course_id, ROUND(100.0 * SUM(CASE WHEN score >= 40 THEN 1 ELSE 0 END) / COUNT(*)) AS pass_rate FROM marks GROUP BY course_id;",
      "Count the passes by adding 1 or 0, then divide by all rows. Use 100.0, because dividing whole numbers drops the fraction.",
      ["How can SUM count only some of the rows?", "What is 3 / 4 when both are whole numbers?"]),
    q("sql-monthly-units", "Units sold each month", E, 12, "sql-basics", STORE_DB,
      "Return each month as `month` (like `2026-01`) and the units sold as `units`, in order of time.",
      "SELECT substr(sold_on, 1, 7) AS month, SUM(quantity) AS units FROM sales GROUP BY month ORDER BY month;",
      "The first seven letters of the date are the year and month. Other databases use DATE_FORMAT or TO_CHAR.",
      ["Dates are stored as text such as 2026-01-03.", "Group by the piece of the date you need."], ordered=True),
    q("sql-second-page", "Page two of a list", E, 8, "sql-basics", STORE_DB,
      "Products are listed by `price`, highest first, two on each page. Return the `name` and `price` of those on the second page.",
      "SELECT name, price FROM products ORDER BY price DESC LIMIT 2 OFFSET 2;",
      "LIMIT sets how many rows you get, and OFFSET how many to skip. Always sort, or pages can change between calls.",
      ["How many rows come before page two?", "LIMIT and OFFSET come after ORDER BY."], ordered=True),
    q("sql-continent-largest", "Most people on each continent", M, 15, "sql-basics", WORLD_DB,
      "Return the `continent` and `name` of the country with the most people on each continent.",
      "SELECT continent, name FROM countries c WHERE population = (SELECT MAX(population) FROM countries WHERE continent = c.continent);",
      "The inner query finds the largest population for the continent of the outer row.",
      ["GROUP BY gives you the largest number, but not whose it is.", "Compare each country with the maximum of its own continent."]),
    q("sql-below-average-area", "Smaller than average", E, 8, "sql-basics", WORLD_DB,
      "Return the `name` of countries whose area is below the average area of all countries.",
      "SELECT name FROM countries WHERE area < (SELECT AVG(area) FROM countries);",
      "A subquery in brackets gives one number to compare with.",
      ["You cannot write AVG straight into WHERE.", "Work out the average in its own query first."]),
    q("sql-warmer-than-yesterday", "Warmer than yesterday", M, 15, "sql-joins", WEATHER_DB,
      "Return each `day` that was warmer than the day before. If the day before is missing, leave it out.",
      "SELECT t.day FROM weather t JOIN weather y ON y.day = date(t.day, '-1 day') WHERE t.temperature > y.temperature;",
      "Join each day to the day before. LAG would compare with the previous row, which is wrong when a day is missing.",
      ["You need two rows of the same table side by side.", "2026-05-05 is missing. What should happen on 2026-05-06?"]),
    # Joins
    q("sql-never-sold", "Products never sold", E, 8, "sql-joins", STORE_DB,
      "Return the `name` of products with no sales.",
      "SELECT p.name FROM products p WHERE NOT EXISTS (SELECT 1 FROM sales s WHERE s.product_id = p.id);",
      "NOT EXISTS keeps rows with no match. A LEFT JOIN with IS NULL also works. Take care with NOT IN: one NULL in the list and nothing comes back.",
      ["You are looking for rows without a match.", "Try a LEFT JOIN and look at what is NULL."]),
    q("sql-revenue-by-category", "Income by category", M, 12, "sql-joins", STORE_DB,
      "Return each `category` with its income (price × quantity) as `income`. Show categories with no sales as 0.",
      "SELECT p.category, COALESCE(SUM(p.price * s.quantity), 0) AS income FROM products p LEFT JOIN sales s ON s.product_id = p.id GROUP BY p.category;",
      "The LEFT JOIN keeps unsold categories, and COALESCE turns their NULL sum into 0.",
      ["What does SUM give when there are no values?", "COALESCE returns its first value that is not NULL."]),
    q("sql-toppers", "Best score in each course", M, 18, "sql-joins", COLLEGE_DB,
      "Return the course `title`, the student `name` and the `score` of the best student in each course. Include everyone who ties.",
      "SELECT c.title, s.name, m.score FROM marks m JOIN students s ON s.id = m.student_id JOIN courses c ON c.id = m.course_id WHERE m.score = (SELECT MAX(score) FROM marks WHERE course_id = m.course_id);",
      "Join three tables, then keep the rows that equal the maximum of their own course.",
      ["The middle table links the other two.", "Find the highest score for the course of each row."]),
    q("sql-took-every-core", "Took all three courses", H, 25, "sql-joins", COLLEGE_DB,
      "Return the `name` of students who have marks in every one of the courses 1, 2 and 3.",
      "SELECT s.name FROM students s JOIN marks m ON m.student_id = s.id WHERE m.course_id IN (1, 2, 3) GROUP BY s.id, s.name HAVING COUNT(DISTINCT m.course_id) = 3;",
      "Keep only those courses, group by student, and ask for three different ones. This is called relational division.",
      ["IN gives students who took any of them. What makes it all of them?", "Count the different courses of each student."]),
    q("sql-same-manager-pairs", "Pairs with the same manager", M, 18, "sql-joins", COMPANY_DB,
      "Return pairs of employees who share a manager, as `first` and `second`, with the smaller `id` first. List each pair once.",
      "SELECT a.name AS first, b.name AS second FROM employees a JOIN employees b ON a.manager_id = b.manager_id AND a.id < b.id;",
      "Join the table to itself on the manager. Asking for a.id < b.id removes self pairs and mirrored pairs.",
      ["Without another condition, Ravi is paired with Ravi.", "How can the ids stop a pair from appearing twice?"]),
    q("sql-manager-team-size", "Managers and their teams", M, 12, "sql-joins", COMPANY_DB,
      "Return each manager's `name`, the number of people who report to them as `team`, and the team's average salary, rounded to a whole number, as `average`.",
      "SELECT m.name, COUNT(*) AS team, ROUND(AVG(e.salary)) AS average FROM employees e JOIN employees m ON m.id = e.manager_id GROUP BY m.id, m.name;",
      "Join each employee to their manager, then group by the manager.",
      ["One copy of the table is the staff, the other the managers.", "Group by the manager, not by the employee."]),
    q("sql-cancelled-share", "Share of cancelled orders", M, 15, "sql-joins", SHOP_DB,
      "For each customer with orders, return the `name` and the share of their orders that were cancelled, rounded to 2 decimals, as `cancelled`.",
      "SELECT c.name, ROUND(AVG(CASE WHEN o.status = 'cancelled' THEN 1.0 ELSE 0 END), 2) AS cancelled FROM customers c JOIN orders o ON o.customer_id = c.id GROUP BY c.id, c.name;",
      "The average of ones and zeros is the share of ones.",
      ["Turn each order into 1 or 0.", "What is the average of 1, 0 and 0?"]),
    q("sql-previous-order", "Change from the last order", H, 22, "sql-basics", SHOP_DB,
      "For paid orders, return `customer_id`, `ordered_on`, and the difference between this amount and the customer's previous paid order as `change`. The first order has NULL.",
      "SELECT customer_id, ordered_on, amount - LAG(amount) OVER (PARTITION BY customer_id ORDER BY ordered_on) AS change FROM orders WHERE status = 'paid';",
      "LAG reads a value from the row before, within the same customer and in order of date.",
      ["Which window function looks one row back?", "PARTITION BY keeps customers apart."]),
    q("sql-share-of-payroll", "Share of the department's pay", H, 22, "sql-joins", COMPANY_DB,
      "Return the `name` of each employee in a department and their share of its total pay as a percentage with one decimal, as `share`.",
      "SELECT e.name, ROUND(100.0 * e.salary / SUM(e.salary) OVER (PARTITION BY e.department_id), 1) AS share FROM employees e WHERE e.department_id IS NOT NULL;",
      "A window SUM puts the department's total on every row without merging the rows, as GROUP BY would.",
      ["You need the row and the group's total at the same time.", "SUM can also be used with OVER."]),
    q("sql-first-login", "First login and days active", E, 8, "sql-basics", LOGIN_DB,
      "Return each `user_id` with their first login day as `first_day` and the number of days they logged in as `days`.",
      "SELECT user_id, MIN(day) AS first_day, COUNT(DISTINCT day) AS days FROM logins GROUP BY user_id;",
      "Dates written year first sort correctly as text, so MIN finds the earliest.",
      ["One group for each user.", "What does MIN return for dates?"]),
]
MORE_SQL_SPECS = {item["slug"]: item.pop("spec") for item in MORE_SQL_PROBLEMS}
