# Shared Knowledge handling

Issue #18. The lookup and reconciliation rules now live in shared guides. Both issue implementation and PR follow-up require the lookup before local Knowledge or edits. `implement-issue` stages only the final local text after the last review round or an explicit skip. PR follow-up reconciles after its local fixes and before publication. Known older drafts are not replaced or duplicated; each updated local file has a report outcome.

Static checks: links resolve, both workflows invoke lookup and reconciliation, early staging was removed from `implement-issue`, and the final check follows review. The change is prose only; runtime behavior still needs an isolated agent test with and without MDBase, including a Knowledge correction after review.
