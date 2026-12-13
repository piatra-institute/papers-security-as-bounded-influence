# Sources

The frozen bibliography is `references.yaml` (CSL). Bibliographic identity was taken from the registries with `curl` on 2026-12-13: Crossref (`https://api.crossref.org/works/<DOI>`) for every entry with a DOI, OpenLibrary and the publisher page for the matching-theory book, and the issuing agency's own pages for the government reports. `papers refs --verify` records the machine identity check separately. Support is a separate record: the table says what was actually read for each work, how deep, and what the paper rests on it. Depth follows the claims schema: fulltext (the passage relied on was read in a full copy), abstract (only the registry or publisher abstract), identity (only the bibliographic record). Retrieved copies were kept outside the repository.

## Inspected material and use

| ID | Material actually inspected | Depth and what the paper uses |
| --- | --- | --- |
| anderson1972 | NIST early-papers scan of ESD-TR-73-51, Volume II (`csrc.nist.gov`, file `ande72.pdf`), text extracted from the PDF | Fulltext of Volume II. The three conditions on the reference validation mechanism (section 3.4, page 17). Volume I was not read. |
| saltzer1975 | MIT HTML edition (`mit.edu/~Saltzer/publications/protection/`), all sections | Fulltext. The design principles, the remark that they "serve best as warnings", the confinement discussion in section II-C. |
| karger1974 | NIST early-papers scan of ESD-TR-74-193 Vol. II (`karg74.pdf`), OCR text | Fulltext with OCR errors. Abstract (not certifiably secure; a base for a certifiably secure system), trap-door insertion. |
| karger2002 | ACSAC 2002 paper (`acsac.org/2002/papers/classic-multics.pdf`) | Fulltext. Section 6.2: vendors ignore the demonstrated technologies; vendors' claim about the market; customers never offered the choice. |
| lampson1973 | Author-hosted reprint (Microsoft Research, `acrobat-24.pdf`) | Fulltext. The list of leak paths, including the bill and the time used, and the sentence on reducing the bill channel to zero. |
| tcsec1985 | NIST early-papers copy of DoD 5200.28-STD (`dod85.pdf`) | Fulltext. Part II section 8.0: the 100 bits per second, one bit per second and one bit in ten seconds figures. |
| karger1990 | Course-hosted scan of the 1990 paper (`karger90vmm.pdf`), poor OCR layer | Fulltext with OCR errors. Research effort not committed as a product; export controls on A1 systems; layered design and formal specification. |
| karger1991 | Registry abstract only; two hosted copies failed to download | Abstract. Cited only for the existence of the retrospective; no specific claim rests on it and it has no claim entry. |
| lipner2012 | Published article, author-hosted (`cs.ucr.edu/~trentj/papers/ieee-sp-vaxvmm.pdf`) | Fulltext. Cancellation in February 1990 for business reasons (page 26); field test by 1989, insufficient business case, demand for PCs, workstations, networking and graphical interfaces, GUI support needing significant research (page 33). |
| lipner2015 | Registry abstract | Abstract. Evaluation time-consuming and costly, features not valued by customers, vendor commitment waned, criteria supplanted by the Common Criteria. Nothing beyond the abstract is used. |
| schell2001 | ACSAC 2001 paper (`acsac.org/2001/papers/146.pdf`) | Fulltext. "strong, but it suffers unconscionable neglect"; verified protection peaked near the mid nineties. |
| rajunas1986 | Registry abstract | Abstract. A capability system with a very small amount of privileged code. The paper's statement that KeyKOS metered computation through a hierarchy of meters is not in the abstract and is made in prose without a claim entry (see below). |
| hardy1988 | Bibliographic record only | Identity. Cited for the confused-deputy argument (authority travels with the request), which is the paper's well-known thesis; no specific passage is relied on. |
| klein2009 | Conference PDF (`sigops.org`, `klein-sosp09.pdf`) | Fulltext. Machine-checked functional correctness of the seL4 kernel. |
| murray2013 | Author copy (`trustworthy.systems`, `6464.pdf`) | Fulltext. Assumptions of the information-flow proof (compiler, assembly, hardware, boot code) and timing channels outside its scope. |
| ge2019 | Author repository copy (`pure-oai.bham.ac.uk`, `Time_Protection.pdf`) | Fulltext. Time protection proposed as a missing operating-system abstraction. |
| kocher1996 | Bibliographic record only | Identity. Cited for the existence of timing attacks on cryptographic implementations; no passage relied on. |
| kocher2019 | Registry abstract | Abstract. Speculative execution with measurable side effects. |
| wang2022 | USENIX PDF (`sec22-wang-yingchen.pdf`) | Fulltext. Power side channels turned into remote timing attacks through frequency scaling. |
| vaneck1985 | Bibliographic record only | Identity. Cited for the existence of the display-emanation result named in its title. |
| whitten1999 | USENIX PDF (`whitten.pdf`) | Fulltext. 90 minutes to sign and encrypt with PGP 5.0; the majority unable to do so. |
| anderson2001 | Author PDF (`cl.cam.ac.uk/ftp/users/rja14/econ.pdf`) | Fulltext. Incentive argument, the bank burden-of-proof comparison (section 1), "ship it on Tuesday" (section 2). |
| anderson2006 | Author PDF (`econ_science.pdf`) | Fulltext. Cited only for extending the argument to liability and externalities. |
| bls2025 | BLS public API v1, OEWS national series, fetched by `simulation/fetch_bls.py` on 2026-12-13 | Data, frozen in `simulation/data/` with SHA-256 in `MANIFEST.json`. Year 2025 estimates; employment, annual mean, median and percentiles up to the 90th. The citation year is the release year recorded in references.yaml, the estimate year is 2025. |
| goguen1982 | Purdue-hosted PDF (`goguen_meseguer_82.pdf`) | Fulltext. Noninterference as the source of the distinction bound. |
| smith2009 | Bibliographic record only | Identity. Cited as a standard reference for quantitative information flow. |
| clarkson2010 | Registry abstract | Abstract. Hyperproperties as sets of trace properties expressing information-flow policies. |
| banga1999 | USENIX PDF (`banga.pdf`) | Fulltext. Resource containers separate the resource principal from the protection domain. |
| hoang2024 | arXiv version 1 (`arxiv.org/pdf/2403.06533v1`); the IEEE version of record was not accessible | Fulltext of the preprint. Passive gripper, split-core current transformer for holding force and charging, tests on an active outdoor three-phase line. Differences from the version of record, if any, are unchecked. |
| levin2026 | MDPI HTML full text (`mdpi.com/2409-9287/11/5/161`) | Fulltext. Section 5.1 (free lunches for engineers; triangle and logic-gate examples; "one gets more out than one put in"); section 4.2. Verified to exist before use, as the brief required. |
| landauer1961 | Registry abstract | Abstract. Minimal heat generation for logically irreversible functions. |
| berut2012 | Bibliographic record only | Identity. Cited for the experimental approach to the Landauer bound named in its title. |
| mccullough1987 | Registry abstract | Abstract. Hook-up security, composable by construction. |
| mccullough1988 | Registry abstract | Abstract. Noninterference-style properties do not compose; restrictiveness does. |
| mantel2002 | Registry abstract | Abstract. Compositionality results for possibilistic security properties. |
| kawamoto2017 | LMCS PDF (`lmcs.episciences.org/3860/pdf`) | Fulltext. Bounds on leakage of composed systems in quantitative information flow. |
| shamir1979 | Registry abstract | Abstract. Fewer than the threshold of shares reveal nothing; the threshold determines the secret. |
| dobkin1979 | Registry abstract | Abstract. Compromise by a series of individually answered queries. |
| angel2020 | IEEE PDF via the publisher (`ieeexplore.ieee.org`, `09152764.pdf`) | Fulltext. Private resource allocators that hide whether other users are present; the closest prior work to the allocation results. |
| rassouli2020 | Registry abstract | Abstract. Total variation as a privacy measure; the trade-off solved by a linear program. |
| lovasz2009 | Bibliographic record (AMS Chelsea reprint of the 1986 book) | Identity. Cited for König's theorem, a textbook result used in the proof of Proposition 2. |

