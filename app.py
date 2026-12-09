"""
Sovereign Books — Royal Pavilion Library Management System (Python / Flask Backend)
Serves all Sovereign Books pages backed by SQLite persistence, role-isolated
Flask sessions, reservations, analytics, CSV exports, and activity logging.
"""

from __future__ import annotations

import json
import os
from functools import wraps
from typing import Any, Callable, Dict

from flask import Flask, Response, jsonify, request, session

import database as db_engine

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
    __name__,
    static_folder=os.path.join(BASE_DIR, "assets"),
    static_url_path="/assets",
)
app.secret_key = os.environ.get("SOVEREIGN_SECRET_KEY", "sovereign-royal-pavilion-2026-secret-key")
app.config["JSON_SORT_KEYS"] = False


def get_current_session() -> Dict[str, Any] | None:
    user = session.get("user")
    return user if isinstance(user, dict) else None


def login_required(fn: Callable[..., Any]) -> Callable[..., Any]:
    @wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        if not get_current_session():
            return jsonify({"ok": False, "error": "Authentication required."}), 401
        return fn(*args, **kwargs)

    return wrapper


def render_html_page(filename: str) -> Response:
    file_path = os.path.join(BASE_DIR, filename)
    if not os.path.isfile(file_path):
        return Response("Page not found", status=404)

    with open(file_path, "r", encoding="utf-8") as fh:
        html = fh.read()

    current_user = get_current_session()
    state_payload: Dict[str, Any] = {
        "pythonBackend": True,
        "db": db_engine.get_db(),
        "session": current_user,
    }
    if current_user:
        state_payload["analytics"] = db_engine.get_analytics_summary(
            current_user.get("role", "member"),
            current_user.get("userId", ""),
        )

    safe_json = json.dumps(state_payload).replace("</", "<\\/")
    bootstrap_tag = (
        f'<script>window.__SOVEREIGN_STATE__ = {safe_json};</script>\n  '
        '<script src="assets/js/app.js"></script>'
    )
    html = html.replace('<script src="assets/js/app.js"></script>', bootstrap_tag, 1)
    return Response(html, mimetype="text/html; charset=utf-8")


# --------------------------------------------------------------------------
# Page Routes (Exact .html URLs + Clean Python URLs)
# --------------------------------------------------------------------------
@app.route("/")
@app.route("/index.html")
def page_index() -> Response:
    return render_html_page("index.html")


@app.route("/login")
@app.route("/login.html")
def page_login() -> Response:
    return render_html_page("login.html")


@app.route("/register")
@app.route("/register.html")
def page_register() -> Response:
    return render_html_page("register.html")


@app.route("/dashboard")
@app.route("/dashboard.html")
def page_dashboard() -> Response:
    return render_html_page("dashboard.html")


@app.route("/books")
@app.route("/books.html")
def page_books() -> Response:
    return render_html_page("books.html")


@app.route("/book-detail")
@app.route("/book-detail.html")
def page_book_detail() -> Response:
    return render_html_page("book-detail.html")


@app.route("/members")
@app.route("/members.html")
def page_members() -> Response:
    return render_html_page("members.html")


@app.route("/issue")
@app.route("/issue.html")
def page_issue() -> Response:
    return render_html_page("issue.html")


@app.route("/return")
@app.route("/return.html")
def page_return() -> Response:
    return render_html_page("return.html")


@app.route("/fines")
@app.route("/fines.html")
def page_fines() -> Response:
    return render_html_page("fines.html")


@app.route("/reservations")
@app.route("/reservations.html")
def page_reservations() -> Response:
    return render_html_page("reservations.html")


@app.route("/reports")
@app.route("/reports.html")
def page_reports() -> Response:
    return render_html_page("reports.html")


@app.route("/profile")
@app.route("/profile.html")
def page_profile() -> Response:
    return render_html_page("profile.html")


# --------------------------------------------------------------------------
# Python REST API Endpoints
# --------------------------------------------------------------------------
@app.get("/api/state")
def api_state() -> Response:
    return jsonify(
        {
            "ok": True,
            "db": db_engine.get_db(),
            "session": get_current_session(),
        }
    )


