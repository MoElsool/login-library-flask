import os
import re
import glob
import pymysql
from datetime import date, timedelta
import bcrypt
from dotenv import load_dotenv
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    abort,
    send_from_directory,
)

load_dotenv()

app = Flask(__name__, template_folder="app/templates", static_folder="app/static")
app.secret_key = os.getenv("SECRET_KEY")
if not app.secret_key:
    raise RuntimeError("SECRET_KEY is missing. Copy .env.example to .env")


def get_db():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "registration"),
        port=int(os.getenv("DB_PORT", 3306)),
        cursorclass=pymysql.cursors.DictCursor,
    )


EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MAX_PASSWORD_BYTES = 72  # bcrypt rejects anything longer


def validate_title(title):
    if not title.strip():
        return "Title is required"
    if len(title) > 200:
        return "Title is too long (200 characters at most)"
    return None


@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("library"))
    return redirect(url_for("login"))


# ----------------- REGISTER -----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        errors = []
        if not name:
            errors.append("Name is required")
        elif len(name) > 100:
            errors.append("Name is too long (100 characters at most)")
        if not email:
            errors.append("Email is required")
        elif len(email) > 255:
            errors.append("Email is too long (255 characters at most)")
        elif not EMAIL_RE.match(email):
            errors.append("Email format is invalid")
        if not password:
            errors.append("Password is required")
        elif len(password.encode("utf-8")) > MAX_PASSWORD_BYTES:
            errors.append("Password is too long (72 bytes at most)")
        if not confirm_password:
            errors.append("Confirm password is required")
        if password and confirm_password and password != confirm_password:
            errors.append("Passwords do not match")

        if errors:
            for err in errors:
                flash(err, "error")
            return render_template("register.html", name=name, email=email)

        password_hash = bcrypt.hashpw(
            password.encode("utf-8"), bcrypt.gensalt()
        ).decode("utf-8")

        conn = get_db()
        try:
            with conn.cursor() as cursor:
                sql = "INSERT INTO users (email, name, password_hash) VALUES (%s, %s, %s);"
                cursor.execute(sql, (email, name, password_hash))
                new_id = cursor.lastrowid
            conn.commit()

            session["user_id"] = new_id
            session["name"] = name
            return redirect(url_for("library"))
        except pymysql.err.IntegrityError as e:
            if e.args[0] == 1062:
                flash("Email Already Exists", "error")
            else:
                flash("Database error occurred", "error")
            return render_template("register.html", name=name, email=email)
        finally:
            conn.close()

    return render_template("register.html")


# ----------------- LOGIN -----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        errors = []
        if not email:
            errors.append("Email is required")
        if not password:
            errors.append("Password is required")

        if errors:
            for err in errors:
                flash(err, "error")
            return render_template("login.html", email=email)

        conn = get_db()
        try:
            with conn.cursor() as cursor:
                sql = "SELECT user_id, name, password_hash FROM users WHERE email = %s;"
                cursor.execute(sql, (email,))
                user = cursor.fetchone()

            if (
                user
                and len(password.encode("utf-8")) <= MAX_PASSWORD_BYTES
                and bcrypt.checkpw(
                    password.encode("utf-8"), user["password_hash"].encode("utf-8")
                )
            ):
                session["user_id"] = user["user_id"]
                session["name"] = user["name"]
                return redirect(url_for("library"))
            else:
                flash("Invalid email or password", "error")
                return render_template("login.html", email=email)
        finally:
            conn.close()

    return render_template("login.html")


# ----------------- LOGOUT -----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


LIBRARY_IMAGE_TYPES = {"png", "jpg", "jpeg", "webp", "gif"}
upload_dir = os.path.join(app.static_folder, "uploads")
book_dir = os.path.join(os.path.dirname(app.static_folder), "book_files")


def get_library_db():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_LIBRARY_NAME", "library"),
        port=int(os.getenv("DB_PORT", 3306)),
        cursorclass=pymysql.cursors.DictCursor,
    )


