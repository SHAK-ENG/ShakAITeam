# Recipe: bug-fix
v1 · seed · not yet proven by rewards. Edit it after every task based on RECIPE: notes.

1. Read `entities/<slug>/knowledge.md` for the build and test commands and the module map. Don't re-explore what's there.
2. Reproduce with the narrowest command; capture the exact failing output (trimmed).
3. Find the cause with Grep and line-range reads. State the root cause in one line before editing.
4. Write the failing test first, then make a minimal fix; follow neighbouring patterns.
5. Run only the affected tests + type check. Two failed attempts → ESCALATE with the diagnosis.
6. Return KNOWLEDGE lines for any command or module location you had to discover.
