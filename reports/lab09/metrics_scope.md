# Verified source data boundaries

12 frontend issues #15-26 were created and closed on 2026-12-04 (GitHub API).

Mean created-to-closed = **4.324 minutes**; P85 = **4.428 minutes**. These are record lifetimes, **not** In Progress -> Done cycle time.

Sprint 1 throughput: **not available**; Sprint 2 throughput: **not available**; WIP/CFD: **not available**; board transitions were not provided.

Run `python flow_metrics.py status_history.csv` after actual board-history export to compute cycle time and CFD.

`status_history_observed.csv` contains the 12 verified Open intervals. Intermediate board transitions are not inferred. The flow script requires a separate full board export.
