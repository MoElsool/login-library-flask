USE library;

-- F2.1
-- search books: title keyword, price between min and max, one category, cheapest first
SELECT b.book_id, b.title, b.price, b.publish_year, c.name AS category
FROM BOOK b
JOIN CATEGORY c ON b.category_id = c.category_id
WHERE b.title LIKE '%The%'
  AND b.price BETWEEN 8 AND 20
  AND b.category_id = 1
ORDER BY b.price ASC;

-- F2.2
-- catalogue: author, publisher and category names instead of the ids
SELECT b.book_id, b.title, a.name AS author, p.name AS publisher,
       c.name AS category, b.publish_year, b.price
FROM BOOK b
JOIN AUTHOR a ON b.author_id = a.author_id
JOIN PUBLISHER p ON b.publisher_id = p.publisher_id
JOIN CATEGORY c ON b.category_id = c.category_id
ORDER BY b.book_id;

-- F2.3
-- (a) number of books and average price of each category
SELECT c.name AS category, COUNT(b.book_id) AS total_books, AVG(b.price) AS average_price
FROM CATEGORY c
JOIN BOOK b ON c.category_id = b.category_id
GROUP BY c.category_id, c.name
ORDER BY c.name;

-- F2.3
-- (b) authors who wrote at least 2 books
SELECT a.name AS author, COUNT(b.book_id) AS total_books
FROM AUTHOR a
JOIN BOOK b ON a.author_id = b.author_id
GROUP BY a.author_id, a.name
HAVING COUNT(b.book_id) >= 2
ORDER BY total_books DESC, a.name;

-- F2.3
-- (c) total, smallest and largest price of the whole library
SELECT SUM(price) AS total_price, MIN(price) AS smallest_price, MAX(price) AS largest_price
FROM BOOK;

-- F2.4
-- (a) loans not returned yet, with the book title and the member name
SELECT l.loan_id, b.title AS book, m.name AS member, l.loan_date
FROM LOAN l
JOIN BOOK b ON l.book_id = b.book_id
JOIN MEMBER m ON l.member_id = m.member_id
WHERE l.return_date IS NULL
ORDER BY l.loan_date;

-- F2.4
-- (b) members who never borrowed a book
SELECT m.member_id, m.name, m.email, m.join_date
FROM MEMBER m
LEFT JOIN LOAN l ON m.member_id = l.member_id
WHERE l.loan_id IS NULL;

-- F2.4
-- (c) books that were never borrowed
SELECT b.book_id, b.title, b.price
FROM BOOK b
LEFT JOIN LOAN l ON b.book_id = l.book_id
WHERE l.loan_id IS NULL
ORDER BY b.book_id;

-- F2.5
-- (a) the 3 books with the most loans
SELECT b.title, COUNT(l.loan_id) AS times_borrowed
FROM BOOK b
JOIN LOAN l ON b.book_id = l.book_id
GROUP BY b.book_id, b.title
ORDER BY times_borrowed DESC, b.title
LIMIT 3;

-- F2.5
-- (b) the member with the most loans
SELECT m.name AS member, COUNT(l.loan_id) AS total_loans
FROM MEMBER m
JOIN LOAN l ON m.member_id = l.member_id
GROUP BY m.member_id, m.name
ORDER BY total_loans DESC, m.name
LIMIT 1;

-- F2.6
-- (a) every author with the number of books, including authors with 0 books
SELECT a.author_id, a.name AS author, a.country, COUNT(b.book_id) AS total_books
FROM AUTHOR a
LEFT JOIN BOOK b ON a.author_id = b.author_id
GROUP BY a.author_id, a.name, a.country
ORDER BY total_books DESC, a.name;

-- F2.6
-- (b) books whose author and publisher come from the same country
SELECT b.title AS book, a.name AS author, p.name AS publisher, a.country
FROM BOOK b
JOIN AUTHOR a ON b.author_id = a.author_id
JOIN PUBLISHER p ON b.publisher_id = p.publisher_id
WHERE a.country = p.country
ORDER BY a.country, b.title;
