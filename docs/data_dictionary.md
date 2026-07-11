# DARKMINE Synthetic Dataset — Data Dictionary

Legend: **[L]** = ground-truth label, **[F]** = feature/metadata, **[K]** = key/id

## forum_posts.csv
| Column | Type | Notes |
|---|---|---|
| post_id | str [K] | unique post id |
| timestamp | ISO8601 [F] | post time (18-month window) |
| community_id | int [F] | 0–14, one of 15 communities |
| thread_id | str [F] | thread grouping |
| author_persona | str [K→personas] | pseudonym id |
| author_org | str [L] | ground-truth org (attribution target) |
| topic | str [F/L] | activity category |
| malware_ref | str [F] | referenced family or blank |
| reply_to | str [F] | parent post_id or blank |
| token_len | int [F] | synthetic length proxy |
| sentiment | float [F] | −1..1 |
| label_activity | str [L] | activity label |

## marketplace_listings.csv
| Column | Type | Notes |
|---|---|---|
| listing_id | str [K] | |
| timestamp | ISO8601 [F] | |
| vendor_persona | str [K→personas] | |
| vendor_org | str [L] | |
| category | str [F] | listing category |
| price_usd | float [F] | |
| escrow | bool [F] | |
| region | str [F] | |
| infra_ref | str [F] | link to infrastructure or blank |
| quality_score | float [F] | |
| sales_count | int [F] | |

## irc_logs.csv
| Column | Type | Notes |
|---|---|---|
| line_id | str [K] | |
| timestamp | ISO8601 [F] | |
| channel | str [F] | one of 7 channels |
| nick | str [F] | display handle |
| persona_id | str [K→personas] | |
| org_id | str [L] | |
| msg_type | str [F] | msg/join/part/action/notice |
| token_len | int [F] | |
| mentions | str [F] | mentioned persona or blank |

## organizations.csv
| Column | Type | Notes |
|---|---|---|
| org_id | str [K] | |
| name | str [F] | synthetic label |
| primary_activity | str [L] | |
| home_community | int [F] | |
| region | str [F] | |
| member_count | int [F] | |
| first_seen | ISO8601 [F] | |
| sophistication | float [F] | 0..1 |
| is_confirmed_op | bool [L] | 94 True = ground-truth operations |

## personas.csv
| Column | Type | Notes |
|---|---|---|
| persona_id | str [K] | |
| handle | str [F] | |
| org_id | str [L] | attribution ground truth |
| community | int [F] | |
| reputation | float [F] | |
| join_offset_days | int [F] | |

## infrastructure.csv
| Column | Type | Notes |
|---|---|---|
| infra_id | str [K] | |
| type | str [F] | c2/phishing/host/etc |
| first_seen / last_seen | ISO8601 [F] | |
| attributed_org | str [L] | attribution ground truth |
| region | str [F] | |
| confidence | float [F] | |
| asn | str [F] | |
| is_takedown | bool [F] | |

## campaigns.csv
| Column | Type | Notes |
|---|---|---|
| campaign_id | str [K] | |
| org_id | str [L] | |
| signal_ts | ISO8601 [F] | observable signal (~14d before) |
| campaign_ts | ISO8601 [L] | attack date (prediction target) |
| lead_days | int [F] | signal→attack gap |
| target_sector | str [L] | |
| ttp | str [F] | MITRE-style technique id |
| predicted | bool [L] | whether model would have flagged it |
| successful | bool [L] | outcome |

### Campaign design targets (pinned)

The campaign task is parameterized to the following design targets, set
deterministically so they hold across regeneration (subject to integer rounding
on the campaign count):

| Parameter | Target |
|---|---|
| Prediction rate (`predicted`=True) | 72.1% |
| Prediction lead (`lead_days`) | 14 days (mean) |
| Success reduction when predicted | 34% relative |
| Base success rate (un-predicted) | 50% |

## collaboration_edges.csv
| Column | Type | Notes |
|---|---|---|
| src_persona / dst_persona | str [K] | edge endpoints |
| kind | str [L] | intra / cross (org) |
| weight | float [F] | tie strength |
