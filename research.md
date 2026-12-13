# Research

Findings, tiered by source proximity. T1 primary · T2 authoritative secondary · T3 reference · T4 general web (leads only). A claim that reaches the paper rests on a T1 or T2 source. The seed conversation of 13 December 2026 in `chats/seed/` was treated as data: it supplied the hypothesis and draft results, never support.

## The hypothesis

- [T4] Seed conversation, owner's opening messages: security was solved by the mid-1980s; insecure defaults since then come from incentives and from low pay for security engineers, compared with reported AI packages of a million dollars a month. Used only to state the hypothesis.

## What was known by the mid-1980s

- [T1] Anderson 1972, ESD-TR-73-51 Vol. II, section 3.4, p. 17: reference validation mechanism tamper proof, always invoked, small enough to be analysed and tested. Supports the reference-monitor paragraph.
- [T1] Saltzer and Schroeder 1975, section I-A3: eight design principles, which "serve best as warnings"; section II-C: complete confinement in a shared system very difficult, perhaps impossible. Supports the design-vocabulary paragraph.
- [T1] Karger and Schell 1974, ESD-TR-74-193 Vol. II, abstract and section 3.4.5: Multics not certifiably secure for open multilevel use but a base for a certifiably secure system; trap-door insertion. Supports the Multics paragraph.
- [T1] Karger and Schell 2002, section 6.2: the mainstream products of major vendors largely ignore the demonstrated technologies; vendors say the market will not pay; customers say they were never offered the choice. Supports the hypothesis in its originators' words and the deadlock paragraph.
- [T1] Lampson 1973, example list: the bill as a channel, reducible to a few bits but not to zero without far-reaching measures; time used as a channel. Supports the confinement paragraph and the allocation section.
- [T1] DoD 5200.28-STD 1985, section 8.0: covert channels above 100 bits/s are "high"; channels below 1 bit/s acceptable in most environments; audit of channels that may exceed 1 bit in 10 s. Supports the covert-channel paragraph.
- [T1] Karger et al. 1990, abstract and conclusions: VAX VMM kernel aimed at A1; a research effort not committed as a product; export controls on A1 systems reduce the market. Supports the VAX paragraph.
- [T1] Lipner, Jaeger and Zurko 2012, pp. 26 and 33: field test by 1989; cancellation in February 1990 for business reasons; customers wanted PCs, workstations, networking and GUIs; GUI support needed significant research. Supports the VAX paragraph and the verdict.
- [T1] Rajunas et al. 1986, abstract: KeyKOS, capability system with very small privileged code. [T4] KeyKOS metering hierarchy: general knowledge, prose only.
- [T2] Hardy 1988 (identity only): confused deputy; authority travels with the request.

## What was not solved

- [T1] Kocher 2019 abstract; Wang et al. 2022 (Hertzbleed, full text): side channels through speculation and through power turned into timing. [T2] Kocher 1996 and van Eck 1985 (identity only).
- [T1] Klein et al. 2009: machine-checked functional correctness of seL4. Murray et al. 2013, abstract: information-flow proof assumes compiler, assembly, hardware and boot code; timing channels outside scope. Ge et al. 2019: time protection as a missing OS abstraction.
- [T1] Lipner 2015, abstract only: evaluation costly and slow; vendor commitment waned.
- [T1] Whitten and Tygar 1999, abstract and user test: 90 minutes; the majority could not sign and encrypt with PGP 5.0.
- [T1] McCullough 1987 and 1988, abstracts: noninterference does not compose; hook-up security and restrictiveness do. Mantel 2002, abstract.
- [T1] Schell 2001, abstract and section 1: "strong, but it suffers unconscionable neglect"; verified protection peaked near the mid nineties.

## Incentives and pay

- [T1] Anderson 2001: incentive failures explain much insecurity; US vs British, Norwegian and Dutch bank burden of proof; "we'll ship it on Tuesday and get it right by version 3".
- [T2] Anderson and Moore 2006: liability and externalities, review in Science.
- [T1] BLS OEWS national estimates for 2025, API v1, fetched 2026-12-13 and frozen with SHA-256: information security analysts median $129,180 (2.53 times the all-occupation median of $50,980; 0.95 of software developers' $135,980); 90th percentile $199,850. The published data stop at the 90th percentile. Recomputed in `simulation/bounded/wages.py`.

## Physical coupling and free lunches

- [T1] Hoang et al. 2024, arXiv v1: drone lands on an energised line, passive gripper, split-core current transformer for holding force and charging, tests on an active outdoor three-phase line at low voltage, about 50 W at about 300 A. The IEEE version was not inspected.
- [T1] Levin 2026, Philosophies 11(5):161, sections 4.2 and 5.1: free lunches as competencies obtained without the expected cost of design or selection; the triangle and logic-gate examples. Existence and text verified before use.
- [T1] Landauer 1961 abstract; [T2] Bérut et al. 2012 (identity only): the physical floor on erasure, cited to separate the physicist's sense of "free".

## Information flow, composition and allocation

- [T1] Goguen and Meseguer 1982 (full text): noninterference. [T2] Smith 2009 (identity): quantitative information flow. [T1] Clarkson and Schneider 2010 (abstract): hyperproperties.
- [T1] Kawamoto et al. 2017 (full text): compositional bounds on leakage.
- [T1] Shamir 1979 and Dobkin et al. 1979 (abstracts): threshold secrecy; inference from sequences of answered queries.
- [T1] Angel, Kannan and Ratliff 2020 (full text): private resource allocators that hide the presence of other users. Closest prior work to the allocation and composition results; the transversal and pairing criteria were not found there or elsewhere in the inspected literature.
- [T1] Rassouli and Gündüz 2020 (abstract): total variation as a privacy measure, trade-offs by linear programming.
- [T2] Lovász and Plummer, Matching Theory (identity): König's theorem.
- [T1] Banga, Druschel and Mogul 1999 (full text): resource containers separate the charged principal from the protection domain.

## Recomputation of the seed

- [T1, this repository] `simulation/run_all.py`, recorded as run `checks`: ledger search over 34,152 states with five negative controls; accumulation at a/σ = 0.01 with independent, equicorrelated and AR(1) noise and a Monte Carlo check; 245 allocation linear programs; composition counts for six and eight machines by three methods. Every seed number that was recomputed matched; the differences of model and interpretation are listed in the paper's last section.
