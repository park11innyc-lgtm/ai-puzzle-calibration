# ai-puzzle-calibration

**Prove it before you trust it:** a pre-registered study of when a frontier AI model is confidently wrong on Jane Street's probability puzzles, and which check catches it.

- Results and write-up: [STUDY.md](STUDY.md)
- Pre-registration, committed before any solve: [STUDY_PREREG.md](STUDY_PREREG.md)
- Data, code and agent outputs: [study/](study/)
- Worked appendix cases: the four `20xx-xx-*.md` files and [code/](code/)

## Provenance
This history was extracted from a private working repository with the original commit times preserved. The order is: pre-registration → cold answers → verification ladder → adversary → unblinding. Git timestamps are self-reported, so treat them as a record, not proof. One file was changed throughout this history for publication. `study/statements.json` now holds only links, titles and a one-line paraphrase per puzzle. The fuller restatements the agents actually received stay in the private repo, because the puzzle text belongs to Jane Street ([janestreet.com/puzzles](https://www.janestreet.com/puzzles/)). That matters for one result: the Planetary Parade miss came from our own restatement, which dropped a rule (see STUDY.md). `STUDY_PREREG.md` is byte-identical to the private copy (git blob `45405e60f45e748ce3a061ce6f50fbae8d8e943e`).

## Reproduce
```bash
pip install numpy scipy mpmath
cd study && python analysis.py      # scores the logged CSVs -> results.txt
python ../code/tug_of_war.py        # an appendix check
```
