# MDBase knowledge bridge experiment

Issue #16. `implement-issue` searches published MDBase knowledge in the current repo context first, opens relevant hits in full, and uses local Knowledge for uncovered or potentially newer information. Missing or failed MDBase leaves the local path intact. New or corrected notes are still written locally first and optionally staged in MDBase; uncertain scope is repo-specific. No automatic publication, backfill, or configuration switches.

Static checks on the GitHub branch verified lookup ordering, full reads, local fallback, conservative duplicate handling, and staging-only writes. Only the skill and this report changed. No build or independent implementation review for the prose-only change. Actual agent behavior with and without MDBase remains to be tested on synthetic data.
