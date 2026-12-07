# -*- coding: utf-8 -*-
"""
Enterprise Upstream Repository & Biometric Integration Tests
Verifies all 6 cloned third_party repos, localization completeness, YuNet/SFace
biometrics anchored to sadique_profile_permanent.jpg, ConsistencyGate, and Postiz outbox.
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


class TestEnterpriseIntegrations(unittest.TestCase):
    def test_01_all_six_third_party_clones_present(self):
        expected = [
            "youtube-shorts-pipeline",
            "MoneyPrinterTurbo",
            "postiz-app",
            "ShortGPT",
            "insightface",
            "InstantID",
        ]
        for repo in expected:
            repo_dir = PROJECT_ROOT / "third_party" / repo
            self.assertTrue(repo_dir.exists(), f"Missing cloned repo: {repo_dir}")

    def test_02_verticals_isolated_and_bridge_ready(self):
        import verticals
        from integrations.verticals_enterprise_bridge import verticals_bridge

        self.assertIn("md sadique amin", str(Path(verticals.__file__).resolve()).lower())
        diag = verticals_bridge.diagnostics()
        self.assertTrue(diag["isolated_to_workspace"])
        self.assertGreaterEqual(len(diag["available_niches"]), 15)

    def test_03_moneyprinter_localized_no_cjk_leaks(self):
        from integrations.moneyprinter_enterprise import contains_cjk, moneyprinter_enterprise

        diag = moneyprinter_enterprise.diagnostics()
        self.assertTrue(diag["upstream_cloned"])
        self.assertTrue(diag["localized_i18n_bundle"])
        self.assertEqual(diag["cjk_leaks_in_localized_ui"], 0)
        self.assertEqual(diag["locales_loaded"]["hinglish"], 839)
        self.assertEqual(diag["locales_loaded"]["hi"], 839)
        cfg_text = (PROJECT_ROOT / "third_party" / "MoneyPrinterTurbo" / "config.toml").read_text(encoding="utf-8")
        self.assertIn('language = "hinglish"', cfg_text)
        self.assertFalse(contains_cjk(cfg_text))
        plan = moneyprinter_enterprise.build_video_params("Enterprise AI Demo", language="hinglish")
        self.assertTrue(plan["script"].startswith("Hello everyone!"))

    def test_04_yunet_sface_permanent_avatar_and_consistency_gate(self):
        from integrations.biometric_enterprise_gate import (
            PERMANENT_AVATAR_PATH,
            enterprise_biometric_gate,
        )
        from shared.qa.consistency_gate import consistency_gate
        from shared.qa.face_gate import face_gate

        diag = enterprise_biometric_gate.diagnostics()
        self.assertTrue(diag["yunet_ready"])
        self.assertTrue(diag["sface_ready"])
        self.assertTrue(diag["permanent_sha256_locked"])
        self.assertGreaterEqual(diag["self_cosine"], 0.95)
        self.assertTrue(face_gate.ok(str(PERMANENT_AVATAR_PATH)))

        ok, details = consistency_gate.run_all_gates(
            str(PERMANENT_AVATAR_PATH),
            "Hello everyone! Main hoon Md Sadique Amin.",
            "Enterprise biometric check #AIGenerated #VirtualCreator",
        )
        self.assertTrue(ok, f"Consistency gate failed: {details}")

    def test_05_shortgpt_editing_engine_schema_build(self):
        from integrations.biometric_enterprise_gate import PERMANENT_AVATAR_PATH
        from integrations.shortgpt_enterprise import shortgpt_enterprise

        diag = shortgpt_enterprise.diagnostics()
        self.assertTrue(diag["upstream_cloned"])
        self.assertGreaterEqual(diag["editing_steps_available"], 10)
        built = shortgpt_enterprise.build_editing_schema(
            topic="ShortGPT Enterprise Check",
            audio_path=str(PERMANENT_AVATAR_PATH),
            caption_text="Hello everyone! Md Sadique Amin Studio.",
        )
        self.assertEqual(built["step_count"], 3)

    def test_06_postiz_v1_payload_and_outbox_queue(self):
        from integrations.postiz_enterprise_publisher import PostizEnterprisePublisher

        with tempfile.TemporaryDirectory() as td:
            db_file = Path(td) / "test_outbox.db"
            pub = PostizEnterprisePublisher(base_url="http://127.0.0.1:49999/api/public/v1", api_key="", db_path=db_file)
            diag = pub.diagnostics()
            self.assertTrue(diag["upstream_cloned"])
            self.assertGreaterEqual(diag["postiz_providers_count"], 30)
            payload = pub.build_post_payload(
                caption="Hello everyone! #AIGenerated #VirtualCreator",
                integrations=[{"id": "int_1", "identifier": "instagram"}],
            )
            self.assertEqual(payload["posts"][0]["settings"]["__type"], "instagram")
            queued = pub.publish_or_queue("Test enterprise caption", target_platforms=["instagram", "linkedin"])
            self.assertEqual(queued["mode"], "queued_offline")
            stats = pub.outbox_stats()
            self.assertEqual(stats.get("QUEUED_POSTIZ_OFFLINE"), 1)

    def test_07_orchestrator_import_clean(self):
        import orchestrator.master_scheduler as ms

        self.assertTrue(hasattr(ms, "consistency_gate"))
        self.assertTrue(hasattr(ms, "postiz_enterprise_publisher"))

    def test_08_enterprise_api_server_and_analytics(self):
        from fastapi.testclient import TestClient
        from integrations.biometric_enterprise_gate import PERMANENT_SHA256
        from integrations.enterprise_api_server import app
        from engines.analytics_reporter import collect_24h_metrics
        import hashlib

        client = TestClient(app)
        self.assertEqual(client.get("/health").status_code, 200)
        av = client.get("/avatar.jpg")
        self.assertEqual(av.status_code, 200)
        self.assertEqual(hashlib.sha256(av.content).hexdigest(), PERMANENT_SHA256)
        st = client.get("/api/enterprise/status")
        self.assertEqual(st.status_code, 200)
        self.assertTrue(st.json()["biometrics_insightface_instantid"]["self_passed"])
        pub_st = client.get("/api/publora/status")
        self.assertEqual(pub_st.status_code, 200)
        self.assertEqual(pub_st.json()["service"], "Publora Cloud REST v1 & MCP")
        metrics = collect_24h_metrics()
        self.assertIn("postiz_outbox_stats", metrics)

    def test_09_publora_adapter_contract_and_s3_media_flow(self):
        import tempfile
        from unittest.mock import patch
        from core.contracts import IPublisherAdapter
        from core.resilience import CircuitBreaker
        from integrations.publora_enterprise_adapter import (
            PubloraEnterpriseAdapter,
            mask_secret,
        )

        self.assertEqual(mask_secret("sk_demo12345_example99.sample"), "sk_demo12345...")
        self.assertEqual(mask_secret(""), "")

        with tempfile.TemporaryDirectory() as td:
            db = Path(td) / "publora_test.db"
            offline_pub = PubloraEnterpriseAdapter(api_key="", db_path=db, breaker=CircuitBreaker("offline_cb"))
            self.assertIsInstance(offline_pub, IPublisherAdapter)
            self.assertFalse(offline_pub.is_configured())
            queued = offline_pub.publish_or_queue("Offline draft test", target_platforms=["linkedin"])
            self.assertEqual(queued["mode"], "queued_offline")
            self.assertEqual(offline_pub.outbox_stats()["pending"], 1)

            calls = []

            class _FakeResp:
                def __init__(self, status_code, payload, headers=None):
                    self.status_code = status_code
                    self._payload = payload
                    self.text = json.dumps(payload)
                    self.headers = headers or {}

                def json(self):
                    return self._payload

            def _fake_request(method, url, headers=None, json=None, params=None, timeout=15.0):
                calls.append((method, url, headers or {}, json or {}))
                if url.endswith("/platform-connections"):
                    return _FakeResp(
                        200,
                        {
                            "success": True,
                            "connections": [
                                {"platformId": "instagram-1784", "username": "md_sadique_amin_721", "connectionStatus": "active", "tokenStatus": "valid"},
                                {"platformId": "linkedin-Ra41", "username": "Md Sadique Amin", "connectionStatus": "active", "tokenStatus": "valid"},
                            ],
                        },
                    )
                if url.endswith("/create-post"):
                    return _FakeResp(200, {"success": True, "postGroupId": "pg_test_123", "scheduledTime": None})
                if url.endswith("/get-upload-url"):
                    return _FakeResp(
                        200,
                        {
                            "success": True,
                            "uploadUrl": "https://publora-prod-media.s3.us-east-1.amazonaws.com/signed",
                            "fileUrl": "https://media.publora.com/images/avatar.jpg",
                            "mediaId": "media_test_456",
                        },
                    )
                if "/complete-media/" in url:
                    return _FakeResp(200, {"success": True, "mediaFile": {"_id": "media_test_456", "status": "ready"}})
                if "/update-post/" in url:
                    return _FakeResp(200, {"success": True, "scheduledTime": "2026-12-10T10:00:00Z"})
                raise AssertionError(f"Unexpected URL: {url}")

            s3_puts = []

            def _fake_put(url, data=b"", headers=None, timeout=30.0):
                s3_puts.append((url, len(data), headers or {}))
                return _FakeResp(200, {}, headers={"ETag": '"etag123"'})

            live_pub = PubloraEnterpriseAdapter(
                api_key="sk_test12345678_masked.samplekey",
                db_path=db,
                breaker=CircuitBreaker("live_cb"),
            )
            avatar = PROJECT_ROOT / "final_photos" / "sadique_profile_permanent.jpg"
            with patch("integrations.publora_enterprise_adapter.requests.request", side_effect=_fake_request), \
                 patch("integrations.publora_enterprise_adapter.requests.put", side_effect=_fake_put):
                res = live_pub.publish_or_queue(
                    caption="Scheduled enterprise test post",
                    media_path=str(avatar),
                    target_platforms=["instagram", "linkedin"],
                    post_type="schedule",
                    scheduled_time="2026-12-10T10:00:00Z",
                )

            self.assertTrue(res["ok"])
            self.assertEqual(res["mode"], "publora_live")
            self.assertEqual(res["postGroupId"], "pg_test_123")
            self.assertEqual(res["status"], "scheduled")
            self.assertEqual(len(s3_puts), 1)
            self.assertEqual(s3_puts[0][1], 727797)
            self.assertNotIn("x-publora-key", s3_puts[0][2])
            self.assertEqual(live_pub.outbox_stats()["sent"], 1)
            diag = live_pub.diagnostics(live_probe=False)
            self.assertEqual(diag["api_key_masked"], "sk_test12345...")


if __name__ == "__main__":
    unittest.main()
