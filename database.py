"""
Sovereign Books — Python SQLite Database, Seed Data, Circulation & Analytics Engine
Provides persistent SQLite storage for librarians, members, books, loans, fines,
reservations, and activity audit logs.
"""

from __future__ import annotations

import csv
import io
import os
import re
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from typing import Any, Dict, Iterator, List, Optional

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "sovereign_books.db")
DAILY_FINE_RATE = 2.00


def today_ymd() -> str:
    return date.today().strftime("%Y-%m-%d")


def now_timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def add_days_ymd(ymd: str, days: int) -> str:
    dt = parse_local_date(ymd) + timedelta(days=days)
    return dt.strftime("%Y-%m-%d")


def parse_local_date(ymd: Optional[str]) -> date:
    if not ymd:
        return date.today()
    parts = [int(p) for p in str(ymd).split("-") if p.isdigit()]
    year = parts[0] if len(parts) > 0 else date.today().year
    month = parts[1] if len(parts) > 1 else 1
    day = parts[2] if len(parts) > 2 else 1
    return date(year, month, day)


def format_currency(amount: float) -> str:
    return f"${float(amount or 0):.2f}"


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def build_seed_data() -> Dict[str, List[Dict[str, Any]]]:
    today = today_ymd()
    return {
        "librarians": [
            {
                "id": "LIB-01",
                "name": "Lady Victoria Ashford",
                "email": "librarian@sovereignbooks.org",
                "password": "royal2026",
                "title": "Chief Royal Librarian",
            }
        ],
        "members": [
            {
                "id": "M-1001",
                "name": "Eleanor Hart",
                "email": "eleanor.hart@member.org",
                "password": "member123",
                "phone": "+1 (555) 210-4412",
                "tier": "Sovereign Patron",
                "joinedDate": add_days_ymd(today, -180),
                "status": "active",
            },
            {
                "id": "M-1002",
                "name": "Arthur Pendelton",
                "email": "arthur.pendelton@member.org",
                "password": "member123",
                "phone": "+1 (555) 392-8810",
                "tier": "Royal Fellow",
                "joinedDate": add_days_ymd(today, -120),
                "status": "active",
            },
            {
                "id": "M-1003",
                "name": "Clara Beaumont",
                "email": "clara.beaumont@member.org",
                "password": "member123",
                "phone": "+1 (555) 674-1920",
                "tier": "Civic Reader",
                "joinedDate": add_days_ymd(today, -64),
                "status": "active",
            },
            {
                "id": "M-1004",
                "name": "Julian Vance",
                "email": "julian.vance@member.org",
                "password": "member123",
                "phone": "+1 (555) 812-3045",
                "tier": "Sovereign Patron",
                "joinedDate": add_days_ymd(today, -95),
                "status": "active",
            },
        ],
        "books": [
            {
                "id": "B-101",
                "title": "Whispers in the Rosewood",
                "author": "Eleanor Vance",
                "category": "Literature",
                "year": 1898,
                "isbn": "9780141036144",
                "shelf": "LIT-B09",
                "totalCopies": 6,
                "availableCopies": 5,
                "image": "assets/images/book-rosewood.jpg",
                "description": "Gilded rose-clothbound collector edition preserved in the Royal Pavilion wing.",
            },
            {
                "id": "B-102",
                "title": "Astronomy & Astrophysics",
                "author": "Prof. Eleanor Vance",
                "category": "Science",
                "year": 2024,
                "isbn": "9780393354324",
                "shelf": "SCI-D11",
                "totalCopies": 5,
                "availableCopies": 4,
                "image": "assets/images/book-astronomy.jpg",
                "description": "Principles and discoveries of celestial mechanics with gold-foil orbital plates.",
            },
            {
                "id": "B-103",
                "title": "Algorithms: Introduction to Computing",
                "author": "Robert Sedgewick & Kevin Wayne",
                "category": "Computer Science",
                "year": 2022,
                "isbn": "9780262033848",
                "shelf": "CS-A12",
                "totalCopies": 4,
                "availableCopies": 3,
                "image": "assets/images/book-algorithms.jpg",
                "description": "Royal sapphire clothbound compendium of graph theory, sorting, and computing.",
            },
            {
                "id": "B-104",
                "title": "The Whispering Fern",
                "author": "Eleanor Vance",
                "category": "Literature",
                "year": 2023,
                "isbn": "9780143127550",
                "shelf": "LIT-B04",
                "totalCopies": 3,
                "availableCopies": 2,
                "image": "assets/images/book-fern.jpg",
                "description": "Aster Press botanical novel bound in blush linen with gilded fern foil.",
            },
            {
                "id": "B-105",
                "title": "Structural Essence: Architecture of Form",
                "author": "Arch Press Monograph",
                "category": "Architecture & Urbanism",
                "year": 2021,
                "isbn": "9780300251210",
                "shelf": "ARC-C02",
                "totalCopies": 3,
                "availableCopies": 3,
                "image": "assets/images/book-architecture.jpg",
                "description": "Modernist architectural monograph exploring civic reading halls and proportion.",
            },
            {
                "id": "B-106",
                "title": "Behavioral Psychology & Human Decisions",
                "author": "Dr. Isabelle Chen",
                "category": "Psychology",
                "year": 2024,
                "isbn": "9780812981605",
                "shelf": "PSY-E03",
                "totalCopies": 4,
                "availableCopies": 4,
                "image": "assets/images/book-psychology.jpg",
                "description": "A modern synthesis of economics, cognition, and human judgment.",
            },
            {
                "id": "B-107",
                "title": "Harry Potter and the Sorcerer's Stone",
                "author": "J. K. Rowling",
                "category": "Fantasy & Fiction",
                "year": 1998,
                "isbn": "9780590353427",
                "shelf": "FAN-A01",
                "totalCopies": 6,
                "availableCopies": 6,
                "image": "assets/images/book-harry-potter.jpg",
                "description": "Collector illustrated edition of the timeless wizarding classic.",
            },
            {
                "id": "B-108",
                "title": "Trust Fall",
                "author": "Lynn Painter",
                "category": "Contemporary Fiction",
                "year": 2024,
                "isbn": "9781665947213",
                "shelf": "FIC-C04",
                "totalCopies": 4,
                "availableCopies": 4,
                "image": "assets/images/book-trust-fall.jpg",
                "description": "Bright contemporary New York story by #1 New York Times bestselling author.",
            },
            {
                "id": "B-109",
                "title": "Fearless",
                "author": "Lauren Roberts",
                "category": "Fantasy & Fiction",
                "year": 2025,
                "isbn": "9781665955447",
                "shelf": "FAN-A07",
                "totalCopies": 5,
                "availableCopies": 5,
                "image": "assets/images/book-fearless.jpg",
                "description": "Crown-and-rose edition from the Powerless royal fantasy trilogy.",
            },
            {
                "id": "B-110",
                "title": "Saving 6 (Boys of Tommen #3)",
                "author": "Chloe Walsh",
                "category": "Contemporary Fiction",
                "year": 2023,
                "isbn": "9781728290980",
                "shelf": "FIC-C09",
                "totalCopies": 4,
                "availableCopies": 4,
                "image": "assets/images/book-saving-6.jpg",
                "description": "New York Times bestselling contemporary drama edition.",
            },
            {
                "id": "B-111",
                "title": "A Walk in the Park",
                "author": "Kevin Fedarko",
                "category": "Travel & Adventure",
                "year": 2024,
                "isbn": "9781501183058",
                "shelf": "TRV-E02",
                "totalCopies": 4,
                "availableCopies": 4,
                "image": "assets/images/book-walk-park.jpg",
                "description": "The true story of a spectacular expedition across the Grand Canyon.",
            },
            {
                "id": "B-112",
                "title": "A Marriage at Sea",
                "author": "Sophie Elmhirst",
                "category": "Travel & Adventure",
                "year": 2025,
                "isbn": "9780593731048",
                "shelf": "TRV-E05",
                "totalCopies": 3,
                "availableCopies": 3,
                "image": "assets/images/book-marriage-sea.jpg",
                "description": "A true story of love, obsession, and survival on the open ocean.",
            },
            {
                "id": "B-113",
                "title": "How to Win at Travel",
                "author": "Brian Kelly",
                "category": "Travel & Adventure",
                "year": 2025,
                "isbn": "9781668049211",
                "shelf": "TRV-E08",
                "totalCopies": 5,
                "availableCopies": 5,
                "image": "assets/images/book-win-travel.jpg",
                "description": "Essential field guide by the founder of The Points Guy.",
            },
            {
                "id": "B-114",
                "title": "Let's Make Bread! A Comic Book Cookbook",
                "author": "Ken Forkish & Sarah Becan",
                "category": "Culinary Arts",
                "year": 2024,
                "isbn": "9781984860491",
                "shelf": "CUL-F01",
                "totalCopies": 4,
                "availableCopies": 4,
                "image": "assets/images/book-make-bread.jpg",
                "description": "Illustrated artisan breadmaking guide with step-by-step comic panels.",
            },
            {
                "id": "B-115",
                "title": "Tasty: A History of Yummy Experiments",
                "author": "Victoria Grace Elliott",
                "category": "Culinary Arts",
                "year": 2023,
                "isbn": "9780593488997",
                "shelf": "CUL-F04",
                "totalCopies": 4,
                "availableCopies": 4,
                "image": "assets/images/book-tasty.jpg",
                "description": "Playful illustrated chronicle of culinary inventions and food history.",
            },
            {
                "id": "B-116",
                "title": "World Kitchen: Family Recipes",
                "author": "Abigail Wheatley",
                "category": "Culinary Arts",
                "year": 2024,
                "isbn": "9781805071204",
                "shelf": "CUL-F07",
                "totalCopies": 3,
                "availableCopies": 3,
                "image": "assets/images/book-world-kitchen.jpg",
                "description": "Usborne illustrated anthology of traditional family dishes around the world.",
            },
            {
                "id": "B-117",
                "title": "Moving to Mars",
                "author": "Eduard Altarriba",
                "category": "Science",
                "year": 2023,
                "isbn": "9781915588043",
                "shelf": "SCI-D04",
                "totalCopies": 4,
                "availableCopies": 4,
                "image": "assets/images/book-moving-mars.jpg",
                "description": "Illustrated engineering guide to building a colony on the Red Planet.",
            },
            {
                "id": "B-118",
                "title": "Science Comics: Human Spaceflight",
                "author": "Andy Hirsch",
                "category": "Science",
                "year": 2024,
                "isbn": "9781250853196",
                "shelf": "SCI-D09",
                "totalCopies": 5,
                "availableCopies": 5,
                "image": "assets/images/book-human-spaceflight.jpg",
                "description": "Rockets, orbital rivalry, and the story of human space exploration.",
            },
            {
                "id": "B-119",
                "title": "Red Queen",
                "author": "Victoria Aveyard",
                "category": "Fantasy & Fiction",
                "year": 2015,
                "isbn": "9780062310637",
                "shelf": "FAN-A12",
                "totalCopies": 5,
                "availableCopies": 5,
                "image": "assets/images/book-red-queen.png",
                "description": "Silver-and-scarlet royal crown fantasy edition.",
            },
            {
                "id": "B-120",
                "title": "1984 (Royal Clothbound Edition)",
                "author": "George Orwell",
                "category": "Literature",
                "year": 2008,
                "isbn": "9780141036149",
                "shelf": "LIT-B10",
                "totalCopies": 6,
                "availableCopies": 6,
                "image": "assets/images/book-1984.jpg",
                "description": "Crimson and navy gilded royal edition of the classic dystopian masterwork.",
            },
            {
                "id": "B-121",
                "title": "Thinking, Fast and Slow",
                "author": "Daniel Kahneman",
                "category": "Psychology",
                "year": 2013,
                "isbn": "9780374533557",
                "shelf": "PSY-E05",
                "totalCopies": 5,
                "availableCopies": 5,
                "image": "assets/images/book-thinking.jpg",
                "description": "Landmark study of dual-system judgment and rational decision making.",
            },
            {
                "id": "B-122",
                "title": "The Power of Habit",
                "author": "Charles Duhigg",
                "category": "Psychology",
                "year": 2014,
                "isbn": "9780812981609",
                "shelf": "PSY-E07",
                "totalCopies": 3,
                "availableCopies": 3,
                "image": "assets/images/book-habit.jpg",
                "description": "Why habits form in civic life and how deliberate routines reshape outcomes.",
            },
            {
                "id": "B-123",
                "title": "Cosmos",
                "author": "Carl Sagan",
                "category": "Science",
                "year": 2013,
                "isbn": "9780345539434",
                "shelf": "SCI-D07",
                "totalCopies": 5,
                "availableCopies": 5,
                "image": "assets/images/book-cosmos.jpg",
                "description": "Illustrated chronicle of fifteen billion years of cosmic evolution.",
            },
            {
                "id": "B-124",
                "title": "Royal Botanical Atlas",
                "author": "Clara Whitfield",
                "category": "Fine Arts",
                "year": 2020,
                "isbn": "9780500519424",
                "shelf": "ART-F02",
                "totalCopies": 3,
                "availableCopies": 3,
                "image": "assets/images/book-botany.jpg",
                "description": "Pressed-flora illustrations and gilded botanical plates on cotton paper.",
            },
            {
                "id": "B-125",
                "title": "Towards a New Architecture",
                "author": "Le Corbusier",
                "category": "Architecture & Urbanism",
                "year": 1986,
                "isbn": "9780486250236",
                "shelf": "ARC-C08",
                "totalCopies": 3,
                "availableCopies": 3,
                "image": "assets/images/book-new-arch.jpg",
                "description": "Classic manifesto on daylight, proportion, and structural clarity.",
            },
        ],
        "loans": [
            {
                "id": "L-2001",
                "bookId": "B-101",
                "memberId": "M-1001",
                "issueDate": add_days_ymd(today, -19),
                "dueDate": add_days_ymd(today, -5),
                "returnDate": None,
                "status": "issued",
                "daysLate": 0,
                "fineAmount": 0,
                "notes": "Collector folio checkout — overdue by 5 days",
            },
            {
                "id": "L-2002",
                "bookId": "B-104",
                "memberId": "M-1001",
                "issueDate": add_days_ymd(today, -3),
                "dueDate": add_days_ymd(today, 11),
                "returnDate": None,
                "status": "issued",
                "daysLate": 0,
                "fineAmount": 0,
                "notes": "Standard 14-day civic loan",
            },
            {
                "id": "L-2003",
                "bookId": "B-102",
                "memberId": "M-1002",
                "issueDate": add_days_ymd(today, -18),
                "dueDate": add_days_ymd(today, -4),
                "returnDate": None,
                "status": "issued",
                "daysLate": 0,
                "fineAmount": 0,
                "notes": "Observatory reference loan — overdue",
            },
            {
                "id": "L-2004",
                "bookId": "B-103",
                "memberId": "M-1003",
                "issueDate": add_days_ymd(today, -2),
                "dueDate": add_days_ymd(today, 12),
                "returnDate": None,
                "status": "issued",
                "daysLate": 0,
                "fineAmount": 0,
                "notes": "Course study copy",
            },
            {
                "id": "L-2005",
                "bookId": "B-106",
                "memberId": "M-1004",
                "issueDate": add_days_ymd(today, -20),
                "dueDate": add_days_ymd(today, -6),
                "returnDate": add_days_ymd(today, -3),
                "status": "returned",
                "daysLate": 3,
                "fineAmount": 6.00,
                "notes": "Returned 3 days past due date",
            },
        ],
        "fines": [
            {
                "id": "F-3001",
                "loanId": "L-2005",
                "memberId": "M-1004",
                "bookId": "B-106",
                "daysLate": 3,
                "dailyRate": DAILY_FINE_RATE,
                "amount": 6.00,
                "status": "unpaid",
                "createdAt": add_days_ymd(today, -3),
                "paidAt": None,
                "notes": "Late return fee (3 days @ $2.00/day)",
            },
            {
                "id": "F-3002",
                "loanId": "L-1998",
                "memberId": "M-1001",
                "bookId": "B-102",
                "daysLate": 2,
                "dailyRate": DAILY_FINE_RATE,
                "amount": 4.00,
                "status": "paid",
                "createdAt": add_days_ymd(today, -25),
                "paidAt": add_days_ymd(today, -22),
                "notes": "Settled at Royal Desk",
            },
        ],
        "reservations": [
            {
                "id": "R-4001",
                "bookId": "B-101",
                "memberId": "M-1003",
                "reservedAt": add_days_ymd(today, -1),
                "pickupBy": add_days_ymd(today, 6),
                "status": "ready",
                "notes": "Requested Reading Room hold for weekend study",
            },
            {
                "id": "R-4002",
                "bookId": "B-120",
                "memberId": "M-1001",
                "reservedAt": today,
                "pickupBy": add_days_ymd(today, 7),
                "status": "pending",
                "notes": "Hold for Royal Clothbound Edition",
            },
        ],
    }


