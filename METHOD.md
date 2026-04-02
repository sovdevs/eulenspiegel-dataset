## Data Collection via Structured Web Retrieval

Instead of relying on heuristic URL generation, data collection was performed via structured retrieval of publicly available cartoon entries from the satirical magazine *Eulenspiegel*.

A search query ("cartoon der Woche") was used to identify all relevant entries through the website’s search interface:

https://eulenspiegel-zeitschrift.de/?s=cartoon+der+Woche

From the resulting pages, all article URLs corresponding to weekly cartoons were extracted.

Each article page was then processed individually to extract:

- the main cartoon image (JPEG)
- the title of the cartoon
- the publication date
- the source URL

The images were downloaded and stored locally, while metadata was saved in a structured JSONL format.

This approach ensures that:
- only valid and published entries are collected
- metadata is consistently captured
- the process remains fully reproducible

Compared to brute-force URL enumeration, this method reduces noise and aligns better with reproducible data collection practices.


-- 359 CDW urls found.
