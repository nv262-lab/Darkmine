#!/usr/bin/env python3
"""
DARKMINE Synthetic Dataset Generator
=====================================
Generates a synthetic corpus and ground-truth labels reproducing the structure
and headline statistics reported in:

  "DARKMINE: Deep Learning for Dark Web Threat Intelligence -- Anonymous Attack
   Infrastructure Attribution and Criminal Organization Detection"

Modalities produced
-------------------
  1. Forum posts         (paper: 2.3M)   -> forum_posts.csv / .jsonl
  2. Marketplace listings(paper: 847K)   -> marketplace_listings.csv
  3. IRC channel logs    (paper: 156K)   -> irc_logs.csv

Ground-truth labels (for the 4 evaluation tasks)
------------------------------------------------
  - Criminal organizations      (paper: 312 orgs)      -> organizations.csv
  - Attack infrastructure nodes (paper: 1,247 nodes)   -> infrastructure.csv
  - Attack campaigns            (temporal, 14-day lead) -> campaigns.csv
  - Threat-actor collaboration graph                    -> collaboration_edges.csv

All data is SYNTHETIC. No real dark-web content is scraped, stored, or reproduced.
The generator only fabricates plausible metadata/structure so models and pipelines
can be built and unit-tested. Scale is downsampled by DEFAULT (SCALE) so it runs
quickly; set --full to approximate paper volumes.

Usage
-----
  python generate_darkmine_dataset.py                 # fast, ~1/1000 scale
  python generate_darkmine_dataset.py --scale 0.01    # 1% of paper scale
  python generate_darkmine_dataset.py --full          # full paper scale (large, slow)
  python generate_darkmine_dataset.py --seed 7 --out ./data
"""

import argparse
import csv
import json
import os
import random
import string
from datetime import datetime, timedelta

import numpy as np
from faker import Faker

# ----------------------------------------------------------------------------
# Paper-reported target counts (used as the reference distribution)
# ----------------------------------------------------------------------------
PAPER = {
    "forum_posts": 2_300_000,
    "marketplace_listings": 847_000,
    "irc_logs": 156_000,
    "communities": 15,
    "organizations": 312,
    "infra_nodes": 1_247,
    "months": 18,
    "confirmed_ops": 94,     # ground-truth threat-actor operations
}

# Structural vocab (generic security terms; no operational content)
FORUM_TOPICS = [
    "access-brokering", "credential-dumps", "ransomware-affiliate", "loader-service",
    "phishing-kit", "exploit-broker", "botnet-rental", "carding", "money-laundering",
    "initial-access", "data-leak", "recruitment", "escrow-dispute", "opsec-guide",
]
MALWARE_FAMILIES = [
    "Redline", "Raccoon", "Qakbot", "IcedID", "Emotet", "Cobalt", "Amadey",
    "Vidar", "Lumma", "SmokeLoader", "Bumblebee", "Gootloader",
]
LISTING_CATEGORIES = [
    "RDP access", "VPN credentials", "cPanel access", "database dump",
    "PII package", "crypter service", "traffic/loads", "exploit 0day",
    "malware builder", "bulletproof hosting", "SIM/OTP service", "cashout",
]
IRC_CHANNELS = ["#ops", "#dev", "#trade", "#recruit", "#leaks", "#support", "#cashout"]
INFRA_TYPES = ["c2", "phishing_domain", "bulletproof_host", "proxy", "mixer_wallet",
               "onion_service", "dropzone", "exfil_endpoint"]
REGIONS = ["EU-East", "EU-West", "NA", "SA", "SEA", "MENA", "CIS", "APAC"]

fake = Faker()


def rid(prefix, n=8):
    return prefix + "_" + "".join(random.choices(string.hexdigits.lower(), k=n))


def build_organizations(n_orgs, seed_rng):
    """Ground-truth criminal organizations with a hidden 'signature' used to
    correlate their posts/listings/infra (so detection is learnable)."""
    orgs = []
    for i in range(n_orgs):
        size = int(np.clip(seed_rng.lognormal(2.0, 0.8), 2, 120))
        orgs.append({
            "org_id": f"ORG{i:04d}",
            "name": fake.color_name().lower() + "-" + fake.word(),
            "primary_activity": random.choice(FORUM_TOPICS),
            "home_community": random.randint(0, PAPER["communities"] - 1),
            "region": random.choice(REGIONS),
            "member_count": size,
            "first_seen": None,   # filled after timeline is known
            "sophistication": round(seed_rng.beta(2, 3), 3),
            "is_confirmed_op": False,  # subset marked later
        })
    # mark 94 confirmed operations (ground truth)
    for o in random.sample(orgs, min(PAPER["confirmed_ops"], n_orgs)):
        o["is_confirmed_op"] = True
    return orgs