def _create_tables(conn: sqlite3.Connection) -> None:
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS librarians (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            title TEXT NOT NULL,
            position INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS members (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            phone TEXT NOT NULL,
            tier TEXT NOT NULL,
            joinedDate TEXT NOT NULL,
            status TEXT NOT NULL,
            position INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS books (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            category TEXT NOT NULL,
            year INTEGER NOT NULL,
            isbn TEXT NOT NULL,
            shelf TEXT NOT NULL,
            totalCopies INTEGER NOT NULL,
            availableCopies INTEGER NOT NULL,
            image TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            position INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS loans (
            id TEXT PRIMARY KEY,
            bookId TEXT NOT NULL,
            memberId TEXT NOT NULL,
            issueDate TEXT NOT NULL,
            dueDate TEXT NOT NULL,
            returnDate TEXT,
            status TEXT NOT NULL,
            daysLate INTEGER NOT NULL DEFAULT 0,
            fineAmount REAL NOT NULL DEFAULT 0,
            notes TEXT NOT NULL DEFAULT '',
            position INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS fines (
            id TEXT PRIMARY KEY,
            loanId TEXT NOT NULL,
            memberId TEXT NOT NULL,
            bookId TEXT NOT NULL,
            daysLate INTEGER NOT NULL DEFAULT 0,
            dailyRate REAL NOT NULL DEFAULT 2.0,
            amount REAL NOT NULL DEFAULT 0,
            status TEXT NOT NULL,
            createdAt TEXT NOT NULL,
            paidAt TEXT,
            notes TEXT NOT NULL DEFAULT '',
            position INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS reservations (
            id TEXT PRIMARY KEY,
            bookId TEXT NOT NULL,
            memberId TEXT NOT NULL,
            reservedAt TEXT NOT NULL,
            pickupBy TEXT NOT NULL,
            status TEXT NOT NULL,
            notes TEXT NOT NULL DEFAULT '',
            position INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS activity_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            actorRole TEXT NOT NULL,
            actorId TEXT NOT NULL,
            actorName TEXT NOT NULL,
            action TEXT NOT NULL,
            details TEXT NOT NULL,
            createdAt TEXT NOT NULL
        );
        """
    )


def _seed_reservations_and_logs_if_empty(conn: sqlite3.Connection) -> None:
    res_count = conn.execute("SELECT COUNT(*) FROM reservations").fetchone()[0]
    if res_count == 0:
        seed = build_seed_data()
        for idx, item in enumerate(seed["reservations"]):
            conn.execute(
                """
                INSERT INTO reservations (id, bookId, memberId, reservedAt, pickupBy, status, notes, position)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item["id"],
                    item["bookId"],
                    item["memberId"],
                    item["reservedAt"],
                    item["pickupBy"],
                    item["status"],
                    item["notes"],
                    idx,
                ),
            )

    log_count = conn.execute("SELECT COUNT(*) FROM activity_logs").fetchone()[0]
    if log_count == 0:
        ts = now_timestamp()
        seed_logs = [
            ("system", "SYS", "Sovereign SQLite Engine", "DB_SEEDED", "Initialized Sovereign Books SQLite database with 25 editions and 4 patrons.", ts),
            ("librarian", "LIB-01", "Lady Victoria Ashford", "ISSUE_BOOK", "Issued B-101 (Whispers in the Rosewood) to Eleanor Hart (M-1001).", ts),
            ("member", "M-1004", "Julian Vance", "RETURN_BOOK", "Returned B-106 3 days late; assessed $6.00 preservation fine (F-3001).", ts),
            ("member", "M-1003", "Clara Beaumont", "RESERVE_BOOK", "Placed hold R-4001 on Whispers in the Rosewood (B-101).", ts),
        ]
        conn.executemany(
            "INSERT INTO activity_logs (actorRole, actorId, actorName, action, details, createdAt) VALUES (?, ?, ?, ?, ?, ?)",
            seed_logs,
        )


def init_db() -> None:
    with get_connection() as conn:
        _create_tables(conn)
        count = conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]
        if count == 0:
            _write_db(conn, build_seed_data())
        _seed_reservations_and_logs_if_empty(conn)
        conn.commit()


def log_activity(
    actor_role: str,
    actor_id: str,
    actor_name: str,
    action: str,
    details: str,
) -> None:
    init_db()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO activity_logs (actorRole, actorId, actorName, action, details, createdAt)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (actor_role, actor_id, actor_name, action, details, now_timestamp()),
        )
        conn.commit()


def _write_db(conn: sqlite3.Connection, db: Dict[str, List[Dict[str, Any]]]) -> None:
    conn.execute("DELETE FROM librarians")
    conn.execute("DELETE FROM members")
    conn.execute("DELETE FROM books")
    conn.execute("DELETE FROM loans")
    conn.execute("DELETE FROM fines")

    for idx, item in enumerate(db.get("librarians", [])):
        conn.execute(
            "INSERT INTO librarians (id, name, email, password, title, position) VALUES (?, ?, ?, ?, ?, ?)",
            (item["id"], item["name"], item["email"], item["password"], item["title"], idx),
        )

    for idx, item in enumerate(db.get("members", [])):
        conn.execute(
            """
            INSERT INTO members (id, name, email, password, phone, tier, joinedDate, status, position)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item["id"],
                item["name"],
                item["email"],
                item["password"],
                item["phone"],
                item["tier"],
                item["joinedDate"],
                item["status"],
                idx,
            ),
        )

    for idx, item in enumerate(db.get("books", [])):
        conn.execute(
            """
            INSERT INTO books (
                id, title, author, category, year, isbn, shelf,
                totalCopies, availableCopies, image, description, position
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item["id"],
                item["title"],
                item["author"],
                item["category"],
                int(item["year"]),
                item["isbn"],
                item["shelf"],
                int(item["totalCopies"]),
                int(item["availableCopies"]),
                item["image"],
                item.get("description", "") or "",
                idx,
            ),
        )

    for idx, item in enumerate(db.get("loans", [])):
        conn.execute(
            """
            INSERT INTO loans (
                id, bookId, memberId, issueDate, dueDate, returnDate,
                status, daysLate, fineAmount, notes, position
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item["id"],
                item["bookId"],
                item["memberId"],
                item["issueDate"],
                item["dueDate"],
                item.get("returnDate"),
                item["status"],
                int(item.get("daysLate", 0) or 0),
                float(item.get("fineAmount", 0) or 0),
                item.get("notes", "") or "",
                idx,
            ),
        )

    for idx, item in enumerate(db.get("fines", [])):
        conn.execute(
            """
            INSERT INTO fines (
                id, loanId, memberId, bookId, daysLate, dailyRate,
                amount, status, createdAt, paidAt, notes, position
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                item["id"],
                item.get("loanId", ""),
                item["memberId"],
                item["bookId"],
                int(item.get("daysLate", 0) or 0),
                float(item.get("dailyRate", DAILY_FINE_RATE) or DAILY_FINE_RATE),
                float(item.get("amount", 0) or 0),
                item["status"],
                item["createdAt"],
                item.get("paidAt"),
                item.get("notes", "") or "",
                idx,
            ),
        )

    if "reservations" in db:
        conn.execute("DELETE FROM reservations")
        for idx, item in enumerate(db.get("reservations", [])):
            conn.execute(
                """
                INSERT INTO reservations (
                    id, bookId, memberId, reservedAt, pickupBy, status, notes, position
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item["id"],
                    item["bookId"],
                    item["memberId"],
                    item["reservedAt"],
                    item["pickupBy"],
                    item["status"],
                    item.get("notes", "") or "",
                    idx,
                ),
            )


def get_db() -> Dict[str, List[Dict[str, Any]]]:
    init_db()
    with get_connection() as conn:
        def fetch(table: str, cols: List[str]) -> List[Dict[str, Any]]:
            rows = conn.execute(f"SELECT {', '.join(cols)} FROM {table} ORDER BY position ASC").fetchall()
            return [dict(r) for r in rows]

        return {
            "librarians": fetch("librarians", ["id", "name", "email", "password", "title"]),
            "members": fetch("members", ["id", "name", "email", "password", "phone", "tier", "joinedDate", "status"]),
            "books": fetch(
                "books",
                [
                    "id", "title", "author", "category", "year", "isbn", "shelf",
                    "totalCopies", "availableCopies", "image", "description",
                ],
            ),
            "loans": fetch(
                "loans",
                [
                    "id", "bookId", "memberId", "issueDate", "dueDate", "returnDate",
                    "status", "daysLate", "fineAmount", "notes",
                ],
            ),
            "fines": fetch(
                "fines",
                [
                    "id", "loanId", "memberId", "bookId", "daysLate", "dailyRate",
                    "amount", "status", "createdAt", "paidAt", "notes",
                ],
            ),
            "reservations": fetch(
                "reservations",
                ["id", "bookId", "memberId", "reservedAt", "pickupBy", "status", "notes"],
            ),
        }


def save_db(db: Dict[str, List[Dict[str, Any]]]) -> Dict[str, List[Dict[str, Any]]]:
    init_db()
    with get_connection() as conn:
        _write_db(conn, db)
        conn.commit()
    return get_db()


def reset_db() -> Dict[str, List[Dict[str, Any]]]:
    seed = build_seed_data()
    saved = save_db(seed)
    log_activity("librarian", "LIB-01", "Lady Victoria Ashford", "RESET_DB", "Restored Sovereign Books demo SQLite database.")
    return saved


def generate_id(prefix: str, items: List[Dict[str, Any]]) -> str:
    max_num = 1000
    for item in items or []:
        match = re.search(r"(\d+)$", str(item.get("id", "")))
        if match:
            n = int(match.group(1))
            if n > max_num:
                max_num = n
    return f"{prefix}-{max_num + 1}"


def calculate_fine_details(due_date_str: str, return_date_str: Optional[str] = None) -> Dict[str, Any]:
    due = parse_local_date(due_date_str)
    ret = parse_local_date(return_date_str or today_ymd())
    diff_days = (ret - due).days
    days_late = max(0, diff_days)
    amount = round(days_late * DAILY_FINE_RATE, 2)
    return {
        "daysLate": days_late,
        "dailyRate": DAILY_FINE_RATE,
        "amount": amount,
        "isLate": days_late > 0,
    }


def authenticate(role: str, email: str, password: str) -> Dict[str, Any]:
    db = get_db()
    clean_email = str(email or "").strip().lower()
    clean_pass = str(password or "")

    if role == "librarian":
        lib = next(
            (l for l in db["librarians"] if l["email"].lower() == clean_email and l["password"] == clean_pass),
            None,
        )
        if not lib:
            return {"ok": False, "error": "Invalid Librarian email or password."}
        session_user = {
            "role": "librarian",
            "userId": lib["id"],
            "name": lib["name"],
            "email": lib["email"],
            "subtitle": lib["title"],
        }
        log_activity("librarian", lib["id"], lib["name"], "LOGIN", f"Signed into Librarian Portal ({lib['email']}).")
        return {"ok": True, "session": session_user}

    if role == "member":
        member = next(
            (m for m in db["members"] if m["email"].lower() == clean_email and m["password"] == clean_pass),
            None,
        )
        if not member:
            return {"ok": False, "error": "Invalid Member email or password."}
        if member["status"] == "suspended":
            return {
                "ok": False,
                "error": "This membership is currently suspended. Please contact the Librarian.",
            }
        session_user = {
            "role": "member",
            "userId": member["id"],
            "name": member["name"],
            "email": member["email"],
            "subtitle": member["tier"],
        }
        log_activity("member", member["id"], member["name"], "LOGIN", f"Signed into Member Portal ({member['email']}).")
        return {"ok": True, "session": session_user}

    return {"ok": False, "error": "Please select a valid portal role."}


def register_member(
    name: str,
    email: str,
    password: str,
    phone: str,
    tier: str = "Civic Reader",
) -> Dict[str, Any]:
    clean_name = str(name or "").strip()
    clean_email = str(email or "").strip().lower()
    clean_pass = str(password or "")
    clean_phone = str(phone or "").strip()
    allowed_tiers = {"Sovereign Patron", "Royal Fellow", "Civic Reader"}
    chosen_tier = tier if tier in allowed_tiers else "Civic Reader"

    if not clean_name or not clean_email or not clean_pass:
        return {"ok": False, "error": "Full name, email, and password are required."}
    if len(clean_pass) < 4:
        return {"ok": False, "error": "Password must be at least 4 characters."}

    db = get_db()
    if any(m["email"].lower() == clean_email for m in db["members"]) or any(
        l["email"].lower() == clean_email for l in db["librarians"]
    ):
        return {"ok": False, "error": "An account with this email address already exists."}

    new_id = generate_id("M", db["members"])
    new_member = {
        "id": new_id,
        "name": clean_name,
        "email": clean_email,
        "password": clean_pass,
        "phone": clean_phone or "+1 (555) 000-0000",
        "tier": chosen_tier,
        "joinedDate": today_ymd(),
        "status": "active",
    }
    with get_connection() as conn:
        min_pos = conn.execute("SELECT COALESCE(MIN(position), 0) FROM members").fetchone()[0]
        conn.execute(
            """
            INSERT INTO members (id, name, email, password, phone, tier, joinedDate, status, position)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                new_member["id"],
                new_member["name"],
                new_member["email"],
                new_member["password"],
                new_member["phone"],
                new_member["tier"],
                new_member["joinedDate"],
                new_member["status"],
                min_pos - 1,
            ),
        )
        conn.commit()

    log_activity("member", new_id, clean_name, "REGISTER_MEMBER", f"Self-registered as {chosen_tier} ({clean_email}).")
    session_user = {
        "role": "member",
        "userId": new_id,
        "name": clean_name,
        "email": clean_email,
        "subtitle": chosen_tier,
    }
    return {"ok": True, "member": new_member, "session": session_user, "db": get_db()}


