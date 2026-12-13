# Editorial record

This is the author's record for the first edition. No independent editorial or visual review was run on this paper; the protected review records are untouched.

## Contribution and reader

The paper answers two questions for readers who build or evaluate secure systems and for readers interested in why high-assurance computing did not become the default. First, how much of a common complaint holds: that security was solved by the mid-1980s and abandoned for reasons of incentive and pay. Second, what a working definition of security as bounded influence implies when it is checked exactly. Confidence is high for the computations (exhaustive or exact, recorded run), moderate for the historical reading (primary sources read in full for the central claims, two secondary works only through abstracts), and limited for the architecture section, which is a proposal.

The new results, against the literature inspected: the reduction of full service under perfect privacy to a transversal number of receipt classes (Proposition 1) and, for balanced splits, to complement-balanced label multisets via König's theorem (Proposition 2); the observation that minimal infeasible families are all triples in the six-machine case; the finding that refunding an uncertain reservation preserves the conservation identity and breaks only coverage. The phenomenon that separately safe reports compose into disclosure is old (McCullough, secret sharing, query auditing, quantitative information flow, private allocators) and is credited.

## Material worth preserving

- The VAX/SVS sequence: field test by 1989, cancellation in February 1990 for business reasons, with customers asking for workstations, networking and graphical interfaces. It is the strongest single piece of evidence for the hypothesis and also shows its limit.
- The wage table, which refutes the pay claim with the occupation's own median and 90th percentile.
- The negative-control table, which shows why a checker must test coverage and not only the sum identity.
- The composition worked example (three halves, each perfectly private, jointly revealing the occupied pair).

## Reverse outline

- A hypothesis about forty years of insecure software: states the three claims (technical, economic, pay) and the plan.
- What was known by the mid-1980s: reference monitor, principles, Multics, confinement, TCSEC, VAX VMM, KeyKOS and the confused deputy. Supports the technical claim in part.
- What was not solved: covert and side channels, verification cost, networking, usability, composition. Limits the technical claim.
- Incentives, pay and a verdict: Anderson's incentive argument, the vendors' and customers' deadlock, the OEWS wage table, the verdict table.
- A working definition of security: four bounds over coalitions and horizon; total variation and its operational reading; the workstation illustration.
- Physical coupling and the things that come free: the drone on the power line; three senses of free; the accumulation model and figure.
- A budget that survives delegation: conservation versus coverage, exhaustive search, negative controls.
- When the accounting is the leak: the allocation formula and LP check; composition of count reports, Propositions 1 and 2, figure; relation to earlier work.
- Obligations from firmware to application: layer table, each obligation with a falsifiable claim; proposal and tested results kept apart.
- Differences from the seed and from the hypothesis: seed table and where the results cut against the hypothesis.
- Code and data availability.

Gaps: the networking and mobile part of "what was not solved" is argued from the sources' own statements and is thinner than the covert-channel part. Repetition: the verdict is stated in the history half and revisited in the last section; the second pass ties it to the formal results and is kept.

## Strongest rival

The rival account says the hypothesis is right in substance: the knowledge existed, A1 systems were built, and the market chose features and speed because buyers could not observe security and vendors bore no liability (Anderson 2001; Anderson and Moore 2006; Karger and Schell 2002). On this account the open problems listed here are refinements, not reasons the field failed, and better incentives would have produced secure defaults. The paper accepts most of this for the period's single-machine, military-style threat model. It departs where the rival extends "solved" to networked, user-facing and composed systems: the sources of the period themselves called confinement and covert channels unsolved, the evaluated systems were cancelled partly because they lacked networking and graphical interfaces, and the formal results show bounds that hold locally and fail under repetition and combination. If the rival is right, incentive reform alone would close most of the gap; if this paper is right, incentive reform is necessary and still leaves the composition problem open.

## Decisions and remaining checks

- Title as chosen by the owner. Date December 2026. Abstract written last (248 words).
- The seed's SQLite transaction prototype was not rebuilt and is not presented as a security mechanism.
- Seed numbers were recomputed from independent code; every recomputed number matched. The ledger model differs (delegation and vector budgets added; physical consumption tracked), and the refund rule is reclassified from a conservation failure to a coverage failure.
- Wage data frozen from the BLS API with hashes; the BLS citation year is the release year.
- The lipner2012 DOI was dropped because the registry's author order differs from the printed article (see sources.md).
- The KeyKOS metering remark stays in prose without a claim entry.
- Executed: recorded run `checks` (PASS); 8 unit tests; numeral audit (every occurrence bound, no allowlist); `papers claims`; `papers refs --verify`; `papers standards`; `papers build` and inspection of every rendered page; `papers check`. Results are in audit.md.
- Still needed: an independent editorial and visual review; full reading of Karger et al. 1991 and Lipner 2015; verification of the identity-only citations against full texts; the IEEE version of Hoang et al. 2024.