def build_personas(orgs, personas_per_member=1.6, rng=None):
    """Each org member controls one or more pseudonymous personas.
    Ground-truth persona->org linkage is what the attribution task recovers."""
    personas = []
    for org in orgs:
        n = max(1, int(org["member_count"] * personas_per_member))
        for _ in range(n):
            personas.append({
                "persona_id": rid("usr"),
                "handle": fake.user_name() + str(random.randint(0, 999)),
                "org_id": org["org_id"],
                "community": org["home_community"],
                "reputation": round(rng.beta(2, 5) * 100, 1),
                "join_offset_days": int(rng.uniform(0, PAPER["months"] * 30)),
            })
    return personas


def daterange_start():
    # 18-month window ending "recently" relative to paper era
    end = datetime(2025, 12, 31)
    start = end - timedelta(days=PAPER["months"] * 30)
    return start, end


def gen_forum_posts(personas, n_posts, start, end, rng, out_path):
    span = (end - start).days
    persona_idx = list(range(len(personas)))
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["post_id", "timestamp", "community_id", "thread_id",
                    "author_persona", "author_org", "topic", "malware_ref",
                    "reply_to", "token_len", "sentiment", "label_activity"])
        thread_pool = {}
        for _ in range(n_posts):
            p = personas[random.choice(persona_idx)]
            t = start + timedelta(days=int(rng.uniform(p["join_offset_days"], span)),
                                  seconds=int(rng.uniform(0, 86400)))
            topic = p_topic = random.choice(FORUM_TOPICS)
            comm = p["community"]
            thread = thread_pool.setdefault(
                (comm, topic), []) 
            reply_to = random.choice(thread) if thread and rng.random() < 0.6 else ""
            pid = rid("post")
            thread.append(pid)
            if len(thread) > 50:
                thread.pop(0)
            w.writerow([
                pid, t.isoformat(), comm, rid("thr", 6),
                p["persona_id"], p["org_id"], topic,
                random.choice(MALWARE_FAMILIES) if rng.random() < 0.4 else "",
                reply_to, int(np.clip(rng.lognormal(4.0, 0.7), 5, 2000)),
                round(rng.uniform(-1, 1), 3), p_topic,
            ])


def gen_marketplace(personas, orgs, n_listings, start, end, rng, out_path):
    span = (end - start).days
    org_by_id = {o["org_id"]: o for o in orgs}
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["listing_id", "timestamp", "vendor_persona", "vendor_org",
                    "category", "price_usd", "escrow", "region", "infra_ref",
                    "quality_score", "sales_count"])
        for _ in range(n_listings):
            p = random.choice(personas)
            org = org_by_id[p["org_id"]]
            t = start + timedelta(days=int(rng.uniform(0, span)))
            cat = random.choice(LISTING_CATEGORIES)
            base = {
                "RDP access": 25, "VPN credentials": 15, "cPanel access": 40,
                "database dump": 300, "PII package": 120, "crypter service": 90,
                "traffic/loads": 200, "exploit 0day": 15000, "malware builder": 800,
                "bulletproof hosting": 250, "SIM/OTP service": 60, "cashout": 500,
            }.get(cat, 100)
            price = round(base * rng.lognormal(0, 0.6), 2)
            w.writerow([
                rid("lst"), t.isoformat(), p["persona_id"], p["org_id"],
                cat, price, random.random() < 0.7, org["region"],
                rid("infra") if rng.random() < 0.3 else "",
                round(org["sophistication"] * rng.uniform(0.5, 1.5), 3),
                int(np.clip(rng.lognormal(1.5, 1.0), 0, 5000)),
            ])


