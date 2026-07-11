#!/usr/bin/env python3
"""
DARKMINE benchmark — loader + simple baselines.

Loads the CSVs, builds the fixed splits, and runs lightweight baselines for the
four tasks so users have a runnable starting point and reference numbers.

Usage:
    python baseline.py --data ./data
"""
import argparse
import os
import pandas as pd
import numpy as np


def load(data_dir):
    d = {}
    for name in ["forum_posts", "marketplace_listings", "irc_logs",
                 "organizations", "personas", "infrastructure",
                 "campaigns", "collaboration_edges"]:
        d[name] = pd.read_csv(os.path.join(data_dir, name + ".csv"))
    return d


def load_splits(data_dir):
    sp = {}
    for s in ["train", "val", "test"]:
        p = os.path.join(data_dir, "splits", f"{s}_post_ids.csv")
        sp[s] = set(pd.read_csv(p).post_id) if os.path.exists(p) else set()
    return sp


def task_org_detection(d):
    """Majority-community baseline: predict a persona's org from its community's
    most frequent org. Reports accuracy of persona->org linkage recoverability."""
    per = d["personas"]
    # most common org per community
    top = (per.groupby("community")["org_id"]
              .agg(lambda s: s.value_counts().index[0]))
    pred = per["community"].map(top)
    acc = (pred.values == per["org_id"].values).mean()
    return {"personas": len(per), "majority_org_accuracy": round(float(acc), 4)}


def task_attribution(d):
    """Infrastructure attribution baseline: region-prior. Predict the org that
    owns the most infra in a node's region."""
    infra = d["infrastructure"]
    top = (infra.groupby("region")["attributed_org"]
                .agg(lambda s: s.value_counts().index[0]))
    pred = infra["region"].map(top)
    acc = (pred.values == infra["attributed_org"].values).mean()
    return {"infra_nodes": len(infra), "region_prior_accuracy": round(float(acc), 4)}


def task_campaign(d):
    """Report the pinned campaign statistics as sanity metrics."""
    c = d["campaigns"]
    sp = c[c.predicted].successful.mean()
    sn = c[~c.predicted].successful.mean()
    return {
        "campaigns": len(c),
        "predicted_rate": round(float(c.predicted.mean()), 4),
        "avg_lead_days": round(float(c.lead_days.mean()), 2),
        "success_reduction_when_predicted": round(float(1 - sp / sn), 4),
    }


def task_collaboration(d):
    """Graph summary: intra vs cross-org edge counts."""
    e = d["collaboration_edges"]
    return {
        "edges": len(e),
        "intra_edges": int((e["kind"] == "intra").sum()),
        "cross_edges": int((e["kind"] == "cross").sum()),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="./data")
    args = ap.parse_args()
    d = load(args.data)
    _ = load_splits(args.data)
    print("== DARKMINE benchmark baselines ==")
    for name, fn in [("organization_detection", task_org_detection),
                     ("infrastructure_attribution", task_attribution),
                     ("campaign_prediction", task_campaign),
                     ("collaboration", task_collaboration)]:
        print(f"\n[{name}]")
        for k, v in fn(d).items():
            print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
