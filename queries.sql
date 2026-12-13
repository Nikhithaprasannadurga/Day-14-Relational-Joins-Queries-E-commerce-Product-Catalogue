-- INNER JOIN: only matching product/category rows
SELECT p.product_id, p.product_name, c.category_name, p.price
FROM products AS p
INNER JOIN categories AS c
  ON p.category_id = c.category_id;

-- LEFT OUTER JOIN: retain every product, including products without a review
SELECT p.product_id, p.product_name, r.rating
FROM products AS p
LEFT OUTER JOIN product_reviews AS r
  ON p.product_id = r.product_id;

-- RIGHT OUTER JOIN equivalent for SQLite: reverse table order and use LEFT JOIN.
-- SQLite versions commonly used in this project do not require native RIGHT JOIN.
SELECT c.category_id, c.category_name, p.product_id, p.product_name
FROM categories AS c
LEFT JOIN products AS p
  ON p.category_id = c.category_id;

-- FULL OUTER JOIN: preserve unmatched rows from both sides.
-- Supported by recent SQLite versions; alternatively use LEFT JOIN + UNION ALL anti-join.
SELECT p.product_id, p.product_name, r.review_id, r.rating
FROM products AS p
FULL OUTER JOIN product_reviews AS r
  ON p.product_id = r.product_id;