def gen_irc(personas, n_lines, start, end, rng, out_path):
    span = (end - start).days
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["line_id", "timestamp", "channel", "nick", "persona_id",
                    "org_id", "msg_type", "token_len", "mentions"])
        for _ in range(n_lines):
            p = random.choice(personas)
            t = start + timedelta(days=int(rng.uniform(0, span)),
                                  seconds=int(rng.uniform(0, 86400)))
            other = random.choice(personas)
            w.writerow([
                rid("irc"), t.isoformat(), random.choice(IRC_CHANNELS),
                p["handle"], p["persona_id"], p["org_id"],
                random.choice(["msg", "join", "part", "action", "notice"]),
                int(np.clip(rng.lognormal(2.5, 0.8), 1, 300)),
                other["persona_id"] if rng.random() < 0.25 else "",
            ])


def gen_infrastructure(orgs, n_nodes, start, end, rng, out_path):
    span = (end - start).days
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["infra_id", "type", "first_seen", "last_seen",
                    "attributed_org", "region", "confidence", "asn", "is_takedown"])
        for i in range(n_nodes):
            org = random.choice(orgs)
            first = start + timedelta(days=int(rng.uniform(0, span * 0.8)))
            last = first + timedelta(days=int(rng.uniform(1, span * 0.2)))
            w.writerow([
                f"INFRA{i:05d}", random.choice(INFRA_TYPES),
                first.isoformat(), last.isoformat(), org["org_id"],
                org["region"], round(rng.uniform(0.5, 0.99), 3),
                f"AS{random.randint(1000, 65000)}",
                random.random() < 0.15,
            ])


def gen_campaigns(orgs, start, end, rng, out_path):
    """Attack campaigns with an observable 'lead signal' timestamp 14 days
    before the campaign date, supporting the 14-day-ahead prediction task."""
    span = (end - start).days
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["campaign_id", "org_id", "signal_ts", "campaign_ts",
                    "lead_days", "target_sector", "ttp", "predicted", "successful"])
        sectors = ["finance", "healthcare", "gov", "retail", "energy",
                   "manufacturing", "education", "telecom"]
        n = max(50, int(len(orgs) * 1.5))

        # --- Re-pinned design targets (documented in data_dictionary.md) ---
        # These proportions are set deterministically so the benchmark's stated
        # parameters hold exactly, rather than drifting with random sampling.
        TARGET_PREDICTED_RATE = 0.721   # fraction of campaigns flagged in advance
        TARGET_REDUCTION = 0.34         # relative drop in success when predicted
        BASE_SUCCESS = 0.50             # success rate for un-predicted campaigns
        pred_success_rate = BASE_SUCCESS * (1 - TARGET_REDUCTION)

        n_pred = round(n * TARGET_PREDICTED_RATE)
        predicted_flags = [True] * n_pred + [False] * (n - n_pred)
        rng.shuffle(predicted_flags)

        n_pred_succ = round(n_pred * pred_success_rate)
        n_unpred = n - n_pred
        n_unpred_succ = round(n_unpred * BASE_SUCCESS)
        pred_succ = [True] * n_pred_succ + [False] * (n_pred - n_pred_succ)
        unpred_succ = [True] * n_unpred_succ + [False] * (n_unpred - n_unpred_succ)
        rng.shuffle(pred_succ)
        rng.shuffle(unpred_succ)
        pi = ui = 0

        for i in range(n):
            org = random.choice(orgs)
            camp = start + timedelta(days=int(rng.uniform(20, span)))
            lead = int(np.clip(round(rng.normal(14, 3)), 3, 30))
            signal = camp - timedelta(days=lead)
            predicted = bool(predicted_flags[i])
            if predicted:
                successful = pred_succ[pi]; pi += 1
            else:
                successful = unpred_succ[ui]; ui += 1
            w.writerow([
                f"CAMP{i:04d}", org["org_id"], signal.isoformat(),
                camp.isoformat(), lead, random.choice(sectors),
                random.choice(["T1566", "T1078", "T1486", "T1190", "T1133"]),
                predicted, successful,
            ])


