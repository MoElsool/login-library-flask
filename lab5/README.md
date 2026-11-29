# Lab 5: Complex Queries in SQL (Company and Library)
## 1. Team

| Name | ID 
|------|----
| Mohamed Osama | 2304071
| Seif El-din Tarek | 2304080 

Introduction to Database Systems, Alexandria National University, Fall 2026.

This repository has the two problems of Lab 5 and the website. The website is the Lab 2 login application, continued through Lab 3 (library books and authors) and Lab 4 (search and report pages), and now with the six new pages of Lab 5 (nested queries, set operators, CASE, COALESCE and a view).

## 2. What is in this folder

| File | What it is |
|---|---|
| problem1_DDL.sql | creates the `company` database with its five tables (EMPLOYEE with `super_ssn`, DEPARTMENT, PROJECT, WORKS_ON, DEPENDENT) |
| problem1_DML.sql | inserts the rows (8 employees, 5 departments, 5 projects, 9 works_on rows, 4 dependents) |
| problem1_Answers.txt | the SQL and the output for Q1.1 to Q1.11 |
| problem2_DDL.sql | creates the `library` database with its seven tables (AUTHOR, PUBLISHER, CATEGORY, BOOK, MEMBER, LOAN, REVIEW) and the view `book_details` (bonus) |
| problem2_DML.sql | seed data (10 authors, 3 publishers, 4 categories, 18 books, 5 members, 12 loans, 11 reviews) |
| problem2_Queries.sql | the SQL of the new pages F2.1 to F2.6, each one after a `-- F2.x` comment |
| website/ | the website with the library pages and the new pages of Lab 5 |

## 3. Technology

- **Back end:** Python 3, Flask, PyMySQL (plain SQL with `%s` parameters, no ORM), bcrypt, python-dotenv
- **Front end:** HTML, CSS (own stylesheet), JavaScript
- **Database:** MySQL. Three databases are used: `company` (Problem 1), `library` (Problem 2) and `registration` (the Lab 2 users).

## 4. How to run it (from an empty machine)

1. Install **Python 3**, **MySQL Server 8.0.31 or later** (`INTERSECT` and `EXCEPT` need it) and **Git**. Check with `mysql -u root -p -e "SELECT VERSION();"`.
2. Clone the repository and open the folder:
   ```
   git clone <repository-url>
   cd <repository-folder>
   ```
3. Build the databases. Each DDL file drops and recreates its database, so these commands can be run again at any time. Run the DDL before the DML:
   ```
   mysql -u root -p < problem1_DDL.sql
   mysql -u root -p < problem1_DML.sql
   mysql -u root -p < problem2_DDL.sql
   mysql -u root -p < problem2_DML.sql
   mysql -u root -p < website/database/schema.sql
   ```
   The last line builds the `registration` database used by the login of the website.
4. Go to the website folder, create and activate a virtual environment:
   ```
   cd website
   python -m venv venv
   venv\Scripts\activate          (Windows)
   source venv/bin/activate        (Linux / macOS)
   ```
5. Install the dependencies:
   ```
   pip install -r requirements.txt
   ```
