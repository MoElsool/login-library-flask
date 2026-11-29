USE library;

INSERT INTO AUTHOR (author_id, name, country) VALUES
(1, 'Naguib Mahfouz', 'Egypt'),
(2, 'Agatha Christie', 'United Kingdom'),
(3, 'Gabriel Garcia Marquez', 'Colombia'),
(4, 'Paulo Coelho', 'Brazil'),
(5, 'Taha Hussein', 'Egypt'),
(6, 'George Orwell', 'United Kingdom'),
(7, 'Fyodor Dostoevsky', 'Russia'),
(8, 'Jane Austen', 'United Kingdom'),
(9, 'Haruki Murakami', 'Japan'),
(10, 'Elif Shafak', 'Turkey');

INSERT INTO PUBLISHER (publisher_id, name, country) VALUES
(1, 'Dar El Shorouk', 'Egypt'),
(2, 'Penguin Books', 'United Kingdom'),
(3, 'Alfaguara', 'Spain');

INSERT INTO CATEGORY (category_id, name) VALUES
(1, 'Novel'),
(2, 'Mystery'),
(3, 'Classic'),
(4, 'Autobiography');

INSERT INTO BOOK (book_id, title, price, publish_year, author_id, publisher_id, category_id) VALUES
(1, 'Palace Walk', 12.50, 1956, 1, 1, 1),
(2, 'Midaq Alley', 9.99, 1947, 1, 1, 1),
(3, 'The Thief and the Dogs', 8.75, 1961, 1, 1, 1),
(4, 'Murder on the Orient Express', 11.00, 1934, 2, 2, 2),
(5, 'And Then There Were None', 10.50, 1939, 2, 2, 2),
(6, 'One Hundred Years of Solitude', 14.25, 1967, 3, 3, 1),
(7, 'Love in the Time of Cholera', 13.00, 1985, 3, 3, 1),
(8, 'The Alchemist', 9.50, 1988, 4, 3, 1),
(9, 'The Days', 8.50, 1929, 5, 1, 4),
(10, 'The Tree of Misery', 9.00, 1944, 5, 1, 1),
(11, 'Nineteen Eighty-Four', 10.99, 1949, 6, 2, 3),
(12, 'Animal Farm', 7.99, 1945, 6, 2, 3),
(13, 'Crime and Punishment', 12.00, 1866, 7, 2, 3),
(14, 'The Brothers Karamazov', 16.50, 1880, 7, 2, 3),
(15, 'Pride and Prejudice', 8.99, 1813, 8, 2, 3),
(16, 'Emma', 9.25, 1815, 8, 2, 3),
(17, 'Norwegian Wood', 11.50, 1987, 9, 2, 1),
(18, 'Kafka on the Shore', 15.75, 2002, 9, 2, 1);

INSERT INTO MEMBER (member_id, name, email, join_date) VALUES
(1, 'Sara Hassan', 'sara.hassan@example.com', '2026-01-10'),
(2, 'Omar Khaled', 'omar.khaled@example.com', '2026-02-14'),
(3, 'Nour Ibrahim', 'nour.ibrahim@example.com', '2026-03-22'),
(4, 'Youssef Adel', 'youssef.adel@example.com', '2026-05-30'),
(5, 'Mariam Samir', 'mariam.samir@example.com', '2026-08-01');

INSERT INTO LOAN (loan_id, book_id, member_id, loan_date, due_date, return_date) VALUES
(1, 1, 1, '2026-09-01', '2026-09-15', '2026-09-15'),
(2, 1, 2, '2026-09-10', '2026-09-24', '2026-09-24'),
(3, 1, 3, '2026-10-05', '2026-10-19', NULL),
(4, 4, 1, '2026-09-03', '2026-09-17', '2026-09-17'),
(5, 4, 4, '2026-10-12', '2026-10-26', '2026-10-26'),
(6, 6, 2, '2026-09-20', '2026-10-04', '2026-10-04'),
(7, 6, 3, '2026-10-20', '2026-11-03', NULL),
(8, 8, 1, '2026-10-01', '2026-10-15', '2026-10-14'),
(9, 9, 3, '2026-08-15', '2026-08-29', '2026-08-29'),
(10, 11, 2, '2026-11-02', '2026-11-16', NULL),
(11, 13, 1, '2026-11-05', '2026-11-19', '2026-11-12'),
(12, 15, 4, '2026-08-20', '2026-09-03', '2026-09-03');

INSERT INTO REVIEW (review_id, book_id, member_id, rating, review_date) VALUES
(1, 1, 1, 5, '2026-09-16'),
(2, 1, 2, 4, '2026-09-25'),
(3, 4, 1, 5, '2026-09-18'),
(4, 4, 4, 4, '2026-10-27'),
(5, 6, 2, 5, '2026-10-05'),
(6, 6, 3, 3, '2026-11-04'),
(7, 8, 1, 3, '2026-10-15'),
(8, 9, 3, 4, '2026-08-30'),
(9, 11, 2, 2, '2026-11-17'),
(10, 13, 1, 2, '2026-11-13'),
(11, 15, 4, 4, '2026-09-04');
