import os
import tempfile
import unittest

import app as web_app
import database as db_engine


class SovereignBooksTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.orig_db_path = db_engine.DB_PATH
        db_engine.DB_PATH = os.path.join(self.tmp_dir.name, "test_sovereign.db")
        db_engine.init_db()
        web_app.app.config["TESTING"] = True
        self.client = web_app.app.test_client()

    def tearDown(self) -> None:
        db_engine.DB_PATH = self.orig_db_path
        self.tmp_dir.cleanup()

    def test_all_pages_and_assets_served_intact(self) -> None:
        pages = [
            "/",
            "/index.html",
            "/login.html",
            "/register.html",
            "/dashboard.html",
            "/books.html",
            "/book-detail.html?id=B-101",
            "/members.html",
            "/issue.html",
            "/return.html",
            "/fines.html",
            "/reservations.html",
            "/reports.html",
            "/profile.html",
            "/login",
            "/register",
            "/dashboard",
            "/books",
            "/book-detail",
            "/members",
            "/issue",
            "/return",
            "/fines",
            "/reservations",
            "/reports",
            "/profile",
        ]
        for route in pages:
            resp = self.client.get(route)
            self.assertEqual(resp.status_code, 200, f"Failed route: {route}")
            html = resp.get_data(as_text=True)
            self.assertIn("window.__SOVEREIGN_STATE__", html)
            self.assertIn("assets/css/royal-theme.css", html)

        for asset_route in (
            "/assets/css/royal-theme.css",
            "/assets/js/app.js",
            "/assets/images/logo-sovereign.svg",
        ):
            with self.client.get(asset_route) as asset_resp:
                self.assertEqual(asset_resp.status_code, 200)

    def test_seed_counts_and_fine_calculation(self) -> None:
        db = db_engine.get_db()
        self.assertEqual(len(db["librarians"]), 1)
        self.assertEqual(len(db["members"]), 4)
        self.assertEqual(len(db["books"]), 25)
        self.assertEqual(len(db["loans"]), 5)
        self.assertEqual(len(db["fines"]), 2)
        self.assertEqual(len(db["reservations"]), 2)

        fine_ontime = db_engine.calculate_fine_details("2026-12-10", "2026-12-10")
        self.assertFalse(fine_ontime["isLate"])
        self.assertEqual(fine_ontime["amount"], 0.0)

        fine_late = db_engine.calculate_fine_details("2026-12-01", "2026-12-06")
        self.assertTrue(fine_late["isLate"])
        self.assertEqual(fine_late["daysLate"], 5)
        self.assertEqual(fine_late["amount"], 10.0)

    def test_librarian_login_issue_return_and_reset(self) -> None:
        bad = self.client.post(
            "/api/auth/login",
            json={"role": "librarian", "email": "librarian@sovereignbooks.org", "password": "wrong"},
        )
        self.assertEqual(bad.status_code, 401)

        ok = self.client.post(
            "/api/auth/login",
            json={"role": "librarian", "email": "librarian@sovereignbooks.org", "password": "royal2026"},
        )
        self.assertEqual(ok.status_code, 200)
        self.assertEqual(ok.get_json()["session"]["role"], "librarian")

        issue_res = self.client.post(
            "/api/loans/issue",
            json={
                "bookId": "B-105",
                "memberId": "M-1001",
                "issueDate": "2026-12-01",
                "dueDate": "2026-12-05",
                "notes": "Test issue",
            },
        )
        self.assertEqual(issue_res.status_code, 200)
        issue_data = issue_res.get_json()
        self.assertTrue(issue_data["ok"])
        loan_id = issue_data["loan"]["id"]

        b105 = next(b for b in issue_data["db"]["books"] if b["id"] == "B-105")
        self.assertEqual(b105["availableCopies"], 2)

        ret_res = self.client.post(
            "/api/loans/return",
            json={"loanId": loan_id, "returnDate": "2026-12-08", "notes": "Returned late"},
        )
        self.assertEqual(ret_res.status_code, 200)
        ret_data = ret_res.get_json()
        self.assertEqual(ret_data["fineInfo"]["daysLate"], 3)
        self.assertEqual(ret_data["fineInfo"]["amount"], 6.0)
        self.assertIsNotNone(ret_data["createdFine"])
        self.assertEqual(ret_data["createdFine"]["status"], "unpaid")

        b105_after = next(b for b in ret_data["db"]["books"] if b["id"] == "B-105")
        self.assertEqual(b105_after["availableCopies"], 3)

        # Analytics & CSV export
        analytics_res = self.client.get("/api/analytics")
        self.assertEqual(analytics_res.status_code, 200)
        analytics = analytics_res.get_json()["analytics"]
        self.assertGreaterEqual(len(analytics["categories"]), 5)
        self.assertGreaterEqual(analytics["tableCounts"]["activity_logs"], 4)

        csv_res = self.client.get("/api/export/books.csv")
        self.assertEqual(csv_res.status_code, 200)
        self.assertIn("Whispers in the Rosewood", csv_res.get_data(as_text=True))

        reset_res = self.client.post("/api/db/reset", json={})
        self.assertEqual(reset_res.status_code, 200)
        self.assertEqual(len(reset_res.get_json()["db"]["loans"]), 5)

    def test_register_reservation_profile_and_member_isolation(self) -> None:
        unauth = self.client.post("/api/db/save", json={})
        self.assertEqual(unauth.status_code, 401)

        # Self-register a new member in SQLite
        reg_res = self.client.post(
            "/api/auth/register",
            json={
                "name": "Beatrice Montgomery",
                "email": "beatrice@member.org",
                "phone": "+1 (555) 999-1122",
                "tier": "Royal Fellow",
                "password": "secret123",
            },
        )
        self.assertEqual(reg_res.status_code, 200)
        reg_data = reg_res.get_json()
        self.assertTrue(reg_data["ok"])
        new_member_id = reg_data["session"]["userId"]

        # Place reservation hold
        res_create = self.client.post(
            "/api/reservations",
            json={"bookId": "B-107", "notes": "Weekend hold"},
        )
        self.assertEqual(res_create.status_code, 200)
        res_id = res_create.get_json()["reservation"]["id"]

        # Member cannot mark their own hold as fulfilled (only cancel)
        forbidden_status = self.client.post(
            f"/api/reservations/{res_id}/status",
            json={"status": "fulfilled"},
        )
        self.assertEqual(forbidden_status.status_code, 403)

        # Member can cancel their own hold
        cancel_res = self.client.post(
            f"/api/reservations/{res_id}/status",
            json={"status": "cancelled"},
        )
        self.assertEqual(cancel_res.status_code, 200)

        # Update profile name & password
        prof_res = self.client.post(
            "/api/profile/update",
            json={
                "name": "Beatrice M. Sterling",
                "phone": "+1 (555) 999-0000",
                "currentPassword": "secret123",
                "newPassword": "newpass456",
            },
        )
        self.assertEqual(prof_res.status_code, 200)
        self.assertEqual(prof_res.get_json()["session"]["name"], "Beatrice M. Sterling")

        # Member cannot reset DB
        self.assertEqual(self.client.post("/api/db/reset", json={}).status_code, 403)

        # Member cannot return another member's loan (L-2003 belongs to M-1002)
        other_ret = self.client.post(
            "/api/loans/return",
            json={"loanId": "L-2003", "returnDate": "2026-12-09"},
        )
        self.assertEqual(other_ret.status_code, 403)

        # Member borrowing always binds to session userId
        borrow_res = self.client.post(
            "/api/loans/issue",
            json={
                "bookId": "B-107",
                "memberId": "M-1002",
                "issueDate": "2026-12-09",
                "dueDate": "2026-12-23",
            },
        )
        self.assertEqual(borrow_res.status_code, 200)
        self.assertEqual(borrow_res.get_json()["loan"]["memberId"], new_member_id)

        self.client.post("/api/auth/logout", json={})
        state_after = self.client.get("/api/state").get_json()
        self.assertIsNone(state_after["session"])


if __name__ == "__main__":
    unittest.main()
