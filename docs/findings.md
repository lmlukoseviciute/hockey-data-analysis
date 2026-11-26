# Observed findings

Source checked on 26 November 2026 by fetching all source pages and parsing the fields with this repository's parser. These figures describe that source snapshot; recompute after later refreshes. The local extraction check did not run the database pipeline because the editing environment blocks PostgreSQL sockets. GitHub CI separately validates the pipeline against the saved fixture in PostgreSQL.

- **Coverage:** 582 team-season observations, 35 distinct source team labels, and 21 observed source years between 1990 and 2011. The source has no 2004 records. All 24 discovered pages parsed; no duplicate team-season keys or reported goal-difference mismatches were found.
- **Strongest mean among labels with at least five seasons:** Detroit Red Wings averaged 58.60% over 21 observed seasons, followed by New Jersey Devils at 53.43% over 21. These are unweighted averages of source season win proportions.
- **Scoring relationship:** in source year 2011, Pearson correlation between goal difference and win percentage was approximately 0.910. This is a within-season association, not evidence of causation.
- **2011 leaders:** Pittsburgh Penguins, New York Rangers and Vancouver Canucks shared the highest displayed win proportion, 0.622. This is not a league-points ranking.
- **Missing data:** 224 observations have blank overtime losses. Preserve those values as NULL rather than treating them as zero.

## Reproduce and extend

Run the full pipeline and the notebook. Record its run ID alongside any published analysis. Source labels are not verified franchise identities; renamed teams remain separate and reused labels may join distinct franchises. Season lengths differ, and ties are absent from the available columns.

Next investigate consecutive-season changes, within-season scoring comparisons, and high average performance with low variability, requiring a transparent minimum number of observed seasons.