6. Copy `.env.example` to `.env` and fill in your values (`DB_HOST`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`, `DB_PORT`, `SECRET_KEY`). `DB_LIBRARY_NAME` is the name of the library database and is already set to `library`.
7. Start the server:
   ```
   python main.py
   ```
8. Open http://127.0.0.1:5000 in the browser, register a new account (or log in). You land on the library page, and the menu on top leads to all the pages.

To try the Problem 1 queries by hand: `mysql -u root -p company`. To run the queries of the new pages: `mysql -u root -p < problem2_Queries.sql`.

## 5. Lab 5 pages (Problem 2)

The six new pages are in the menu (the last six buttons) and need a logged-in user. Each page runs the SQL of `problem2_Queries.sql` with the same comment number, `-- F2.1` to `-- F2.6`.

| Page | Address | What it shows |
|---|---|---|
| F2.1 Above average | `/library/above-average` | books that cost more than the average price of the library, most expensive first, with the average in each row (scalar subquery) |
| F2.2 Never borrowed | `/library/never-borrowed` | (a) books that were never borrowed, (b) members who never borrowed (`NOT EXISTS`); same rows as the `LEFT JOIN` of Lab 4 |
| F2.3 Best of category | `/library/best-of-category` | (a) the most expensive book of each category, (b) books that cost more than the average of their own category (correlated subquery) |
| F2.4 Active members | `/library/active-members` | (a) the average number of loans per member (members with 0 loans count) and the members above it (derived table), (b) authors with at least one borrowed book (`EXISTS`) |
| F2.5 Reviews | `/library/reviews` | (a) every book with its number of reviews, its average rating (0 if none) and a label: Excellent (4.5 or more), Good (3.5 or more), Fair, No review (`LEFT JOIN`, `CASE`, `COALESCE`), (b) books above the average of all the ratings (`HAVING`) |
| F2.6 Countries and people | `/library/countries-people` | (a) countries of the authors and of the publishers (`UNION`), (b) countries with both (`INTERSECT`), (c) countries with an author and no publisher (`EXCEPT`), (d) authors and members in one list with a `type` column |

- **New table REVIEW:** `review_id`, `book_id`, `member_id`, `rating`, `review_date`. `rating` must be between 1 and 5 (`CHECK`), a member can review a book only once (`UNIQUE (book_id, member_id)`), and when a book is deleted its reviews are deleted too (`ON DELETE CASCADE`).
- **Bonus, view `book_details`:** the join of BOOK, AUTHOR, PUBLISHER and CATEGORY, created in `problem2_DDL.sql`. F2.1 and F2.3 read from it instead of repeating the joins.
- **Seed data of Lab 5:** 11 reviews. Book 1 (Palace Walk) and book 4 have 2 reviews with different ratings (5 and 4); 10 books have no review; the average of all the ratings is 3.73, and 5 books are above it. The average price of the library is 11.11, and 7 books cost more. The average number of loans per member is 2.4, and 3 members are above it. Colombia, Brazil, Russia, Japan and Turkey have an author and no publisher; Spain has a publisher and no author.

## 6. Lab 4 pages

All the new pages are in the menu under the title of the library page and need a logged-in user. The SQL of each page is also in `problem2_Queries.sql`, so it can be run in the MySQL client.

| Page | Address | What it shows |
|---|---|---|
| F2.1 Search books | `/library/search` | form with a title keyword (`LIKE`), a minimum and a maximum price (`BETWEEN`) and a category list; the matching books, cheapest first. Every field is optional. |
| F2.2 Catalogue | `/library/catalogue` | all the books with the author, publisher and category names (`JOIN`) |
| F2.3 Reports | `/library/reports` | (a) books and average price of each category, (b) authors with at least 2 books (`HAVING`), (c) total, smallest and largest price |
| F2.4 Loans | `/library/loans` | (a) loans not returned yet, (b) members who never borrowed, (c) books never borrowed (`LEFT JOIN`) |
| F2.5 Most borrowed | `/library/most-borrowed` | the 3 books with the most loans and the member with the most loans (`ORDER BY`, `LIMIT`) |
| F2.6 Authors and books | `/library/authors-books` | (a) every author with the number of books, also the authors with 0, (b) the books whose author and publisher are from the same country |

- **Bonus, placeholders:** the search form of F2.1 does not build the SQL text with what the user typed. The title, the prices and the category are sent as parameters (`%s`) to PyMySQL, and only the `AND b.category_id = %s` part is added to the query when a category is chosen.
- **Checks:** a price that is not a number, or a minimum bigger than the maximum, is refused with a message and no query is run.

### Borrow a book (extra)

The page `/library/borrow` lets a member borrow a book:

- Choose the book (only the books that are not borrowed now), the member and the number of days (1 to 60). The loan is saved with today as `loan_date` and today plus the days as `due_date`.
- The price of the book is added to the member: the page shows the total price of the books each member has now. When the book is returned (the **Return** button, which sets `return_date`), its price is taken off again.
- A book that is already borrowed, a member that does not exist and a wrong number of days are refused with a message.
- For this, the table LOAN has one more column, `due_date`, after `loan_date`.

### Seed data

The data of `problem2_DML.sql` has what the discussion needs: Naguib Mahfouz and Taha Hussein are both from Egypt; Elif Shafak has no books; Naguib Mahfouz wrote 3 books; Dar El Shorouk is a publisher from Egypt (like two authors) and Penguin Books from the United Kingdom (like three authors); "The Brothers Karamazov" (16.50) and "Kafka on the Shore" (15.75) cost between 15 and 20; many books were never borrowed; Mariam Samir has no loans; three loans have no `return_date` yet.

## 7. Lab 3 pages (books and authors)

These pages came from Lab 3 and are only adjusted to the new schema. The `/library` page shows the table of books and the table of authors.

- **Add, edit and delete** a book or an author with the buttons of the page. A book now has a **publish year** (optional), a **publisher** and a **category**, chosen from lists, together with its author.
- **Book page and author page:** click a title or a name. The book page shows the publisher and the category too.
- **Delete an author:** the books of that author are deleted too (`ON DELETE CASCADE`), and so are the loans of those books.
- **Read a book:** optional PDF upload, shown as a **Read book** button on the page of the book.
- **Images:** optional cover (books) and photo (authors), saved in `website/app/static/uploads/`.
- **Checks on the server:** an empty title or name, a wrong price or year, and an author, publisher or category that does not exist are refused with a message.

## 8. Lab 2 features (login)

The Lab 2 login as described in the Lab 2 report.

- **Register and login:** name, e-mail and password with bcrypt hashes. A duplicate e-mail shows `Email Already Exists`, a wrong login shows `Invalid email or password`.
- **Checks in the browser and on the server**, with the exact messages of the lab.
- **Bonus:** dark mode (the button on every page).