def run_library(sql, args=(), fetch="all"):
    conn = get_library_db()
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, args)
            if fetch == "all":
                result = cursor.fetchall()
            elif fetch == "one":
                result = cursor.fetchone()
            else:
                result = cursor.lastrowid
        conn.commit()
        return result
    finally:
        conn.close()


def image_for(kind, item_id):
    for path in glob.glob(os.path.join(upload_dir, kind, str(item_id) + ".*")):
        name = os.path.basename(path)
        return url_for(
            "static",
            filename="uploads/" + kind + "/" + name,
            v=int(os.path.getmtime(path)),
        )
    return None


def remove_image(kind, item_id):
    for path in glob.glob(os.path.join(upload_dir, kind, str(item_id) + ".*")):
        os.remove(path)


def save_image(kind, item_id, file):
    if file is None or file.filename == "":
        return
    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in LIBRARY_IMAGE_TYPES:
        flash("Image was not saved. Use a png, jpg, jpeg, webp or gif file.", "error")
        return
    folder = os.path.join(upload_dir, kind)
    os.makedirs(folder, exist_ok=True)
    remove_image(kind, item_id)
    file.save(os.path.join(folder, str(item_id) + "." + ext))


def has_book_file(book_id):
    return os.path.exists(os.path.join(book_dir, str(book_id) + ".pdf"))


def remove_book_file(book_id):
    path = os.path.join(book_dir, str(book_id) + ".pdf")
    if os.path.exists(path):
        os.remove(path)


def save_book_file(book_id, file):
    if file is None or file.filename == "":
        return
    if not file.filename.lower().endswith(".pdf") or file.stream.read(5) != b"%PDF-":
        flash("Book file was not saved. Use a PDF file.", "error")
        return
    file.stream.seek(0)
    os.makedirs(book_dir, exist_ok=True)
    file.save(os.path.join(book_dir, str(book_id) + ".pdf"))


def valid_price(text):
    try:
        value = float(text)
    except ValueError:
        return False
    return 0 <= value < 100000000


def check_book(title, price, year, author_id, publisher_id, category_id):
    errors = []
    if not title:
        errors.append("Title is required")
    elif len(title) > 100:
        errors.append("Title is too long (100 characters at most)")
    if not price:
        errors.append("Price is required")
    elif not valid_price(price):
        errors.append("Price must be a number, 0 or more")
    if year and not (year.isdigit() and 1 <= int(year) <= 2100):
        errors.append("Year must be a whole number between 1 and 2100")
    if not author_id:
        errors.append("Author is required")
    elif not run_library(
        "SELECT author_id FROM AUTHOR WHERE author_id = %s;", (author_id,), fetch="one"
    ):
        errors.append("This author does not exist")
    if not publisher_id:
        errors.append("Publisher is required")
    elif not run_library(
        "SELECT publisher_id FROM PUBLISHER WHERE publisher_id = %s;",
        (publisher_id,),
        fetch="one",
    ):
        errors.append("This publisher does not exist")
    if not category_id:
        errors.append("Category is required")
    elif not run_library(
        "SELECT category_id FROM CATEGORY WHERE category_id = %s;",
        (category_id,),
        fetch="one",
    ):
        errors.append("This category does not exist")
    return errors


def book_choices():
    # the lists for the three drop-downs of the book form
    authors = run_library("SELECT author_id, name FROM AUTHOR ORDER BY name;")
    publishers = run_library("SELECT publisher_id, name FROM PUBLISHER ORDER BY name;")
    categories = run_library("SELECT category_id, name FROM CATEGORY ORDER BY name;")
    return authors, publishers, categories


def check_author(name, country):
    errors = []
    if not name:
        errors.append("Name is required")
    elif len(name) > 50:
        errors.append("Name is too long (50 characters at most)")
    if len(country) > 50:
        errors.append("Country is too long (50 characters at most)")
    return errors


@app.route("/library")
def library():
    if "user_id" not in session:
        return redirect(url_for("login"))

    books = run_library("SELECT * FROM BOOK ORDER BY book_id;")
    authors = run_library("SELECT * FROM AUTHOR ORDER BY author_id;")
    for b in books:
        b["cover"] = image_for("books", b["book_id"])
    for a in authors:
        a["photo"] = image_for("authors", a["author_id"])
    return render_template(
        "library.html", books=books, authors=authors, name=session.get("name")
    )


