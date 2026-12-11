# MDBase knowledge bridge experiment

Issue #16. `implement-issue` searches published MDBase knowledge in the current repo context first, opens relevant hits in full, and uses local Knowledge for uncovered or potentially newer information. Missing or failed MDBase leaves the local path intact. New or corrected notes are still written locally first and optionally staged in MDBase; uncertain scope is repo-specific. No automatic publication, backfill, or configuration switches.

Static checks on the GitHub branch verified lookup ordering, full reads, local fallback, conservative duplicate handling, and staging-only writes. Only the skill and this report changed. No build or independent implementation review for the prose-only change. Actual agent behavior with and without MDBase remains to be tested on synthetic data.

## Pilot follow-up

In IsometricEngine #63, MDBase search followed local Knowledge and full retrieval followed the first code edit. The worker did successfully stage both a new note and a correction. In #62, search followed the first code edit. The skill now has an ordered checkpoint before local Knowledge or code edits and requires a proposal reference or concrete skip reason for each substantive local Knowledge write.

Verified the skill diff and ordered markers statically; no executable code changed. Next live checks: repo search and full hit before local Knowledge/code; local fallback with a concrete reason if MDBase is unavailable; new and corrected local notes each record a confirmed proposal or skip reason. For a known published correction, verify the existing entry and exact `base` revision. No live test or installation change in this follow-up.
