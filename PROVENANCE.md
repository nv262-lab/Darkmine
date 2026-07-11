# Provenance and Data Availability

## Relationship to the published paper

This repository accompanies the paper:

> U. R. Jammula and N. S. Vummaneni, "DARKMINE: Deep Learning for Dark Web Threat
> Intelligence - Anonymous Attack Infrastructure Attribution and Criminal
> Organization Detection," *2026 14th International Symposium on Digital Forensics
> and Security (ISDFS)*, Boston, MA, USA, 2026, pp. 1-6,
> doi: 10.1109/ISDFS69419.2026.11458972.

## Availability of the original research data

The original corpus used to evaluate DARKMINE in the paper **cannot be released
publicly** due to legal and ethical restrictions governing dark-web and
underground-community data (including terms of collection, privacy considerations,
and applicable research-use constraints). This restriction applies to the raw
collected data itself.

## What this repository provides instead

To support reproducibility, reuse, and benchmarking without releasing restricted
material, this repository provides a **programmatically generated benchmark**. The benchmark data is:

- **Programmatically generated** by `generate_darkmine_dataset.py`, not scraped or
  collected;
- **Modeled on** the structure and reported statistics of the corpus described in
  the paper (record volumes, entity counts, task labels, and pinned task
  parameters);
- **Not** the original evaluation data, and **not** a substitute for it as evidence
  of the paper's specific reported results. Its headline statistics match the paper
  by design (they are set as generation parameters), so it should be understood as a
  structural analogue for building and testing pipelines — not as an independent
  reproduction of the paper's measurements.

## Intended use

The benchmark is intended for developing, testing, and comparing
DARKMINE-style methods on the same task structure. Users who require the original
restricted data for exact replication should contact the authors regarding
permissible access under the applicable restrictions.

## How to cite

Please cite both the paper (see `CITATION.bib`) and this benchmark (programmatically generated; see above). The
benchmark is released under CC BY 4.0.