@app.post("/api/auth/login")
def api_login() -> Any:
    payload = request.get_json(silent=True) or {}
    role = payload.get("role", "")
    email = payload.get("email", "")
    password = payload.get("password", "")

    result = db_engine.authenticate(role, email, password)
    if not result["ok"]:
        return jsonify(result), 401

    session["user"] = result["session"]
    session.modified = True
    return jsonify({"ok": True, "session": result["session"], "db": db_engine.get_db()})


@app.post("/api/auth/register")
def api_register() -> Any:
    payload = request.get_json(silent=True) or {}
    res = db_engine.register_member(
        name=payload.get("name", ""),
        email=payload.get("email", ""),
        password=payload.get("password", ""),
        phone=payload.get("phone", ""),
        tier=payload.get("tier", "Civic Reader"),
    )
    if not res["ok"]:
        return jsonify(res), 400

    session["user"] = res["session"]
    session.modified = True
    return jsonify(res)


@app.post("/api/auth/logout")
def api_logout() -> Response:
    session.pop("user", None)
    session.modified = True
    return jsonify({"ok": True})


@app.post("/api/profile/update")
@login_required
def api_update_profile() -> Any:
    user = get_current_session()
    assert user is not None
    payload = request.get_json(silent=True) or {}
    res = db_engine.update_profile(
        role=user["role"],
        user_id=user["userId"],
        name=payload.get("name", ""),
        phone=payload.get("phone", ""),
        current_password=payload.get("currentPassword", ""),
        new_password=payload.get("newPassword", ""),
    )
    if not res["ok"]:
        return jsonify(res), 400

    session["user"] = res["session"]
    session.modified = True
    return jsonify(res)


@app.post("/api/db/reset")
@login_required
def api_reset_db() -> Any:
    user = get_current_session()
    if not user or user.get("role") != "librarian":
        return jsonify({"ok": False, "error": "Only Librarians can reset demo data."}), 403
    fresh = db_engine.reset_db()
    return jsonify({"ok": True, "db": fresh})


@app.post("/api/db/save")
@login_required
def api_save_db() -> Any:
    user = get_current_session()
    incoming = request.get_json(silent=True)
    if not isinstance(incoming, dict):
        return jsonify({"ok": False, "error": "Invalid database payload."}), 400

    if user and user.get("role") == "librarian":
        saved = db_engine.save_db(incoming)
        db_engine.log_activity("librarian", user["userId"], user["name"], "DB_UPDATE", "Saved library records to SQLite.")
        return jsonify({"ok": True, "db": saved})

    # Member role isolation: only allow cancelling their own issued loans or paying their own fines
    current = db_engine.get_db()
    member_id = user["userId"] if user else ""

    incoming_loans_by_id = {
        loan["id"]: loan
        for loan in incoming.get("loans", [])
        if isinstance(loan, dict) and "id" in loan
    }
    updated_loans = []
    book_copy_deltas: Dict[str, int] = {}

    for loan in current["loans"]:
        if loan["memberId"] != member_id:
            updated_loans.append(loan)
            continue
        if loan["id"] in incoming_loans_by_id:
            updated_loans.append(loan)
        elif loan["status"] == "issued":
            book_copy_deltas[loan["bookId"]] = book_copy_deltas.get(loan["bookId"], 0) + 1

    for book in current["books"]:
        delta = book_copy_deltas.get(book["id"], 0)
        if delta:
            book["availableCopies"] = min(int(book["totalCopies"]), int(book["availableCopies"]) + delta)

    incoming_fines_by_id = {
        fine["id"]: fine
        for fine in incoming.get("fines", [])
        if isinstance(fine, dict) and "id" in fine
    }
    for fine in current["fines"]:
        if fine["memberId"] == member_id and fine["status"] == "unpaid":
            inc = incoming_fines_by_id.get(fine["id"])
            if inc and inc.get("status") == "paid":
                fine["status"] = "paid"
                fine["paidAt"] = inc.get("paidAt") or db_engine.today_ymd()
                db_engine.log_activity(
                    "member",
                    member_id,
                    user.get("name", member_id),
                    "FINE_PAID",
                    f"Paid fine {fine['id']} ({db_engine.format_currency(fine['amount'])}).",
                )

    current["loans"] = updated_loans
    saved = db_engine.save_db(current)
    return jsonify({"ok": True, "db": saved})


