
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "bookloop_secret_key"

# Database location
DATABASE = os.path.join(app.root_path, "database.db")


# CONNECT TO DATABASE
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

    # Add sample books only when the table is empty
    count = conn.execute(
        "SELECT COUNT(*) FROM books"
    ).fetchone()[0]

    if count == 0:
        sample_books = [
            (
                "The Alchemist", "Paulo Coelho", "Fiction",
                "Like New", "A wonderful story about following your dreams.",
                "https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=500"
            ),
            (
                "Atomic Habits", "James Clear", "Self Help",
                "Good", "Learn how small habits create big changes.",
                "https://images.unsplash.com/photo-1512820790803-83ca734da794?w=500"
            ),
            (
                "Rich Dad Poor Dad", "Robert Kiyosaki", "Finance",
                "Like New", "A book about financial education.",
                "https://images.unsplash.com/photo-1543002588-bfa74002ed7e?w=500"
            ),
            (
                "Ikigai", "Hector Garcia", "Lifestyle",
                "Good", "Discover your reason for being.",
                "https://images.unsplash.com/photo-1519682337058-a94d519337bc?w=500"
            )
        ]

        conn.executemany("""
            INSERT INTO books
            (title, author, category, book_condition, description, image)
            VALUES (?, ?, ?, ?, ?, ?)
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
            SELECT * FROM books
            ORDER BY id DESC
        """).fetchall()

    conn.close()

    return render_template(
        "index.html",
        books=books,
        search=search
    )


# ADD BOOK PAGE
@app.route("/add-book", methods=["GET", "POST"])
def add_book():

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        category = request.form.get("category", "").strip()
        book_condition = request.form.get("condition", "").strip()
        description = request.form.get("description", "").strip()
        image = request.form.get("image", "").strip()

        if not title or not author or not category or not book_condition:
            flash("Please fill in all required fields.", "error")
            return render_template("add_book.html")

        conn = get_db_connection()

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
            image
        ))

        conn.commit()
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


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
