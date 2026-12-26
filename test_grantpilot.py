# -*- coding: utf-8 -*-
import unittest
from grantpilot_core import build_agent_card, evaluate_profile


class GrantPilotTests(unittest.TestCase):
    def test_agent_card_exposes_well_known_endpoints(self):
        card = build_agent_card("https://grantpilot.example.org")
        self.assertIn("/.well-known/agent.json", card["endpoints"]["agentCard"])
        self.assertIn("jsonld_profile_ingestion", card["capabilities"])

    def test_filters_paid_or_ineligible_and_ranks_matches(self):
        res = evaluate_profile(
            {"name": "Solo Innovator", "entityType": "individual", "country": "KR", "trl": 7, "zeroFeeOnly": True, "domains": ["energy", "voice-ai"]}
        )
        self.assertEqual(len(res["matched"]), 2)
        self.assertEqual(len(res["rejectedAudit"]), 1)
        self.assertEqual(res["rejectedAudit"][0]["id"], "closed-local-only-fund")


if __name__ == "__main__":
    unittest.main()