def update_profile(
    role: str,
    user_id: str,
    name: str,
    phone: str = "",
    current_password: str = "",
    new_password: str = "",
) -> Dict[str, Any]:
    clean_name = str(name or "").strip()
    if not clean_name:
        return {"ok": False, "error": "Name cannot be empty."}

    init_db()
    with get_connection() as conn:
        table = "librarians" if role == "librarian" else "members"
        row = conn.execute(f"SELECT * FROM {table} WHERE id = ?", (user_id,)).fetchone()
        if not row:
            return {"ok": False, "error": "Account record not found."}

        updated_password = row["password"]
        if new_password:
            if current_password != row["password"]:
                return {"ok": False, "error": "Current password is incorrect."}
            if len(new_password) < 4:
                return {"ok": False, "error": "New password must be at least 4 characters."}
            updated_password = new_password

        if role == "librarian":
            conn.execute(
                "UPDATE librarians SET name = ?, password = ? WHERE id = ?",
                (clean_name, updated_password, user_id),
            )
            subtitle = row["title"]
        else:
            clean_phone = str(phone or row["phone"]).strip()
            conn.execute(
                "UPDATE members SET name = ?, phone = ?, password = ? WHERE id = ?",
                (clean_name, clean_phone, updated_password, user_id),
            )
            subtitle = row["tier"]
        conn.commit()

    log_activity(role, user_id, clean_name, "UPDATE_PROFILE", "Updated account profile details in SQLite.")
    updated_session = {
        "role": role,
        "userId": user_id,
        "name": clean_name,
        "email": row["email"],
        "subtitle": subtitle,
    }
    return {"ok": True, "session": updated_session, "db": get_db()}


