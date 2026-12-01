"""
Student Management System
Internship Project by Riddhi Gujewar
Language: Python
Database: SQLite (built into Python)

Run:
    python student_management_system.py
"""

import sqlite3
import csv
from datetime import datetime
from pathlib import Path

DB_FILE = Path(__file__).with_name("students.db")


def connect_db():
    """Create a database connection and ensure the students table exists."""
    conn = sqlite3.connect(DB_FILE)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL CHECK(age > 0),
            course TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            phone TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    return conn


def add_student():
    print("\n--- Add Student ---")
    name = input("Full name: ").strip()
    course = input("Course: ").strip()
    email = input("Email: ").strip().lower()
    phone = input("Phone: ").strip()

    try:
        age = int(input("Age: ").strip())
        if not name or not course or not email or not phone:
            print("All fields are required.")
            return
        if age <= 0:
            print("Age must be greater than zero.")
            return

        with connect_db() as conn:
            conn.execute(
                """INSERT INTO students
                   (name, age, course, email, phone, created_at)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (name, age, course, email, phone,
                 datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            )
        print("Student added successfully.")
    except ValueError:
        print("Please enter a valid whole number for age.")
    except sqlite3.IntegrityError:
        print("This email is already registered. Use a different email.")


def view_students():
    print("\n--- Student Records ---")
    with connect_db() as conn:
        rows = conn.execute(
            """SELECT student_id, name, age, course, email, phone
               FROM students ORDER BY student_id"""
        ).fetchall()

    if not rows:
        print("No student records found.")
        return

    print("-" * 100)
    print(f"{'ID':<5}{'Name':<22}{'Age':<7}{'Course':<18}{'Email':<30}{'Phone':<15}")
    print("-" * 100)
    for sid, name, age, course, email, phone in rows:
        print(f"{sid:<5}{name[:20]:<22}{age:<7}{course[:16]:<18}"
              f"{email[:28]:<30}{phone[:13]:<15}")
    print("-" * 100)


def search_student():
    print("\n--- Search Student ---")
    keyword = input("Enter student name, course, or email: ").strip()
    if not keyword:
        print("Search text cannot be empty.")
        return

    pattern = f"%{keyword}%"
    with connect_db() as conn:
        rows = conn.execute(
            """SELECT student_id, name, age, course, email, phone
               FROM students
               WHERE name LIKE ? OR course LIKE ? OR email LIKE ?
               ORDER BY student_id""",
            (pattern, pattern, pattern)
        ).fetchall()

    if not rows:
        print("No matching student found.")
        return

    for row in rows:
        print(
            f"\nID: {row[0]}\nName: {row[1]}\nAge: {row[2]}\n"
            f"Course: {row[3]}\nEmail: {row[4]}\nPhone: {row[5]}"
        )


def update_student():
    print("\n--- Update Student ---")
    try:
        student_id = int(input("Enter student ID to update: ").strip())
    except ValueError:
        print("Student ID must be a number.")
        return

    with connect_db() as conn:
        existing = conn.execute(
            "SELECT student_id FROM students WHERE student_id = ?",
            (student_id,)
        ).fetchone()

    if not existing:
        print("Student ID not found.")
        return

    print("Enter the new details.")
    name = input("Full name: ").strip()
    course = input("Course: ").strip()
    email = input("Email: ").strip().lower()
    phone = input("Phone: ").strip()
    try:
        age = int(input("Age: ").strip())
        if not all([name, course, email, phone]) or age <= 0:
            print("Enter valid, non-empty details and an age greater than zero.")
            return
        with connect_db() as conn:
            conn.execute(
                """UPDATE students
                   SET name = ?, age = ?, course = ?, email = ?, phone = ?
                   WHERE student_id = ?""",
                (name, age, course, email, phone, student_id)
            )
        print("Student record updated successfully.")
    except ValueError:
        print("Please enter a valid whole number for age.")
    except sqlite3.IntegrityError:
        print("That email belongs to another student.")


def delete_student():
    print("\n--- Delete Student ---")
    try:
        student_id = int(input("Enter student ID to delete: ").strip())
    except ValueError:
        print("Student ID must be a number.")
        return

    with connect_db() as conn:
        row = conn.execute(
            "SELECT name FROM students WHERE student_id = ?",
            (student_id,)
        ).fetchone()
        if not row:
            print("Student ID not found.")
            return

        confirm = input(f"Delete record for {row[0]}? (y/n): ").strip().lower()
        if confirm == "y":
            conn.execute("DELETE FROM students WHERE student_id = ?", (student_id,))
            print("Student record deleted.")
        else:
            print("Delete cancelled.")


def export_to_csv():
    print("\n--- Export Records ---")
    with connect_db() as conn:
        rows = conn.execute(
            """SELECT student_id, name, age, course, email, phone, created_at
               FROM students ORDER BY student_id"""
        ).fetchall()

    if not rows:
        print("There are no records to export.")
        return

    output_file = Path(__file__).with_name("student_records.csv")
    with output_file.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(
            ["Student ID", "Name", "Age", "Course", "Email", "Phone", "Created At"]
        )
        writer.writerows(rows)
    print(f"Records exported to: {output_file.name}")


def show_menu():
    print("\n" + "=" * 42)
    print("       STUDENT MANAGEMENT SYSTEM")
    print("=" * 42)
    print("1. Add student")
    print("2. View all students")
    print("3. Search student")
    print("4. Update student")
    print("5. Delete student")
    print("6. Export records to CSV")
    print("0. Exit")
    print("=" * 42)


def main():
    connect_db().close()
    print("Welcome to the Student Management System!")
    while True:
        show_menu()
        choice = input("Choose an option: ").strip()

        if choice == "1":
            add_student()
        elif choice == "2":
            view_students()
        elif choice == "3":
            search_student()
        elif choice == "4":
            update_student()
        elif choice == "5":
            delete_student()
        elif choice == "6":
            export_to_csv()
        elif choice == "0":
            print("Thank you for using the Student Management System.")
            break
        else:
            print("Invalid choice. Please select an option from the menu.")


if __name__ == "__main__":
    main()