@app.route("/library/books/<int:book_id>")
def book_detail(book_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    book = run_library(
        "SELECT b.*, p.name AS publisher, c.name AS category "
        "FROM BOOK b "
        "JOIN PUBLISHER p ON b.publisher_id = p.publisher_id "
        "JOIN CATEGORY c ON b.category_id = c.category_id "
        "WHERE b.book_id = %s;",
        (book_id,),
        fetch="one",
    )
    if book is None:
        abort(404)
    author = run_library(
        "SELECT * FROM AUTHOR WHERE author_id = %s;", (book["author_id"],), fetch="one"
    )
    book["cover"] = image_for("books", book_id)
    return render_template(
        "book_detail.html", book=book, author=author, has_file=has_book_file(book_id)
    )


@app.route("/library/books/read/<int:book_id>")
def read_book(book_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    if not has_book_file(book_id):
        abort(404)
    return send_from_directory(
        book_dir, str(book_id) + ".pdf", mimetype="application/pdf"
    )


@app.route("/library/books/add", methods=["GET", "POST"])
def add_book():
    if "user_id" not in session:
        return redirect(url_for("login"))

    authors, publishers, categories = book_choices()
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        price = request.form.get("price", "").strip()
        year = request.form.get("publish_year", "").strip()
        author_id = request.form.get("author_id", "")
        publisher_id = request.form.get("publisher_id", "")
        category_id = request.form.get("category_id", "")
        errors = check_book(title, price, year, author_id, publisher_id, category_id)
        if errors:
            for err in errors:
                flash(err, "error")
            form = {
                "title": title,
                "price": price,
                "publish_year": year,
                "author_id": author_id,
                "publisher_id": publisher_id,
                "category_id": category_id,
            }
            return render_template(
                "book_form.html",
                book=form,
                authors=authors,
                publishers=publishers,
                categories=categories,
                editing=False,
            )

        new_id = run_library(
            "INSERT INTO BOOK (title, price, publish_year, author_id, publisher_id, category_id) "
            "VALUES (%s, %s, %s, %s, %s, %s);",
            (title, price, year or None, author_id, publisher_id, category_id),
            fetch=None,
        )
        save_image("books", new_id, request.files.get("cover"))
        save_book_file(new_id, request.files.get("book_file"))
        flash("Book added", "success")
        return redirect(url_for("library"))

    return render_template(
        "book_form.html",
        book={},
        authors=authors,
        publishers=publishers,
        categories=categories,
        editing=False,
    )


@app.route("/library/books/edit/<int:book_id>", methods=["GET", "POST"])
def edit_book(book_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    book = run_library(
        "SELECT * FROM BOOK WHERE book_id = %s;", (book_id,), fetch="one"
    )
    if book is None:
        abort(404)
    authors, publishers, categories = book_choices()

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        price = request.form.get("price", "").strip()
        year = request.form.get("publish_year", "").strip()
        author_id = request.form.get("author_id", "")
        publisher_id = request.form.get("publisher_id", "")
        category_id = request.form.get("category_id", "")
        errors = check_book(title, price, year, author_id, publisher_id, category_id)
        if errors:
            for err in errors:
                flash(err, "error")
            form = {
                "book_id": book_id,
                "title": title,
                "price": price,
                "publish_year": year,
                "author_id": author_id,
                "publisher_id": publisher_id,
                "category_id": category_id,
                "cover": image_for("books", book_id),
            }
            return render_template(
                "book_form.html",
                book=form,
                authors=authors,
                publishers=publishers,
                categories=categories,
                editing=True,
                has_file=has_book_file(book_id),
            )

        run_library(
            "UPDATE BOOK SET title = %s, price = %s, publish_year = %s, author_id = %s, "
            "publisher_id = %s, category_id = %s WHERE book_id = %s;",
            (title, price, year or None, author_id, publisher_id, category_id, book_id),
            fetch=None,
        )
        save_image("books", book_id, request.files.get("cover"))
        save_book_file(book_id, request.files.get("book_file"))
        flash("Book updated", "success")
        return redirect(url_for("library"))

    book["cover"] = image_for("books", book_id)
    return render_template(
        "book_form.html",
        book=book,
        authors=authors,
        publishers=publishers,
        categories=categories,
        editing=True,
        has_file=has_book_file(book_id),
    )


@app.route("/library/books/delete/<int:book_id>", methods=["POST"])
def delete_book(book_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    run_library("DELETE FROM BOOK WHERE book_id = %s;", (book_id,), fetch=None)
    remove_image("books", book_id)
    remove_book_file(book_id)
    flash("Book removed", "success")
    return redirect(url_for("library"))


@app.route("/library/authors/<int:author_id>")
def author_detail(author_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    author = run_library(
        "SELECT * FROM AUTHOR WHERE author_id = %s;", (author_id,), fetch="one"
    )
    if author is None:
        abort(404)
    books = run_library(
        "SELECT * FROM BOOK WHERE author_id = %s ORDER BY book_id;", (author_id,)
    )
    for b in books:
        b["cover"] = image_for("books", b["book_id"])
    author["photo"] = image_for("authors", author_id)
    return render_template("author_detail.html", author=author, books=books)


@app.route("/library/authors/add", methods=["GET", "POST"])
def add_author():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        country = request.form.get("country", "").strip()
        errors = check_author(name, country)
        if errors:
            for err in errors:
                flash(err, "error")
            form = {"name": name, "country": country}
            return render_template("author_form.html", author=form, editing=False)

        new_id = run_library(
            "INSERT INTO AUTHOR (name, country) VALUES (%s, %s);",
            (name, country or None),
            fetch=None,
        )
        save_image("authors", new_id, request.files.get("photo"))
        flash("Author added", "success")
        return redirect(url_for("library"))

    return render_template("author_form.html", author={}, editing=False)


@app.route("/library/authors/edit/<int:author_id>", methods=["GET", "POST"])
def edit_author(author_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    author = run_library(
        "SELECT * FROM AUTHOR WHERE author_id = %s;", (author_id,), fetch="one"
    )
    if author is None:
        abort(404)

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        country = request.form.get("country", "").strip()
        errors = check_author(name, country)
        if errors:
            for err in errors:
                flash(err, "error")
            form = {
                "author_id": author_id,
                "name": name,
                "country": country,
                "photo": image_for("authors", author_id),
            }
            return render_template("author_form.html", author=form, editing=True)

        run_library(
            "UPDATE AUTHOR SET name = %s, country = %s WHERE author_id = %s;",
            (name, country or None, author_id),
            fetch=None,
        )
        save_image("authors", author_id, request.files.get("photo"))
        flash("Author updated", "success")
        return redirect(url_for("library"))

    author["photo"] = image_for("authors", author_id)
    return render_template("author_form.html", author=author, editing=True)


@app.route("/library/authors/delete/<int:author_id>", methods=["POST"])
def delete_author(author_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    books = run_library("SELECT book_id FROM BOOK WHERE author_id = %s;", (author_id,))
    run_library("DELETE FROM AUTHOR WHERE author_id = %s;", (author_id,), fetch=None)
    for b in books:
        remove_image("books", b["book_id"])
        remove_book_file(b["book_id"])
    remove_image("authors", author_id)
    flash("Author removed together with their books", "success")
    return redirect(url_for("library"))


# ----------------- LAB 4 PAGES -----------------
# F2.1 Search books
@app.route("/library/search")
def search_books():
    if "user_id" not in session:
        return redirect(url_for("login"))

    categories = run_library("SELECT category_id, name FROM CATEGORY ORDER BY name;")
    title = request.args.get("title", "").strip()
    min_price = request.args.get("min_price", "").strip()
    max_price = request.args.get("max_price", "").strip()
    category_id = request.args.get("category_id", "")
    searched = bool(request.args)
    books = []

    if searched:
        errors = []
        if min_price and not valid_price(min_price):
            errors.append("Minimum price must be a number, 0 or more")
        if max_price and not valid_price(max_price):
            errors.append("Maximum price must be a number, 0 or more")
        if (
            not errors
            and min_price
            and max_price
            and float(min_price) > float(max_price)
        ):
            errors.append("Minimum price is bigger than the maximum price")

        if errors:
            for err in errors:
                flash(err, "error")
            searched = False
        else:
            # the user text goes in as parameters (%s), never inside the SQL text
            sql = (
                "SELECT b.book_id, b.title, b.price, b.publish_year, c.name AS category "
                "FROM BOOK b JOIN CATEGORY c ON b.category_id = c.category_id "
                "WHERE b.title LIKE %s AND b.price BETWEEN %s AND %s"
            )
            args = ["%" + title + "%", min_price or 0, max_price or 99999999]
            if category_id:
                sql += " AND b.category_id = %s"
                args.append(category_id)
            sql += " ORDER BY b.price ASC;"
            books = run_library(sql, tuple(args))

    return render_template(
        "search.html",
        books=books,
        categories=categories,
        searched=searched,
        title=title,
        min_price=min_price,
        max_price=max_price,
        category_id=category_id,
    )


# F2.2 Catalogue
@app.route("/library/catalogue")
def catalogue():
    if "user_id" not in session:
        return redirect(url_for("login"))

    books = run_library(
        "SELECT b.book_id, b.title, a.name AS author, p.name AS publisher, "
        "c.name AS category, b.publish_year, b.price "
        "FROM BOOK b "
        "JOIN AUTHOR a ON b.author_id = a.author_id "
        "JOIN PUBLISHER p ON b.publisher_id = p.publisher_id "
        "JOIN CATEGORY c ON b.category_id = c.category_id "
        "ORDER BY b.book_id;"
    )
    return render_template("catalogue.html", books=books)


# F2.3 Reports
@app.route("/library/reports")
def reports():
    if "user_id" not in session:
        return redirect(url_for("login"))

    by_category = run_library(
        "SELECT c.name AS category, COUNT(b.book_id) AS total_books, AVG(b.price) AS average_price "
        "FROM CATEGORY c JOIN BOOK b ON c.category_id = b.category_id "
        "GROUP BY c.category_id, c.name ORDER BY c.name;"
    )
    busy_authors = run_library(
        "SELECT a.name AS author, COUNT(b.book_id) AS total_books "
        "FROM AUTHOR a JOIN BOOK b ON a.author_id = b.author_id "
        "GROUP BY a.author_id, a.name "
        "HAVING COUNT(b.book_id) >= 2 "
        "ORDER BY total_books DESC, a.name;"
    )
    prices = run_library(
        "SELECT SUM(price) AS total_price, MIN(price) AS smallest_price, "
        "MAX(price) AS largest_price FROM BOOK;",
        fetch="one",
    )
    return render_template(
        "reports.html",
        by_category=by_category,
        busy_authors=busy_authors,
        prices=prices,
    )


# F2.4 Loans
@app.route("/library/loans")
def loans():
    if "user_id" not in session:
        return redirect(url_for("login"))

    not_returned = run_library(
        "SELECT l.loan_id, b.title AS book, m.name AS member, l.loan_date "
        "FROM LOAN l "
        "JOIN BOOK b ON l.book_id = b.book_id "
        "JOIN MEMBER m ON l.member_id = m.member_id "
        "WHERE l.return_date IS NULL ORDER BY l.loan_date;"
    )
    no_loan_members = run_library(
        "SELECT m.member_id, m.name, m.email, m.join_date "
        "FROM MEMBER m LEFT JOIN LOAN l ON m.member_id = l.member_id "
        "WHERE l.loan_id IS NULL;"
    )
    never_borrowed = run_library(
        "SELECT b.book_id, b.title, b.price "
        "FROM BOOK b LEFT JOIN LOAN l ON b.book_id = l.book_id "
        "WHERE l.loan_id IS NULL ORDER BY b.book_id;"
    )
    return render_template(
        "loans.html",
        not_returned=not_returned,
        no_loan_members=no_loan_members,
        never_borrowed=never_borrowed,
    )


# F2.5 Most borrowed
@app.route("/library/most-borrowed")
def most_borrowed():
    if "user_id" not in session:
        return redirect(url_for("login"))

    top_books = run_library(
        "SELECT b.title, COUNT(l.loan_id) AS times_borrowed "
        "FROM BOOK b JOIN LOAN l ON b.book_id = l.book_id "
        "GROUP BY b.book_id, b.title "
        "ORDER BY times_borrowed DESC, b.title LIMIT 3;"
    )
    top_member = run_library(
        "SELECT m.name AS member, COUNT(l.loan_id) AS total_loans "
        "FROM MEMBER m JOIN LOAN l ON m.member_id = l.member_id "
        "GROUP BY m.member_id, m.name "
        "ORDER BY total_loans DESC, m.name LIMIT 1;",
        fetch="one",
    )
    return render_template(
        "most_borrowed.html", top_books=top_books, top_member=top_member
    )


# F2.6 Authors and books
@app.route("/library/authors-books")
def authors_books():
    if "user_id" not in session:
        return redirect(url_for("login"))

    author_counts = run_library(
        "SELECT a.author_id, a.name AS author, a.country, COUNT(b.book_id) AS total_books "
        "FROM AUTHOR a LEFT JOIN BOOK b ON a.author_id = b.author_id "
        "GROUP BY a.author_id, a.name, a.country "
        "ORDER BY total_books DESC, a.name;"
    )
    same_country = run_library(
        "SELECT b.title AS book, a.name AS author, p.name AS publisher, a.country "
        "FROM BOOK b "
        "JOIN AUTHOR a ON b.author_id = a.author_id "
        "JOIN PUBLISHER p ON b.publisher_id = p.publisher_id "
        "WHERE a.country = p.country ORDER BY a.country, b.title;"
    )
    return render_template(
        "authors_books.html", author_counts=author_counts, same_country=same_country
    )


# ----------------- BORROW A BOOK -----------------
@app.route("/library/borrow", methods=["GET", "POST"])
def borrow():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        book_id = request.form.get("book_id", "")
        member_id = request.form.get("member_id", "")
        days = request.form.get("days", "").strip()

        errors = []
        book = None
        if not book_id:
            errors.append("Choose a book")
        else:
            book = run_library(
                "SELECT book_id, title, price FROM BOOK WHERE book_id = %s;",
                (book_id,),
                fetch="one",
            )
            if book is None:
                errors.append("This book does not exist")
            elif run_library(
                "SELECT loan_id FROM LOAN WHERE book_id = %s AND return_date IS NULL;",
                (book_id,),
                fetch="one",
            ):
                errors.append("This book is already borrowed")
        if not member_id:
            errors.append("Choose a member")
        elif not run_library(
            "SELECT member_id FROM MEMBER WHERE member_id = %s;",
            (member_id,),
            fetch="one",
        ):
            errors.append("This member does not exist")
        if not (days.isdigit() and 1 <= int(days) <= 60):
            errors.append("Days must be a whole number between 1 and 60")

        if errors:
            for err in errors:
                flash(err, "error")
        else:
            today = date.today()
            due = today + timedelta(days=int(days))
            run_library(
                "INSERT INTO LOAN (book_id, member_id, loan_date, due_date) VALUES (%s, %s, %s, %s);",
                (book_id, member_id, today, due),
                fetch=None,
            )
            flash(
                "Borrowed for "
                + days
                + " days, back on "
                + str(due)
                + ". The price of the book ("
                + str(book["price"])
                + ") is added to the member.",
                "success",
            )
        return redirect(url_for("borrow"))

    available = run_library(
        "SELECT b.book_id, b.title, b.price "
        "FROM BOOK b LEFT JOIN LOAN l ON b.book_id = l.book_id AND l.return_date IS NULL "
        "WHERE l.loan_id IS NULL ORDER BY b.title;"
    )
    members = run_library("SELECT member_id, name FROM MEMBER ORDER BY name;")
    open_loans = run_library(
        "SELECT l.loan_id, b.title, b.price, m.name AS member, l.loan_date, l.due_date "
        "FROM LOAN l "
        "JOIN BOOK b ON l.book_id = b.book_id "
        "JOIN MEMBER m ON l.member_id = m.member_id "
        "WHERE l.return_date IS NULL ORDER BY l.due_date;"
    )
    for l in open_loans:
        l["late"] = l["due_date"] is not None and str(l["due_date"]) < str(date.today())
    owed = run_library(
        "SELECT m.name AS member, SUM(b.price) AS total "
        "FROM LOAN l "
        "JOIN BOOK b ON l.book_id = b.book_id "
        "JOIN MEMBER m ON l.member_id = m.member_id "
        "WHERE l.return_date IS NULL "
        "GROUP BY m.member_id, m.name ORDER BY m.name;"
    )
    return render_template(
        "borrow.html",
        available=available,
        members=members,
        open_loans=open_loans,
        owed=owed,
    )


@app.route("/library/return/<int:loan_id>", methods=["POST"])
def return_loan(loan_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    run_library(
        "UPDATE LOAN SET return_date = %s WHERE loan_id = %s AND return_date IS NULL;",
        (date.today(), loan_id),
        fetch=None,
    )
    flash("Book returned", "success")
    return redirect(url_for("borrow"))


<<<<<<< HEAD
# ----------------- LAB 5 PAGES -----------------
# Lab 5 F2.1 Above the average (scalar subquery, uses the view book_details)
@app.route("/library/above-average")
def above_average():
    if "user_id" not in session:
        return redirect(url_for("login"))

    books = run_library(
        "SELECT title, price, (SELECT AVG(price) FROM BOOK) AS average_price "
        "FROM book_details "
        "WHERE price > (SELECT AVG(price) FROM BOOK) "
        "ORDER BY price DESC;"
    )
    return render_template("above_average.html", books=books)


# Lab 5 F2.2 Never borrowed (NOT EXISTS)
@app.route("/library/never-borrowed")
def never_borrowed():
    if "user_id" not in session:
        return redirect(url_for("login"))

    books = run_library(
        "SELECT b.book_id, b.title, b.price FROM BOOK b "
        "WHERE NOT EXISTS (SELECT * FROM LOAN l WHERE l.book_id = b.book_id) "
        "ORDER BY b.book_id;"
    )
    members = run_library(
        "SELECT m.member_id, m.name, m.email, m.join_date FROM MEMBER m "
        "WHERE NOT EXISTS (SELECT * FROM LOAN l WHERE l.member_id = m.member_id) "
        "ORDER BY m.member_id;"
    )
    return render_template("never_borrowed.html", books=books, members=members)


# Lab 5 F2.3 Best of the category (correlated subquery, uses the view book_details)
@app.route("/library/best-of-category")
def best_of_category():
    if "user_id" not in session:
        return redirect(url_for("login"))

    best = run_library(
        "SELECT bd.category, bd.title, bd.price FROM book_details bd "
        "WHERE bd.price = (SELECT MAX(b.price) FROM BOOK b "
        "WHERE b.category_id = bd.category_id) "
        "ORDER BY bd.category;"
    )
    above_category = run_library(
        "SELECT bd.title, bd.category, bd.price FROM book_details bd "
        "WHERE bd.price > (SELECT AVG(b.price) FROM BOOK b "
        "WHERE b.category_id = bd.category_id) "
        "ORDER BY bd.category, bd.price DESC;"
    )
    return render_template(
        "best_of_category.html", best=best, above_category=above_category
    )


# Lab 5 F2.4 Active members (derived table, EXISTS)
@app.route("/library/active-members")
def active_members():
    if "user_id" not in session:
        return redirect(url_for("login"))

    average = run_library(
        "SELECT AVG(t.total_loans) AS average_loans "
        "FROM (SELECT m.member_id, COUNT(l.loan_id) AS total_loans "
        "FROM MEMBER m LEFT JOIN LOAN l ON m.member_id = l.member_id "
        "GROUP BY m.member_id) t;",
        fetch="one",
    )
    active = run_library(
        "SELECT m.name AS member, COUNT(l.loan_id) AS total_loans "
        "FROM MEMBER m JOIN LOAN l ON m.member_id = l.member_id "
        "GROUP BY m.member_id, m.name "
        "HAVING COUNT(l.loan_id) > (SELECT AVG(t.total_loans) "
        "FROM (SELECT COUNT(l2.loan_id) AS total_loans "
        "FROM MEMBER m2 LEFT JOIN LOAN l2 ON m2.member_id = l2.member_id "
        "GROUP BY m2.member_id) t) "
        "ORDER BY total_loans DESC, m.name;"
    )
    authors = run_library(
        "SELECT a.author_id, a.name AS author, a.country FROM AUTHOR a "
        "WHERE EXISTS (SELECT * FROM BOOK b JOIN LOAN l ON b.book_id = l.book_id "
        "WHERE b.author_id = a.author_id) "
        "ORDER BY a.name;"
    )
    return render_template(
        "active_members.html", average=average, active=active, authors=authors
    )


# Lab 5 F2.5 Reviews (LEFT JOIN, CASE, COALESCE, HAVING)
@app.route("/library/reviews")
def reviews():
    if "user_id" not in session:
        return redirect(url_for("login"))

    book_reviews = run_library(
        "SELECT b.book_id, b.title, COUNT(r.review_id) AS total_reviews, "
        "COALESCE(ROUND(AVG(r.rating), 2), 0) AS average_rating, "
        "CASE WHEN COUNT(r.review_id) = 0 THEN 'No review' "
        "WHEN AVG(r.rating) >= 4.5 THEN 'Excellent' "
        "WHEN AVG(r.rating) >= 3.5 THEN 'Good' "
        "ELSE 'Fair' END AS label "
        "FROM BOOK b LEFT JOIN REVIEW r ON b.book_id = r.book_id "
        "GROUP BY b.book_id, b.title "
        "ORDER BY average_rating DESC, b.title;"
    )
    overall = run_library(
        "SELECT ROUND(AVG(rating), 2) AS overall_rating FROM REVIEW;", fetch="one"
    )
    top_rated = run_library(
        "SELECT b.title, COUNT(r.review_id) AS total_reviews, "
        "ROUND(AVG(r.rating), 2) AS average_rating "
        "FROM BOOK b JOIN REVIEW r ON b.book_id = r.book_id "
        "GROUP BY b.book_id, b.title "
        "HAVING AVG(r.rating) > (SELECT AVG(rating) FROM REVIEW) "
        "ORDER BY average_rating DESC, b.title;"
    )
    return render_template(
        "reviews.html",
        book_reviews=book_reviews,
        overall=overall,
        top_rated=top_rated,
    )


# Lab 5 F2.6 Countries and people (UNION, INTERSECT, EXCEPT)
@app.route("/library/countries-people")
def countries_people():
    if "user_id" not in session:
        return redirect(url_for("login"))

    all_countries = run_library(
        "SELECT country FROM AUTHOR UNION SELECT country FROM PUBLISHER "
        "ORDER BY country;"
    )
    both = run_library(
        "SELECT country FROM AUTHOR INTERSECT SELECT country FROM PUBLISHER "
        "ORDER BY country;"
    )
    only_authors = run_library(
        "SELECT country FROM AUTHOR EXCEPT SELECT country FROM PUBLISHER "
        "ORDER BY country;"
    )
    people = run_library(
        "SELECT name, 'Author' AS type FROM AUTHOR "
        "UNION SELECT name, 'Member' FROM MEMBER ORDER BY name;"
    )
    return render_template(
        "countries_people.html",
        all_countries=all_countries,
        both=both,
        only_authors=only_authors,
        people=people,
    )


=======
>>>>>>> 4f04834e4747070a882b5927335c88b8681ccc57
# ----------------- ERRORS -----------------
@app.errorhandler(404)
@app.errorhandler(500)
def handle_error(e):
    return render_template("error.html"), getattr(e, "code", 500)


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