def issue_book(book_id: str, member_id: str, issue_date: str, due_date: str, notes: str = "") -> Dict[str, Any]:
    db = get_db()
    book = next((b for b in db["books"] if b["id"] == book_id), None)
    member = next((m for m in db["members"] if m["id"] == member_id), None)

    if not book:
        return {"ok": False, "error": "Selected book not found."}
    if not member:
        return {"ok": False, "error": "Selected member not found."}
    if int(book["availableCopies"]) <= 0:
        return {"ok": False, "error": f'"{book["title"]}" has no available copies left on the shelf.'}

    effective_issue = issue_date or today_ymd()
    effective_due = due_date or add_days_ymd(today_ymd(), 14)

    if parse_local_date(effective_due) < parse_local_date(effective_issue):
        return {"ok": False, "error": "Due date cannot be earlier than the issue date."}

    loan = {
        "id": generate_id("L", db["loans"]),
        "bookId": book["id"],
        "memberId": member["id"],
        "issueDate": effective_issue,
        "dueDate": effective_due,
        "returnDate": None,
        "status": "issued",
        "daysLate": 0,
        "fineAmount": 0,
        "notes": str(notes or "").strip(),
    }

    book["availableCopies"] = max(0, int(book["availableCopies"]) - 1)
    db["loans"].insert(0, loan)
    save_db(db)
    log_activity(
        "librarian",
        member["id"],
        member["name"],
        "ISSUE_BOOK",
        f"Issued {book['id']} ({book['title']}) to {member['name']} ({loan['id']}).",
    )
    return {"ok": True, "loan": loan, "book": book, "member": member, "db": get_db()}


