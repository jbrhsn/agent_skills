# Facts for: SQL joins

Reader: someone writing a query who has lost rows, or has too many, and wants to know why.

## Sources
- S1: own test, every query run on SQLite 3 with the two tables on the sheet
- S2: https://dev.mysql.com/doc/refman/8.4/en/join.html

## Questions
- Q1 How do I keep only the rows that match? > F2
- Q2 How do I keep every customer, also those without orders? > F3
- Q3 How do I keep every order, also those without a customer? > F4
- Q4 How do I keep everything from both sides? > F5
- Q5 How do I find customers who never ordered? > F6
- Q6 How do I count orders and still show the zeros? > F7 F8
- Q7 Why did my LEFT JOIN lose rows? > F9 F10
- Q8 Why does Asha appear twice? > F11
- Q9 How do I make every possible pair? > F12
- Q10 What do I use when FULL JOIN is not supported? > F13
- Q11 Which order belongs to nobody in the table? > F1
- Q12 What does a whole join look like? > F14

## Facts
- F1 [S1] customers: 1 Asha, 2 Binu, 3 Carol. orders (id, customer_id): 101 belongs to 1, 102 to 1, 103 to 4
- F2 [S1] `INNER JOIN` keeps matches only: 2 rows. `JOIN` alone means the same
- F3 [S1] `LEFT JOIN` keeps every left row: 4 rows, Binu and Carol with NULL
- F4 [S1] `RIGHT JOIN` keeps every right row: 3 rows, order 103 with NULL
- F5 [S1] `FULL JOIN` keeps all rows of both: 5 rows
- F6 [S1] never ordered gives Binu, Carol
  LEFT JOIN orders o
  ON o.customer_id = c.id
  WHERE o.id IS NULL
- F7 [S1] `COUNT(o.id)` gives Asha 2, Binu 0, Carol 0
  SELECT c.name, COUNT(o.id)
  GROUP BY c.id, c.name
- F8 [S1] `COUNT(*)` gives Binu 1, because it counts the NULL row
- F9 [S1] this leaves 1 row
  WHERE o.id > 101
- F10 [S1] this leaves 3 rows, all customers stay
  AND o.id > 101
- F11 [S1] a join writes one row for each match. Asha has 2 orders
- F12 [S1] `CROSS JOIN` makes every pair: 3 × 3 = 9 rows. It has no ON
- F13 [S2 K] MySQL has no `FULL JOIN`. Join left and right, then put `UNION` between them
- F14 [S1] the frame of all queries
  FROM customers c
  JOIN orders o
  ON o.customer_id = c.id

## Left out
- USING, NATURAL JOIN, self joins, LATERAL: rarely looked up by beginners
- Speed and indexes: a sheet of its own
