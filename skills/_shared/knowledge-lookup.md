# Knowledge lookup

Complete before reading local Knowledge files or making implementation or review-fix edits. Use the current issue or review comment to scope the lookup.

1. Resolve the canonical GitHub `owner/repo` and discover the configured MDBase lookup tools if needed. If known and authorized, call `search_entries` with `project` set to that repo. Search issue-relevant terms; listing or filtering categories is optional and does not replace the search.
2. Before consulting local Knowledge or editing, open every relevant hit in full via `get_entry` in the same scope. A preview is not a full read. With no useful hit, an unknown repo, an unavailable or denied tool, or a call error, fall back locally and record the actual lookup outcome or reason in the issue report.
3. Consult relevant `.project/Knowledge/` for uncovered information, possible newer corrections, or the full fallback. Follow [the Knowledge conventions](conventions.md): scan names, read plausible candidates, and skip a copy only when the full MDBase entry covers the relevant knowledge and there is no indication of a newer correction. A shared title or theme is not enough. Relevant knowledge is binding unless your own investigation disproves a checkable claim.