@app.post("/api/loans/issue")
@login_required
def api_issue_book() -> Any:
    user = get_current_session()
    payload = request.get_json(silent=True) or {}
    book_id = payload.get("bookId", "")
    member_id = payload.get("memberId", "")
    if user and user.get("role") == "member":
        member_id = user["userId"]

    res = db_engine.issue_book(
        book_id=book_id,
        member_id=member_id,
        issue_date=payload.get("issueDate", ""),
        due_date=payload.get("dueDate", ""),
        notes=payload.get("notes", ""),
    )
    status_code = 200 if res["ok"] else 400
    return jsonify(res), status_code


@app.post("/api/loans/return")
@login_required
def api_return_book() -> Any:
    user = get_current_session()
    payload = request.get_json(silent=True) or {}
    loan_id = payload.get("loanId", "")

    if user and user.get("role") == "member":
        db = db_engine.get_db()
        loan = next((l for l in db["loans"] if l["id"] == loan_id), None)
        if loan and loan["memberId"] != user["userId"]:
            return jsonify({"ok": False, "error": "You may only return your own borrowed books."}), 403

    res = db_engine.return_book(
        loan_id=loan_id,
        return_date=payload.get("returnDate", ""),
        notes=payload.get("notes", ""),
    )
    status_code = 200 if res["ok"] else 400
    return jsonify(res), status_code


@app.post("/api/reservations")
@login_required
def api_create_reservation() -> Any:
    user = get_current_session()
    assert user is not None
    payload = request.get_json(silent=True) or {}
    member_id = user["userId"] if user["role"] == "member" else payload.get("memberId", "")
    res = db_engine.create_reservation(
        book_id=payload.get("bookId", ""),
        member_id=member_id,
        notes=payload.get("notes", ""),
    )
    return jsonify(res), (200 if res["ok"] else 400)


@app.post("/api/reservations/<res_id>/status")
@login_required
def api_update_reservation_status(res_id: str) -> Any:
    user = get_current_session()
    assert user is not None
    payload = request.get_json(silent=True) or {}
    res = db_engine.update_reservation_status(res_id, payload.get("status", ""), user)
    code = 200 if res["ok"] else (403 if "only" in res.get("error", "") else 400)
    return jsonify(res), code


@app.delete("/api/reservations/<res_id>")
@login_required
def api_delete_reservation(res_id: str) -> Any:
    user = get_current_session()
    assert user is not None
    res = db_engine.delete_reservation(res_id, user)
    code = 200 if res["ok"] else (403 if "only" in res.get("error", "") else 400)
    return jsonify(res), code


@app.get("/api/analytics")
@login_required
def api_analytics() -> Response:
    user = get_current_session()
    assert user is not None
    data = db_engine.get_analytics_summary(user["role"], user["userId"])
    return jsonify({"ok": True, "analytics": data})


@app.get("/api/export/<report_type>.csv")
@login_required
def api_export_csv(report_type: str) -> Response:
    user = get_current_session()
    assert user is not None
    if report_type not in {"books", "loans", "fines"}:
        return Response("Unknown report type", status=404)
    csv_text = db_engine.export_csv(report_type, user["role"], user["userId"])
    return Response(
        csv_text,
        mimetype="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="sovereign-{report_type}.csv"'},
    )


@app.get("/api/books")
def api_list_books() -> Response:
    return jsonify({"ok": True, "books": db_engine.get_db()["books"]})


@app.get("/api/fines/calculate")
def api_calculate_fine() -> Response:
    due_date = request.args.get("dueDate", "")
    return_date = request.args.get("returnDate")
    return jsonify({"ok": True, "fine": db_engine.calculate_fine_details(due_date, return_date)})


if __name__ == "__main__":
    db_engine.init_db()
    host = os.environ.get("HOST", "0.0.0.0")
    port = int(os.environ.get("PORT", "5000"))
    print(f"Sovereign Books Python server starting at http://127.0.0.1:{port} (also http://127.0.0.2:{port})")
    app.run(host=host, port=port, debug=False)
