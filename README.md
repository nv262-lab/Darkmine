# DARKMINE Research Benchmark

> **Note:** This is a **programmatically generated** research benchmark. It contains
> no real scraped data, personal data, or collected dark-web content. All records are
> produced by the included generator and can be regenerated exactly from a fixed seed.

A reproducible research benchmark for the DARKMINE framework — anonymous attack
infrastructure attribution and criminal organization detection. It is designed to
mirror the structure and statistics of the source corpus so that DARKMINE-style
pipelines can be built, tested, and compared on four tasks:

1. Criminal organization detection
2. Infrastructure attribution
3. Attack-campaign prediction (14-day lead)
4. Threat-actor collaboration modeling

## Repository layout

```
darkmine-benchmark/
├── README.md
├── LICENSE                      # CC BY 4.0
├── CITATION.cff
├── requirements.txt
├── generate_darkmine_dataset.py # regenerates the full corpus from seed
├── docs/
│   └── data_dictionary.md       # per-column schema, labels vs features
└── data/                        # sample (1% scale) for quick use
    ├── DATA_NOTICE.md
    ├── forum_posts.csv
    ├── marketplace_listings.csv
    ├── irc_logs.csv
    ├── organizations.csv
    ├── personas.csv
    ├── infrastructure.csv
    ├── campaigns.csv
    ├── collaboration_edges.csv
    ├── manifest.json
    └── splits/                  # fixed 70/15/15 post-id splits
```

The `data/` folder holds a **1% sample** so the repo stays lightweight. Regenerate
the full corpus (2.3M posts / 847K listings / 156K IRC lines) locally:

```bash
pip install -r requirements.txt
python generate_darkmine_dataset.py --full --seed 42 --out ./data_full
```

The same seed reproduces the dataset exactly, including the pinned task parameters
(see `docs/data_dictionary.md`).

## Tasks & labels

| Task | Labels |
|---|---|
| Organization detection | `organizations.csv`, `personas.csv` |
| Infrastructure attribution | `infrastructure.csv` → `attributed_org` |
| Campaign prediction (14-day) | `campaigns.csv` |
| Collaboration modeling | `collaboration_edges.csv` |

## Related paper

This benchmark is **programmatically generated to mirror** the corpus described in the
following paper. It is not the original evaluation data used in that paper. The
original corpus cannot be released publicly due to legal and ethical restrictions on
dark-web data; see [`PROVENANCE.md`](PROVENANCE.md) for details.

> U. R. Jammula and N. S. Vummaneni, "DARKMINE: Deep Learning for Dark Web Threat
> Intelligence - Anonymous Attack Infrastructure Attribution and Criminal
> Organization Detection," *2026 14th International Symposium on Digital Forensics
> and Security (ISDFS)*, Boston, MA, USA, 2026, pp. 1-6,
> doi: 10.1109/ISDFS69419.2026.11458972.

## How to cite

If you use this benchmark, please cite **both** the benchmark (see `CITATION.cff`)
and the related paper above.

## License

CC BY 4.0 — see `LICENSE`. Free to use with attribution.