## Items stated in prose without a claim entry

- KeyKOS metering. The sentence that KeyKOS "is known for metering computation through a hierarchy of meters" rests on general knowledge of the system, not on an inspected passage; the inspected Rajunas abstract supports only the small privileged code. No claim in `claims.yaml` binds it.
- The 1991 VAX retrospective (karger1991) and the Orange Book history (lipner2015) were not read in full. The first is cited for its existence; the second only for statements in its abstract.
- Identity-only works (hardy1988, kocher1996, vaneck1985, berut2012, smith2009, lovasz2009) are cited for what their titles and standard textbook accounts say; no source claim rests on them.

## Registry notes

- lipner2012: Crossref record 10.1109/MSP.2012.87 lists the authors in a different order (Zurko first) from the printed article, which names Lipner, Jaeger and Zurko in that order. Keeping the DOI made `papers refs --verify` report an identity mismatch, so the entry carries the printed author order and no DOI; the article is identified by journal, volume, issue and pages.
- mccullough1987: the registry title is "Specifications for Multi-Level Security and a Hook-Up"; the printed title may include the word "Property". The registry form is used.
- rajunas1986: the registry writes "Keykos" with a trademark sign; the reference uses "KeyKOS" as the system's own documents do.
- rassouli2020: published in IEEE Transactions on Information Forensics and Security, volume 15 (2020), although the online version appeared in 2019; the key follows the volume year.
- bls2025: a dataset without a DOI; identity is the BLS series identifiers recorded in `simulation/data/MANIFEST.json`.
- anderson2001, karger2002, mantel2002, mccullough1988, schell2001: the registry record lacks an issued year, so `papers refs --verify` reports NEEDS_REVIEW for the year; the year comes from the proceedings named in the record.
