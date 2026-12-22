import io
import os
import re
import shutil
import tempfile
import unittest

import app as chatbot_app


class CollegeChatbotTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp(prefix="gec_test_")
        self.orig_db = chatbot_app.DB_NAME
        self.orig_upload = chatbot_app.UPLOAD_FOLDER

        chatbot_app.DB_NAME = os.path.join(self.temp_dir, "test.db")
        chatbot_app.UPLOAD_FOLDER = os.path.join(self.temp_dir, "winners")
        os.makedirs(chatbot_app.UPLOAD_FOLDER, exist_ok=True)

        # Copy sample winner image if present so seeding runs in isolated dir too
        sample_src = os.path.join(self.orig_upload, "avishkaar_hackathon_award.jpg")
        if os.path.isfile(sample_src):
            shutil.copy(
                sample_src,
                os.path.join(chatbot_app.UPLOAD_FOLDER, "avishkaar_hackathon_award.jpg"),
            )

        chatbot_app.create_database()
        chatbot_app.app.config["TESTING"] = True
        self.client = chatbot_app.app.test_client()

    def tearDown(self):
        chatbot_app.DB_NAME = self.orig_db
        chatbot_app.UPLOAD_FOLDER = self.orig_upload
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _extract_csrf(self, html_text):
        match = re.search(
            r'name="csrf_token"\s+value="([^"]+)"',
            html_text,
        )
        self.assertIsNotNone(match, "CSRF token input not found in form HTML")
        return match.group(1)

    def _login_admin(self):
        login_page = self.client.get("/login")
        token = self._extract_csrf(login_page.get_data(as_text=True))
        res = self.client.post(
            "/login",
            data={
                "csrf_token": token,
                "username": f" {chatbot_app.ADMIN_USERNAME} ",
                "password": chatbot_app.ADMIN_PASSWORD,
            },
            follow_redirects=True,
        )
        self.assertEqual(res.status_code, 200)
        self.assertIn("College Notice Board", res.get_data(as_text=True))
        return token

    def test_default_literal_login_credentials(self):
        if "ADMIN_USERNAME" in os.environ or "ADMIN_PASSWORD" in os.environ:
            self.skipTest("Custom admin credentials set via environment")
        login_page = self.client.get("/login")
        token = self._extract_csrf(login_page.get_data(as_text=True))
        res = self.client.post(
            "/login",
            data={
                "csrf_token": token,
                "username": "admin",
                "password": "ChangeThisPassword123!",
            },
            follow_redirects=False,
        )
        self.assertEqual(res.status_code, 302)
        self.assertTrue(res.headers["Location"].endswith("/admin"))

    def test_homepage_contains_college_details_notices_and_winners(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        html = res.get_data(as_text=True)
        self.assertIn("To Reach The Unreached", html)
        self.assertIn("Dr. Girish D P", html)
        self.assertIn("gechassan@gmail.com", html)
        self.assertIn("Computer Science and Engineering", html)
        self.assertIn("Artificial Intelligence and Machine Learning", html)
        self.assertIn("Basic Sciences", html)
        self.assertIn("College Notice Board", html)
        self.assertIn("Winners &amp; Achievements", html)
        self.assertIn("avishkaar_hackathon_award.jpg", html)
        self.assertIn("photoSlider", html)
        self.assertIn("Hackathons &amp; Technical Competitions", html)
        self.assertIn("Mr. Annaiah H.", html)
        self.assertIn("Accenture", html)
        self.assertIn("eventModal", html)
        self.assertIn("featuredEventPopup", html)
        self.assertIn("kcetSuggestForm", html)
        self.assertIn("complaintTrackerForm", html)
        self.assertIn("KCET Rank Predictor", html)
        self.assertIn("sidebarKcetPredictorBtn", html)
        self.assertIn("kcetPredictorOptions", html)
        self.assertIn("kcetVerdict", html)
        self.assertIn("floatingChatToggle", html)
        self.assertIn("floatingChatWidget", html)
        self.assertIn("floatingChatForm", html)
        self.assertIn("floatingChatInput", html)
        self.assertIn("floatingChatSendBtn", html)

    def test_kcet_suggestion_yes_no_unavailable_verdicts(self):
        # YES case: Rank 40000 <= GEC Hassan CSE 2AG cutoff 45905
        yes_res = self.client.get("/api/kcet-suggest?rank=40000&interest=cse&category=2A")
        self.assertEqual(yes_res.status_code, 200)
        yes_data = yes_res.get_json()
        self.assertEqual(yes_data["verdict"]["status"], "yes")
        self.assertEqual(
            yes_data["verdict"]["headline"],
            "YES! This branch may be available for your KCET rank.",
        )
        self.assertEqual(yes_data["verdict"]["cutoff_display"], "45,905")

        # NO case: Rank 160000 > GEC Hassan CSE GM cutoff 42464 -> suggests CE
        no_res = self.client.get("/api/kcet-suggest?rank=160000&interest=cse&category=GM")
        self.assertEqual(no_res.status_code, 200)
        no_data = no_res.get_json()
        self.assertEqual(no_data["verdict"]["status"], "no")
        self.assertEqual(
            no_data["verdict"]["headline"],
            "NO! This branch is unlikely to be available for your KCET rank.",
        )
        self.assertEqual(no_data["verdict"]["cutoff_display"], "42,464")
        self.assertTrue(any(b["code"] == "CE" for b in no_data["alternative_branches"]))

        # Unavailable case 1: EEE not in GEC Hassan cutoff data
        unavail_eee = self.client.get("/api/kcet-suggest?rank=50000&interest=eee&category=GM")
        self.assertEqual(unavail_eee.status_code, 200)
        self.assertEqual(unavail_eee.get_json()["verdict"]["status"], "unavailable")
        self.assertEqual(unavail_eee.get_json()["verdict"]["headline"], "Cutoff data unavailable")

        # Unavailable case 2: AIML exact 2A cutoff not stored for GEC Hassan
        unavail_aiml = self.client.get("/api/kcet-suggest?rank=50000&interest=aiml&category=2A")
        self.assertEqual(unavail_aiml.status_code, 200)
        self.assertEqual(unavail_aiml.get_json()["verdict"]["status"], "unavailable")
        self.assertEqual(unavail_aiml.get_json()["verdict"]["headline"], "Cutoff data unavailable")

    def test_kcet_rank_predictor_api_and_chatbot(self):
        # Exact category cutoff available (GEC Hassan CSE 2AG 2024 Round 1 = 45,905)
        res = self.client.post(
            "/api/kcet-predict",
            json={
                "rank": 40000,
                "category": "2A",
                "branch": "CSE",
                "location": "Hassan",
            },
        )
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertIn(
            "Based on your KCET rank and category, these branches and colleges may be possible.",
            data["conversational_reply"],
        )
        self.assertIn("official KEA cutoff", data["conversational_reply"])
        self.assertTrue(any("GEC" in row["college_name"] for row in data["results"]))
        gec_row = next(r for r in data["results"] if "GEC" in r["college_name"])
        self.assertEqual(gec_row["cutoff_rank"], 45905)
        self.assertTrue(gec_row["is_exact"])
        self.assertFalse(gec_row["used_gm_fallback"])
        # MCE Hassan only has GM reference in DB, so exact 2A notice must be surfaced
        self.assertIsNotNone(data["estimate_notice"])

        # Unlikely selected branch suggests alternative branches
        unlikely = self.client.post(
            "/api/kcet-predict",
            json={
                "rank": 160000,
                "category": "GM",
                "branch": "CSE",
                "location": "Hassan",
            },
        )
        self.assertEqual(unlikely.status_code, 200)
        u_data = unlikely.get_json()
        self.assertEqual(u_data["availability_level"], "unlikely")
        self.assertGreaterEqual(len(u_data["alternatives"]), 1)
        self.assertTrue(all(a["branch_code"] != "CSE" for a in u_data["alternatives"]))

        # Invalid inputs return HTTP 400 with friendly error messages
        for bad_payload in [
            {"rank": 0, "category": "GM", "branch": "CSE", "location": "Hassan"},
            {"rank": "abc", "category": "GM", "branch": "CSE", "location": "Hassan"},
            {"rank": 50000, "category": "INVALID", "branch": "CSE", "location": "Hassan"},
            {"rank": 50000, "category": "GM", "branch": "BIO", "location": "Hassan"},
        ]:
            bad_res = self.client.post("/api/kcet-predict", json=bad_payload)
            self.assertEqual(bad_res.status_code, 400, f"Expected 400 for {bad_payload}")

        # Chatbot intent opens predictor guidance
        chat_res = self.client.post("/chat", json={"message": "open kcet rank predictor"})
        self.assertEqual(chat_res.status_code, 200)
        self.assertIn("KCET Rank Predictor", chat_res.get_json()["reply"])

        # Verify SQLite kcet_cutoffs table exists and is seeded
        conn = chatbot_app.get_db_connection()
        count = conn.execute("SELECT COUNT(*) FROM kcet_cutoffs").fetchone()[0]
        conn.close()
        self.assertGreater(count, 40)

    def test_kcet_suggestion_api(self):
        res = self.client.get("/api/kcet-suggest?rank=60000&interest=ai&category=gm")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(len(data["suggestions"]), 1)
        self.assertEqual(data["suggestions"][0]["code"], "AIML")
        self.assertIn("Competitive Fit", data["suggestions"][0]["fit_label"])

        bad = self.client.get("/api/kcet-suggest?rank=abc")
        self.assertEqual(bad.status_code, 400)

    def test_api_notifications(self):
        res = self.client.get("/api/notifications")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertGreaterEqual(len(data["notifications"]), 3)

    def test_chatbot_word_boundaries_and_new_intents(self):
        cases = [
            ("which college", "Government Engineering College Hassan"),
            ("who is the principal", "Dr. Girish D P"),
            ("history", "established in 2007"),
            ("library facilities", "OPAC"),
            ("placement cell", "Training & Placement Cell"),
            ("hostel fees", "hostel"),
            ("fee reimbursement", "scholarships"),
            ("vision and mission", "To Reach The Unreached"),
            ("departments", "Basic Sciences"),
            ("latest notices", "Official Circulars"),
            ("winner photos", "Avishkaar Tech Fest 2026"),
            ("give kcet suggestion", "KCET Admission & Branch Suggestions"),
            ("tell me about hackthons", "Avishkaar Tech Fest 2026 Hackathon"),
            ("placement officer", "Mr. Annaiah H."),
            ("complaint notification", "Tracking ID"),
            ("hi", "I am your college virtual assistant"),
            ("contact email", "gechassan@gmail.com"),
        ]
        for query, expected in cases:
            res = self.client.post("/chat", json={"message": query})
            self.assertEqual(res.status_code, 200, f"Failed for {query}")
            reply = res.get_json()["reply"]
            self.assertIn(expected, reply, f"Query '{query}' got unexpected reply: {reply}")

    def test_complaint_submission_and_status_update(self):
        home_html = self.client.get("/").get_data(as_text=True)
        token = self._extract_csrf(home_html)

        # Reject invalid category
        bad_cat = self.client.post(
            "/submit-complaint",
            data={
                "csrf_token": token,
                "name": "Ravi",
                "email": "ravi@example.com",
                "category": "InvalidCategory",
                "message": "Test complaint",
            },
            follow_redirects=True,
        )
        self.assertIn("Please select a valid complaint category.", bad_cat.get_data(as_text=True))

        # Valid submission generates tracking code & initial notification
        good = self.client.post(
            "/submit-complaint",
            data={
                "csrf_token": token,
                "name": "Ravi",
                "email": "ravi@example.com",
                "category": "Academic",
                "message": "Need timetable copy",
            },
            follow_redirects=True,
        )
        good_html = good.get_data(as_text=True)
        self.assertIn("Tracking ID: GEC-2026-0001", good_html)

        # Public complaint tracker works by tracking ID (hiding PII) and by email
        track_code_res = self.client.get("/api/complaint-status?tracking_code=GEC-2026-0001")
        self.assertEqual(track_code_res.status_code, 200)
        track_data = track_code_res.get_json()
        self.assertEqual(len(track_data["complaints"]), 1)
        self.assertEqual(track_data["complaints"][0]["student_name"], "Verified Reporter")
        self.assertEqual(track_data["complaints"][0]["notifications"][0]["status"], "Pending")

        # Admin updates status with remark & marks alerts read
        self._login_admin()
        admin_html = self.client.get("/admin").get_data(as_text=True)
        self.assertIn("GEC-2026-0001", admin_html)
        self.assertIn("Recent Complaint Notifications", admin_html)
        admin_token = self._extract_csrf(admin_html)
        upd = self.client.post(
            "/update-status/1",
            data={
                "csrf_token": admin_token,
                "status": "Resolved",
                "admin_note": "Timetable uploaded to Notice Board.",
            },
            follow_redirects=True,
        )
        self.assertIn("updated to Resolved", upd.get_data(as_text=True))

        track_email_res = self.client.get("/api/complaint-status?email=ravi@example.com")
        self.assertEqual(track_email_res.status_code, 200)
        email_data = track_email_res.get_json()["complaints"][0]
        self.assertEqual(email_data["status"], "Resolved")
        self.assertEqual(email_data["admin_note"], "Timetable uploaded to Notice Board.")
        self.assertEqual(len(email_data["notifications"]), 2)

        mark_res = self.client.post(
            "/admin/complaint-notifications/mark-read",
            data={"csrf_token": admin_token},
            follow_redirects=True,
        )
        self.assertIn("Complaint alerts marked as read.", mark_res.get_data(as_text=True))

        missing = self.client.post(
            "/update-status/999",
            data={"csrf_token": admin_token, "status": "Resolved"},
            follow_redirects=True,
        )
        self.assertIn("Complaint not found.", missing.get_data(as_text=True))

    def test_admin_notification_crud(self):
        self._login_admin()
        admin_token = self._extract_csrf(self.client.get("/admin").get_data(as_text=True))

        # Add notification
        add_res = self.client.post(
            "/admin/notifications/add",
            data={
                "csrf_token": admin_token,
                "title": "Project Viva Schedule",
                "category": "Examination",
                "message": "Final year viva starts Monday at 10 AM.",
            },
            follow_redirects=True,
        )
        self.assertIn("Notification published", add_res.get_data(as_text=True))
        self.assertIn("Project Viva Schedule", self.client.get("/").get_data(as_text=True))

        # Chatbot picks up live notice
        chat_res = self.client.post("/chat", json={"message": "latest notices"}).get_json()
        self.assertIn("Project Viva Schedule", chat_res["reply"])

        # Find inserted notice ID
        conn = chatbot_app.get_db_connection()
        row = conn.execute(
            "SELECT id FROM notifications WHERE title = ?",
            ("Project Viva Schedule",),
        ).fetchone()
        conn.close()
        self.assertIsNotNone(row)
        notice_id = row["id"]

        # Toggle hidden
        self.client.post(
            f"/admin/notifications/{notice_id}/toggle",
            data={"csrf_token": admin_token},
            follow_redirects=True,
        )
        self.assertNotIn("Project Viva Schedule", self.client.get("/").get_data(as_text=True))

        # Delete
        del_res = self.client.post(
            f"/admin/notifications/{notice_id}/delete",
            data={"csrf_token": admin_token},
            follow_redirects=True,
        )
        self.assertIn("Notification deleted.", del_res.get_data(as_text=True))

    def test_admin_winner_photo_upload_validation_and_delete(self):
        self._login_admin()
        admin_token = self._extract_csrf(self.client.get("/admin").get_data(as_text=True))

        # Invalid extension rejected
        bad_ext = self.client.post(
            "/admin/winners/add",
            data={
                "csrf_token": admin_token,
                "title": "Test Award",
                "winner_name": "Student A",
                "event_name": "Tech Event",
                "category": "Technical",
                "photo": (io.BytesIO(b"hello"), "notes.txt"),
            },
            content_type="multipart/form-data",
            follow_redirects=True,
        )
        self.assertIn("Allowed image formats", bad_ext.get_data(as_text=True))

        # Fake PNG signature rejected
        bad_sig = self.client.post(
            "/admin/winners/add",
            data={
                "csrf_token": admin_token,
                "title": "Test Award",
                "winner_name": "Student A",
                "event_name": "Tech Event",
                "category": "Technical",
                "photo": (io.BytesIO(b"NOT_A_REAL_PNG"), "fake.png"),
            },
            content_type="multipart/form-data",
            follow_redirects=True,
        )
        self.assertIn("does not appear to be a valid image", bad_sig.get_data(as_text=True))

        # Valid PNG upload succeeds
        png_bytes = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
        good_up = self.client.post(
            "/admin/winners/add",
            data={
                "csrf_token": admin_token,
                "title": "Smart Campus Winner",
                "winner_name": "Kavya & Team",
                "event_name": "Hackathon 2026",
                "category": "Innovation",
                "achievement_date": "Dec 2026",
                "description": "Built campus AI assistant.",
                "photo": (io.BytesIO(png_bytes), "award.png"),
            },
            content_type="multipart/form-data",
            follow_redirects=True,
        )
        self.assertIn("Winner photo added to the gallery.", good_up.get_data(as_text=True))

        conn = chatbot_app.get_db_connection()
        row = conn.execute(
            "SELECT id, image_filename FROM winners WHERE title = ?",
            ("Smart Campus Winner",),
        ).fetchone()
        conn.close()
        self.assertIsNotNone(row)
        uploaded_path = os.path.join(chatbot_app.UPLOAD_FOLDER, row["image_filename"])
        self.assertTrue(os.path.isfile(uploaded_path))

        # Delete removes DB row and file
        del_res = self.client.post(
            f"/admin/winners/{row['id']}/delete",
            data={"csrf_token": admin_token},
            follow_redirects=True,
        )
        self.assertIn("Winner entry deleted.", del_res.get_data(as_text=True))
        self.assertFalse(os.path.exists(uploaded_path))


if __name__ == "__main__":
    unittest.main()