def return_book(loan_id: str, return_date: str, notes: str = "") -> Dict[str, Any]:
    db = get_db()
    loan = next((l for l in db["loans"] if l["id"] == loan_id), None)
    if not loan:
        return {"ok": False, "error": "Loan record not found."}
    if loan["status"] == "returned":
        return {"ok": False, "error": "This book has already been returned."}

    effective_return = return_date or today_ymd()
    if parse_local_date(effective_return) < parse_local_date(loan["issueDate"]):
        return {"ok": False, "error": "Return date cannot be earlier than the issue date."}

    fine_info = calculate_fine_details(loan["dueDate"], effective_return)
    loan["returnDate"] = effective_return
    loan["status"] = "returned"
    loan["daysLate"] = fine_info["daysLate"]
    loan["fineAmount"] = fine_info["amount"]
    if notes and str(notes).strip():
        loan["notes"] = str(notes).strip()

    book = next((b for b in db["books"] if b["id"] == loan["bookId"]), None)
    if book:
        book["availableCopies"] = min(int(book["totalCopies"]), int(book["availableCopies"]) + 1)

    created_fine = None
    if fine_info["amount"] > 0:
        days_late = fine_info["daysLate"]
        created_fine = {
            "id": generate_id("F", db["fines"]),
            "loanId": loan["id"],
            "memberId": loan["memberId"],
            "bookId": loan["bookId"],
            "daysLate": days_late,
            "dailyRate": fine_info["dailyRate"],
            "amount": fine_info["amount"],
            "status": "unpaid",
            "createdAt": effective_return,
            "paidAt": None,
            "notes": f"Late return fee ({days_late} day{'' if days_late == 1 else 's'} @ {format_currency(fine_info['dailyRate'])}/day)",
        }
        db["fines"].insert(0, created_fine)

    save_db(db)
    member = next((m for m in db["members"] if m["id"] == loan["memberId"]), None)
    member_name = member["name"] if member else loan["memberId"]
    book_title = book["title"] if book else loan["bookId"]
    fine_note = f" Fine {format_currency(fine_info['amount'])} added." if fine_info["isLate"] else " Returned on time."
    log_activity(
        "member",
        loan["memberId"],
        member_name,
        "RETURN_BOOK",
        f"Returned {book_title} ({loan['id']}).{fine_note}",
    )
    return {
        "ok": True,
        "loan": loan,
        "fineInfo": fine_info,
        "createdFine": created_fine,
        "book": book,
        "db": get_db(),
    }


