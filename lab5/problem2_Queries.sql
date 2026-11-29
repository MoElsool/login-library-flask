USE library;

-- F2.1
-- books that cost more than the average price of the library, most expensive first (uses the view book_details)
SELECT title, price,
       (SELECT AVG(price) FROM BOOK) AS average_price
FROM book_details
WHERE price > (SELECT AVG(price) FROM BOOK)
ORDER BY price DESC;

-- F2.2
-- (a) books that were never borrowed
SELECT b.book_id, b.title, b.price
FROM BOOK b
WHERE NOT EXISTS (SELECT * FROM LOAN l WHERE l.book_id = b.book_id)
ORDER BY b.book_id;

-- F2.2
-- (b) members who never borrowed a book
SELECT m.member_id, m.name, m.email, m.join_date
FROM MEMBER m
WHERE NOT EXISTS (SELECT * FROM LOAN l WHERE l.member_id = m.member_id)
ORDER BY m.member_id;

-- F2.3
-- (a) the most expensive book of each category (correlated subquery, uses the view book_details)
SELECT bd.category, bd.title, bd.price
FROM book_details bd
WHERE bd.price = (SELECT MAX(b.price) FROM BOOK b WHERE b.category_id = bd.category_id)
ORDER BY bd.category;

-- F2.3
-- (b) books that cost more than the average price of their own category
SELECT bd.title, bd.category, bd.price
FROM book_details bd
WHERE bd.price > (SELECT AVG(b.price) FROM BOOK b WHERE b.category_id = bd.category_id)
ORDER BY bd.category, bd.price DESC;

-- F2.4
-- (a) the average number of loans per member (members with 0 loans count too)
SELECT AVG(t.total_loans) AS average_loans
FROM (SELECT m.member_id, COUNT(l.loan_id) AS total_loans
      FROM MEMBER m
      LEFT JOIN LOAN l ON m.member_id = l.member_id
      GROUP BY m.member_id) t;

-- F2.4
-- (a) members who have more loans than this average
SELECT m.name AS member, COUNT(l.loan_id) AS total_loans
FROM MEMBER m
JOIN LOAN l ON m.member_id = l.member_id
GROUP BY m.member_id, m.name
HAVING COUNT(l.loan_id) > (SELECT AVG(t.total_loans)
                           FROM (SELECT COUNT(l2.loan_id) AS total_loans
                                 FROM MEMBER m2
                                 LEFT JOIN LOAN l2 ON m2.member_id = l2.member_id
                                 GROUP BY m2.member_id) t)
ORDER BY total_loans DESC, m.name;

-- F2.4
-- (b) authors who have at least one book that was borrowed
SELECT a.author_id, a.name AS author, a.country
FROM AUTHOR a
WHERE EXISTS (SELECT *
              FROM BOOK b
              JOIN LOAN l ON b.book_id = l.book_id
              WHERE b.author_id = a.author_id)
ORDER BY a.name;

-- F2.5
-- (a) every book with its number of reviews, average rating and a label
SELECT b.book_id, b.title,
       COUNT(r.review_id) AS total_reviews,
       COALESCE(ROUND(AVG(r.rating), 2), 0) AS average_rating,
       CASE WHEN COUNT(r.review_id) = 0 THEN 'No review'
            WHEN AVG(r.rating) >= 4.5 THEN 'Excellent'
            WHEN AVG(r.rating) >= 3.5 THEN 'Good'
            ELSE 'Fair' END AS label
FROM BOOK b
LEFT JOIN REVIEW r ON b.book_id = r.book_id
GROUP BY b.book_id, b.title
ORDER BY average_rating DESC, b.title;

-- F2.5
-- (b) books whose average rating is higher than the average of all the ratings
SELECT b.title,
       COUNT(r.review_id) AS total_reviews,
       ROUND(AVG(r.rating), 2) AS average_rating
FROM BOOK b
JOIN REVIEW r ON b.book_id = r.book_id
GROUP BY b.book_id, b.title
HAVING AVG(r.rating) > (SELECT AVG(rating) FROM REVIEW)
ORDER BY average_rating DESC, b.title;

-- F2.5
-- (c) the average of all the ratings (shown above table (b) on the page)
SELECT ROUND(AVG(rating), 2) AS overall_rating
FROM REVIEW;

-- F2.6
-- (a) the countries of the authors and of the publishers, each country once
SELECT country FROM AUTHOR
UNION
SELECT country FROM PUBLISHER
ORDER BY country;

-- F2.6
-- (b) countries that have both an author and a publisher (MySQL 8.0.31 or later)
SELECT country FROM AUTHOR
INTERSECT
SELECT country FROM PUBLISHER
ORDER BY country;

-- F2.6
-- (c) countries that have an author but no publisher (MySQL 8.0.31 or later)
SELECT country FROM AUTHOR
EXCEPT
SELECT country FROM PUBLISHER
ORDER BY country;

-- F2.6
-- (d) the names of the authors and of the members in one list, sorted by name
SELECT name, 'Author' AS type FROM AUTHOR
UNION
SELECT name, 'Member' FROM MEMBER
ORDER BY name;
