# -*- coding: utf-8 -*-
"""
GrantPilot Web — Open Agentic Web Protocol (JSON-LD + /.well-known/agent.json + A2A JSON-RPC)
Matches small nonprofits & solo creators to verified global grants/challenges with auditable rule checks.
"""
from typing import Dict, List

OPPORTUNITIES: List[Dict] = [
    {
        "@context": "https://schema.org",
        "@type": "GrantOpportunity",
        "id": "edp-grid-resilience-2027",
        "title": "Clean Grid & Community Micro-Resilience Open Call",
        "funder": "European Energy Innovation Trust",
        "awardEUR": 10000,
        "entryFee": 0,
        "worldwideEligible": True,
        "allowedEntities": ["individual", "nonprofit", "startup"],
        "minTRL": 6,
        "domains": ["energy", "climate", "ai", "infrastructure"],
        "deadline": "2027-01-15",
        "requiredDeliverables": ["4-page Technical Dossier PDF", "6-Month Pilot Budget", "IP Compliance Declaration"],
    },
    {
        "@context": "https://schema.org",
        "@type": "GrantOpportunity",
        "id": "civic-elder-care-voice-grant",
        "title": "Accessible Aging & Voice AI Community Impact Fund",
        "funder": "Global Civic Health Foundation",
        "awardEUR": 25000,
        "entryFee": 0,
        "worldwideEligible": True,
        "allowedEntities": ["individual", "nonprofit", "research"],
        "minTRL": 5,
        "domains": ["healthcare", "accessibility", "voice-ai", "community"],
        "deadline": "2027-01-25",
        "requiredDeliverables": ["Working Prototype URL", "2-Min Accessibility Walkthrough", "Impact Metrics Table"],
    },
    {
        "@context": "https://schema.org",
        "@type": "GrantOpportunity",
        "id": "closed-local-only-fund",
        "title": "Municipal-Only Paid Membership Grant",
        "funder": "Local Chamber",
        "awardEUR": 5000,
        "entryFee": 150,
        "worldwideEligible": False,
        "allowedEntities": ["municipality"],
        "minTRL": 8,
        "domains": ["energy"],
        "deadline": "2027-02-01",
        "requiredDeliverables": ["Municipal Seal"],
    },
]


def build_agent_card(base_url: str = "http://127.0.0.1:8090") -> dict:
    return {
        "name": "GrantPilot Open Agentic Matcher",
        "version": "1.0.0",
        "protocol": "open-agentic-web-a2a/1.0",
        "description": "Verifies 4-gate eligibility (zero-fee, entity type, TRL, domain) over JSON-LD profiles and outputs transparent checklists.",
        "endpoints": {
            "agentCard": f"{base_url}/.well-known/agent.json",
            "opportunitiesCatalog": f"{base_url}/api/opportunities.jsonld",
            "a2aJsonRpc": f"{base_url}/api/a2a",
        },
        "capabilities": ["jsonld_profile_ingestion", "deterministic_eligibility_audit", "checklist_synthesis"],
    }


def evaluate_profile(profile: dict) -> dict:
    entity = profile.get("entityType", "individual").lower()
    trl = int(profile.get("trl", 6))
    domains = {d.lower() for d in profile.get("domains", [])}
    require_zero_fee = bool(profile.get("zeroFeeOnly", True))

    matched = []
    rejected = []
    for opp in OPPORTUNITIES:
        reasons = []
        if require_zero_fee and opp["entryFee"] > 0:
            reasons.append(f"Disqualified: entryFee={opp['entryFee']} > 0")
        if not opp["worldwideEligible"] and profile.get("country", "KR") != "LOCAL":
            reasons.append("Disqualified: geographic restriction")
        if entity not in opp["allowedEntities"]:
            reasons.append(f"Disqualified: entity '{entity}' not in {opp['allowedEntities']}")
        if trl < opp["minTRL"]:
            reasons.append(f"Disqualified: TRL {trl} < minTRL {opp['minTRL']}")
        overlap = sorted(domains.intersection(set(opp["domains"])))
        if not overlap:
            reasons.append("Disqualified: zero domain overlap")

        if reasons:
            rejected.append({"id": opp["id"], "title": opp["title"], "auditReasons": reasons})
        else:
            score = min(99, 65 + 10 * len(overlap) + max(0, (trl - opp["minTRL"]) * 5))
            matched.append(
                {
                    "id": opp["id"],
                    "title": opp["title"],
                    "funder": opp["funder"],
                    "awardEUR": opp["awardEUR"],
                    "deadline": opp["deadline"],
                    "matchScore": score,
                    "matchedDomains": overlap,
                    "actionChecklist": [f"[ ] Prepare {item}" for item in opp["requiredDeliverables"]],
                }
            )
    matched.sort(key=lambda x: (-x["matchScore"], -x["awardEUR"]))
    return {"applicant": profile.get("name", "Creator"), "matched": matched, "rejectedAudit": rejected}
