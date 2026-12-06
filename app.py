
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os
import uuid
from werkzeug.utils import secure_filename

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY", "bookloop_secret_key")

# Maximum image size: 5 MB
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

# Database
DATABASE = os.path.join(app.root_path, "database.db")

# Image upload folder
UPLOAD_FOLDER = os.path.join(app.root_path, "static", "uploads")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Allowed image extensions
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}

# Create upload folder
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# CHECK IMAGE FORMAT
def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# DATABASE CONNECTION
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# CREATE DATABASE TABLE
def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            category TEXT NOT NULL,
            book_condition TEXT NOT NULL,
            description TEXT,
            image TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    count = conn.execute(
        "SELECT COUNT(*) FROM books"
    ).fetchone()[0]

    if count == 0:
        sample_books = [
            (
                "The Alchemist", "Paulo Coelho", "Fiction",
                "Like New",
                "A wonderful story about following your dreams.",
                "https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=500"
            ),
            (
                "Atomic Habits", "James Clear", "Self Help",
                "Good",
                "Learn how small habits create big changes.",
                "https://images.unsplash.com/photo-1512820790803-83ca734da794?w=500"
            ),
            (
                "Rich Dad Poor Dad", "Robert Kiyosaki", "Finance",
                "Like New",
                "A book about financial education.",
                "https://images.unsplash.com/photo-1543002588-bfa74002ed7e?w=500"
            ),
            (
                "Ikigai", "Hector Garcia", "Lifestyle",
                "Good",
                "Discover your reason for being.",
                "https://images.unsplash.com/photo-1519682337058-a94d519337bc?w=500"
            )
        ]

    with conn.cursor()as cur:
        cur.executemany("""
            INSERT INTO books
            (title, author, category, book_condition, description, image)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, sample_books)

    conn.commit()
    conn.close()


# HOMEPAGE
@app.route("/")
def home():

    search = request.args.get("q", "").strip()

    conn = get_db_connection()

    if search:
        books = conn.execute("""
            SELECT * FROM books
            WHERE title LIKE ?
            OR author LIKE ?
            OR category LIKE ?
            ORDER BY id DESC
        """, (
            f"%{search}%",
            f"%{search}%",
            f"%{search}%"
        )).fetchall()
    else:
        books = conn.execute("""
            SELECT * FROM books ORDER BY id DESC
        """).fetchall()

    conn.close()

    return render_template(
        "index.html",
        books=books,
        search=search
    )


# ADD BOOK
@app.route("/add-book", methods=["GET", "POST"])
def add_book():

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        category = request.form.get("category", "").strip()
        book_condition = request.form.get("condition", "").strip()
        description = request.form.get("description", "").strip()

        image_file = request.files.get("image")
        image_path = ""

        # Check required fields
        if not title or not author or not category or not book_condition:
            flash("Please fill in all required fields.", "error")
            return redirect(url_for("add_book"))

        # Handle uploaded image
        if image_file and image_file.filename:

            if not allowed_file(image_file.filename):
                flash(
                    "Please upload a JPG, JPEG, PNG or WEBP image.",
                    "error"
                )
                return redirect(url_for("add_book"))

            original_name = secure_filename(image_file.filename)

            if not original_name or "." not in original_name:
                flash("Invalid image filename.", "error")
                return redirect(url_for("add_book"))

            extension = original_name.rsplit(".", 1)[1].lower()

            # Generate unique filename
            filename = f"{uuid.uuid4().hex}.{extension}"

            save_path = os.path.join(
                app.config["UPLOAD_FOLDER"],
                filename
            )

            try:
                image_file.save(save_path)
            except OSError:
                app.logger.exception("Image upload failed")
                flash("Could not save the image. Please try again.", "error")
                return redirect(url_for("add_book"))

            # Save relative image path in database
            image_path = f"uploads/{filename}"

        # Save book details in database
        conn = get_db_connection()

        try:
            conn.execute("""
                INSERT INTO books
                (title, author, category, book_condition, description, image)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                title,
                author,
                category,
                book_condition,
                description,
                image_path
            ))

            conn.commit()

        except sqlite3.Error:
            conn.rollback()
            app.logger.exception("Could not add book to database")
            flash("Could not add your book. Please try again.", "error")
            return redirect(url_for("add_book"))

        finally:
            conn.close()

        flash("Your book has been added successfully!", "success")

        return redirect(url_for("books"))

    return render_template("add_book.html")


# ALL BOOKS PAGE
@app.route("/books")
def books():

    conn = get_db_connection()

    all_books = conn.execute("""
        SELECT * FROM books ORDER BY id DESC
    """).fetchall()

    conn.close()

    return render_template(
        "books.html",
        books=all_books
    )


# IMAGE TOO LARGE ERROR
@app.errorhandler(413)
def file_too_large(error):

    flash("Image is too large. Maximum size is 5 MB.", "error")

    return redirect(url_for("add_book"))


# INITIALIZE DATABASE
init_db()


if __name__ == "__main__":
    app.run(debug=True)