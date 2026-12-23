# Failure Modes

| Failure | Cause | Control |
|---|---|---|
| Main memory keeps growing | Detail is written there first | Route at write time |
| Cleanup becomes a second job | Weekly review must undo daily writes | Keep main-memory items to one or two lines |
| Deleted facts return | Old copies remain in secondary files or ledgers | Correct every active copy; keep corrections explicit |
| Detail cannot be found | Main memory has no pointer | Reference the secondary file or topic |
| Secrets enter memory | Convenience copying | Mechanical secret-pattern scan; report file names only |
| Stale deadlines remain | Past dates are never reviewed | Weekly past-date check |
| Duplicate facts drift | Same fact stored in several places | One canonical location per fact |
| Review deletes useful context | Compression is treated as deletion | Move detail to secondary memory; delete only when obsolete |