def create_reservation(book_id: str, member_id: str, notes: str = "") -> Dict[str, Any]:
    db = get_db()
    book = next((b for b in db["books"] if b["id"] == book_id), None)
    member = next((m for m in db["members"] if m["id"] == member_id), None)
    if not book:
        return {"ok": False, "error": "Selected book not found."}
    if not member:
        return {"ok": False, "error": "Selected member not found."}

    existing = next(
        (
            r
            for r in db["reservations"]
            if r["bookId"] == book_id and r["memberId"] == member_id and r["status"] in ("pending", "ready")
        ),
        None,
    )
    if existing:
        return {"ok": False, "error": f'An active hold ({existing["id"]}) already exists for "{book["title"]}".'}

    today = today_ymd()
    status = "ready" if int(book["availableCopies"]) > 0 else "pending"
    new_res = {
        "id": generate_id("R", db["reservations"]),
        "bookId": book_id,
        "memberId": member_id,
        "reservedAt": today,
        "pickupBy": add_days_ymd(today, 7),
        "status": status,
        "notes": str(notes or "").strip() or ("Ready for Reading Room pickup" if status == "ready" else "Waiting for shelf return"),
    }

    with get_connection() as conn:
        min_pos = conn.execute("SELECT COALESCE(MIN(position), 0) FROM reservations").fetchone()[0]
        conn.execute(
            """
            INSERT INTO reservations (id, bookId, memberId, reservedAt, pickupBy, status, notes, position)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                new_res["id"],
                new_res["bookId"],
                new_res["memberId"],
                new_res["reservedAt"],
                new_res["pickupBy"],
                new_res["status"],
                new_res["notes"],
                min_pos - 1,
            ),
        )
        conn.commit()

    log_activity(
        "member",
        member_id,
        member["name"],
        "RESERVE_BOOK",
        f"Placed hold {new_res['id']} on {book['title']} ({status}).",
    )
    return {"ok": True, "reservation": new_res, "db": get_db()}


def update_reservation_status(
    res_id: str,
    new_status: str,
    actor: Dict[str, Any],
) -> Dict[str, Any]:
    if new_status not in {"pending", "ready", "fulfilled", "cancelled"}:
        return {"ok": False, "error": "Invalid reservation status."}

    init_db()
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM reservations WHERE id = ?", (res_id,)).fetchone()
        if not row:
            return {"ok": False, "error": "Reservation not found."}
        if actor.get("role") == "member":
            if row["memberId"] != actor.get("userId"):
                return {"ok": False, "error": "You may only modify your own holds."}
            if new_status != "cancelled":
                return {"ok": False, "error": "Members may only cancel holds."}

        conn.execute("UPDATE reservations SET status = ? WHERE id = ?", (new_status, res_id))
        conn.commit()

    log_activity(
        actor.get("role", "member"),
        actor.get("userId", ""),
        actor.get("name", ""),
        "RESERVATION_STATUS",
        f"Updated reservation {res_id} to {new_status.upper()}.",
    )
    return {"ok": True, "db": get_db()}


def delete_reservation(res_id: str, actor: Dict[str, Any]) -> Dict[str, Any]:
    init_db()
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM reservations WHERE id = ?", (res_id,)).fetchone()
        if not row:
            return {"ok": False, "error": "Reservation not found."}
        if actor.get("role") == "member" and row["memberId"] != actor.get("userId"):
            return {"ok": False, "error": "You may only delete your own holds."}
        conn.execute("DELETE FROM reservations WHERE id = ?", (res_id,))
        conn.commit()

    log_activity(
        actor.get("role", "librarian"),
        actor.get("userId", ""),
        actor.get("name", ""),
        "DELETE_RESERVATION",
        f"Removed reservation {res_id}.",
    )
    return {"ok": True, "db": get_db()}


def get_analytics_summary(role: str, user_id: str = "") -> Dict[str, Any]:
    init_db()
    with get_connection() as conn:
        categories = [
            dict(r)
            for r in conn.execute(
                """
                SELECT
                    category,
                    COUNT(*) AS titles,
                    SUM(totalCopies) AS totalCopies,
                    SUM(availableCopies) AS availableCopies,
                    SUM(totalCopies - availableCopies) AS borrowedCopies
                FROM books
                GROUP BY category
                ORDER BY titles DESC, category ASC
                """
            ).fetchall()
        ]

        top_books = [
            dict(r)
            for r in conn.execute(
                """
                SELECT
                    b.id, b.title, b.author, b.category, b.image, b.availableCopies, b.totalCopies,
                    COUNT(l.id) AS loanCount
                FROM books b
                LEFT JOIN loans l ON l.bookId = b.id
                GROUP BY b.id
                ORDER BY loanCount DESC, b.title ASC
                LIMIT 8
                """
            ).fetchall()
        ]

        table_counts = {
            tbl: conn.execute(f"SELECT COUNT(*) FROM {tbl}").fetchone()[0]
            for tbl in ("books", "members", "loans", "fines", "reservations", "activity_logs")
        }

        if role == "librarian":
            member_stats = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT
                        m.id, m.name, m.tier, m.status,
                        COUNT(DISTINCT l.id) AS totalLoans,
                        SUM(CASE WHEN l.status = 'issued' THEN 1 ELSE 0 END) AS activeLoans,
                        COALESCE((SELECT SUM(f.amount) FROM fines f WHERE f.memberId = m.id AND f.status = 'unpaid'), 0) AS unpaidFines,
                        COALESCE((SELECT SUM(f.amount) FROM fines f WHERE f.memberId = m.id AND f.status = 'paid'), 0) AS paidFines
                    FROM members m
                    LEFT JOIN loans l ON l.memberId = m.id
                    GROUP BY m.id
                    ORDER BY totalLoans DESC, m.name ASC
                    """
                ).fetchall()
            ]
            logs = [
                dict(r)
                for r in conn.execute(
                    "SELECT id, actorRole, actorId, actorName, action, details, createdAt FROM activity_logs ORDER BY id DESC LIMIT 30"
                ).fetchall()
            ]
        else:
            member_stats = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT
                        m.id, m.name, m.tier, m.status,
                        COUNT(DISTINCT l.id) AS totalLoans,
                        SUM(CASE WHEN l.status = 'issued' THEN 1 ELSE 0 END) AS activeLoans,
                        COALESCE((SELECT SUM(f.amount) FROM fines f WHERE f.memberId = m.id AND f.status = 'unpaid'), 0) AS unpaidFines,
                        COALESCE((SELECT SUM(f.amount) FROM fines f WHERE f.memberId = m.id AND f.status = 'paid'), 0) AS paidFines
                    FROM members m
                    LEFT JOIN loans l ON l.memberId = m.id
                    WHERE m.id = ?
                    GROUP BY m.id
                    """,
                    (user_id,),
                ).fetchall()
            ]
            logs = [
                dict(r)
                for r in conn.execute(
                    """
                    SELECT id, actorRole, actorId, actorName, action, details, createdAt
                    FROM activity_logs
                    WHERE actorId = ?
                    ORDER BY id DESC LIMIT 20
                    """,
                    (user_id,),
                ).fetchall()
            ]

    return {
        "categories": categories,
        "topBooks": top_books,
        "memberStats": member_stats,
        "tableCounts": table_counts,
        "activityLogs": logs,
        "dbPath": os.path.basename(DB_PATH),
    }


def export_csv(report_type: str, role: str, user_id: str = "") -> str:
    db = get_db()
    buf = io.StringIO()
    writer = csv.writer(buf)

    if report_type == "books":
        writer.writerow(["ID", "Title", "Author", "Category", "Year", "ISBN", "Shelf", "Available", "Total"])
        for b in db["books"]:
            writer.writerow([b["id"], b["title"], b["author"], b["category"], b["year"], b["isbn"], b["shelf"], b["availableCopies"], b["totalCopies"]])
    elif report_type == "fines":
        writer.writerow(["Fine ID", "Loan ID", "Member ID", "Book ID", "Days Late", "Amount", "Status", "Created At", "Paid At", "Notes"])
        for f in db["fines"]:
            if role != "librarian" and f["memberId"] != user_id:
                continue
            writer.writerow([f["id"], f["loanId"], f["memberId"], f["bookId"], f["daysLate"], f["amount"], f["status"], f["createdAt"], f["paidAt"] or "", f["notes"]])
    else:
        writer.writerow(["Loan ID", "Book ID", "Member ID", "Issue Date", "Due Date", "Return Date", "Status", "Days Late", "Fine Amount", "Notes"])
        for l in db["loans"]:
            if role != "librarian" and l["memberId"] != user_id:
                continue
            writer.writerow([l["id"], l["bookId"], l["memberId"], l["issueDate"], l["dueDate"], l["returnDate"] or "", l["status"], l["daysLate"], l["fineAmount"], l["notes"]])

    return buf.getvalue()