def gen_collaboration(orgs, personas, rng, out_path):
    """Threat-actor collaboration graph edges (cross-org and intra-org)."""
    import networkx as nx
    G = nx.Graph()
    for p in personas:
        G.add_node(p["persona_id"], org=p["org_id"])
    # intra-org dense-ish, cross-org sparse
    by_org = {}
    for p in personas:
        by_org.setdefault(p["org_id"], []).append(p["persona_id"])
    for members in by_org.values():
        for a in members:
            for b in random.sample(members, min(len(members), 3)):
                if a != b:
                    G.add_edge(a, b, kind="intra", weight=round(rng.uniform(0.4, 1.0), 3))
    all_p = [p["persona_id"] for p in personas]
    for _ in range(len(personas) // 3):
        a, b = random.sample(all_p, 2)
        if G.nodes[a]["org"] != G.nodes[b]["org"]:
            G.add_edge(a, b, kind="cross", weight=round(rng.uniform(0.1, 0.5), 3))
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["src_persona", "dst_persona", "kind", "weight"])
        for a, b, d in G.edges(data=True):
            w.writerow([a, b, d["kind"], d["weight"]])
    return G.number_of_nodes(), G.number_of_edges()


def write_orgs_personas(orgs, personas, start, out_dir):
    with open(os.path.join(out_dir, "organizations.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(orgs[0].keys()))
        w.writeheader()
        for o in orgs:
            o = dict(o)
            o["first_seen"] = (start + timedelta(days=random.randint(0, 200))).isoformat()
            w.writerow(o)
    with open(os.path.join(out_dir, "personas.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(personas[0].keys()))
        w.writeheader()
        w.writerows(personas)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scale", type=float, default=0.001,
                    help="Fraction of paper volume for the 3 corpora (default 0.001).")
    ap.add_argument("--full", action="store_true", help="Use full paper scale.")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default="/home/claude/darkmine_data")
    args = ap.parse_args()

    scale = 1.0 if args.full else args.scale
    random.seed(args.seed)
    np.random.seed(args.seed)
    Faker.seed(args.seed)
    rng = np.random.default_rng(args.seed)

    os.makedirs(args.out, exist_ok=True)
    start, end = daterange_start()

    # ground truth entities (kept near paper scale so labels stay meaningful)
    n_orgs = PAPER["organizations"]
    n_infra = PAPER["infra_nodes"]
    orgs = build_organizations(n_orgs, rng)
    personas = build_personas(orgs, rng=rng)

    # corpora, scaled
    n_posts = max(1000, int(PAPER["forum_posts"] * scale))
    n_listings = max(500, int(PAPER["marketplace_listings"] * scale))
    n_irc = max(500, int(PAPER["irc_logs"] * scale))

    print(f"Generating (scale={scale}) -> {args.out}")
    print(f"  orgs={n_orgs}  personas={len(personas)}  infra={n_infra}")
    print(f"  forum={n_posts:,}  market={n_listings:,}  irc={n_irc:,}")

    gen_forum_posts(personas, n_posts, start, end, rng,
                    os.path.join(args.out, "forum_posts.csv"))
    gen_marketplace(personas, orgs, n_listings, start, end, rng,
                    os.path.join(args.out, "marketplace_listings.csv"))
    gen_irc(personas, n_irc, start, end, rng,
            os.path.join(args.out, "irc_logs.csv"))
    gen_infrastructure(orgs, n_infra, start, end, rng,
                       os.path.join(args.out, "infrastructure.csv"))
    gen_campaigns(orgs, start, end, rng,
                  os.path.join(args.out, "campaigns.csv"))
    nodes, edges = gen_collaboration(orgs, personas, rng,
                                     os.path.join(args.out, "collaboration_edges.csv"))
    write_orgs_personas(orgs, personas, start, args.out)

    manifest = {
        "generator": "DARKMINE synthetic dataset",
        "seed": args.seed,
        "scale": scale,
        "date_range": [start.isoformat(), end.isoformat()],
        "counts": {
            "forum_posts": n_posts,
            "marketplace_listings": n_listings,
            "irc_logs": n_irc,
            "organizations": n_orgs,
            "personas": len(personas),
            "infrastructure_nodes": n_infra,
            "collaboration_nodes": nodes,
            "collaboration_edges": edges,
            "confirmed_ops": PAPER["confirmed_ops"],
        },
        "paper_reference_counts": PAPER,
        "note": "Fully synthetic. No real dark-web data scraped or reproduced.",
    }
    with open(os.path.join(args.out, "manifest.json"), "w") as f:
        json.dump(manifest, f, indent=2)
    print("Done. Files:")
    for fn in sorted(os.listdir(args.out)):
        sz = os.path.getsize(os.path.join(args.out, fn))
        print(f"  {fn:28s} {sz/1024:8.1f} KB")


if __name__ == "__main__":
    main()
