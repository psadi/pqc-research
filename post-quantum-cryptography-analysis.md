# Post-Quantum Cryptography: Document Analysis

**Date:** 9 December 2026  
**Subject:** Is RSA broken? What did Anthropic and OpenAI actually find? What is the real quantum and AI threat to encryption, and what should organisations do now?

---

## Executive summary

**Has RSA been broken? No — not in any publicly verifiable sense as of 9 December 2026.**

No factored production RSA-2048 or RSA-4096 key, no peer-reviewed general break, and no working cryptographically relevant quantum computer has been published by any government, company, or academic group. What *has* happened in 2026 is more subtle and, in some ways, more important than a single headline break:

1. **Classical factoring records advanced.** RSA-896 (896 bits) was factored in September 2026 by classical GPU computing, with Claude helping to port existing software. The researcher explicitly said this does not affect deployed RSA-2048 keys.
2. **Theoretical quantum resource requirements keep falling.** Factoring RSA-2048 on paper now needs under 1 million noisy qubits under one set of assumptions (Gidney, 2025), and far fewer under exotic architectures that do not yet exist at scale. These are estimates, not demonstrations. The largest integer reliably factored with Shor's algorithm on digital quantum hardware remains 35.
3. **Frontier AI models are now doing real cryptanalysis.** In July 2026 Anthropic published AI-assisted attacks on a candidate post-quantum scheme (HAWK) and on a reduced-round version of AES. Neither affects production systems. In October–November 2026, Anthropic and OpenAI separately found undisclosed weaknesses in "some of the cryptography that protects the internet," reported them to the US government, and have so far refused to name the algorithms, parameters, or methods.
4. **Governments responded with urgency, not panic.** On 2 December 2026 the White House Office of the National Cyber Director (ONCD), NSA, and CISA stated that recent AI advances "do not present an immediate and widespread threat" but that migration to post-quantum cryptography must be accelerated. Nine major technology companies issued a supporting joint statement the same day.
5. **Anthropic then restricted its own users.** On 8 December 2026 Anthropic prohibited using Claude to develop new or improved methods to break widely used cryptography. This applies to all customers, including verified security researchers. It is a platform safeguard and usage-policy change — not, on the public evidence, a response to one specific "rogue harness" incident. The same day Anthropic separately published "Unhobbling agent harnesses," advising builders to remove stale instructions from harnesses; the conflation of those two 8 December posts in secondary summaries is the likely origin of the "stopping the harness adding instruction to break encryption" claim (Section 4.4).

**The actionable risk today is not a quantum computer decrypting your traffic tomorrow. It is three documented things:** (a) adversaries recording encrypted traffic now to decrypt later ("harvest now, decrypt later"), so long-lived secrets are already exposed to future decryption; (b) AI making classical cryptanalysis and vulnerability-finding cheaper and faster, which steadily erodes weak parameters (such as RSA-1024) and finds implementation bugs in cryptography libraries today; and (c) a long, unavoidable migration to post-quantum algorithms that standards bodies now require to be substantially complete between 2030 and 2035.

This document separates verified facts, preprints and projections, reported-but-unconfirmed claims, and debunked headlines throughout, because most of the confusion in December 2026 coverage came from mixing those four categories.

### Claim-by-claim verdict

| Claim in circulation | Verdict | Basis |
|---|---|---|
| "RSA-2048 has been broken by a quantum computer" | **Unsupported** | No factored modulus, no demonstration, no named-agency confirmation. Largest genuine Shor factoring on digital hardware: integers up to 35. |
| "RSA has been broken classically" | **False for deployed sizes; true for challenge records** | RSA-896 (896-bit challenge number) factored classically in Sep 2026. Authors state RSA-2048 is unaffected. RSA-1024-class numbers are now within reach of large GPU fleets. |
| "AI broke RSA-2048" | **Unsupported** | Claude assisted GPU software porting for RSA-896. No algorithmic breakthrough to RSA-2048 was claimed by the researcher. |
| "Anthropic found a weakness in elliptic-curve cryptography in October 2026; OpenAI reproduced it in November" | **Reported, not confirmed by the companies** | Reported by the New York Times via secondary coverage. Anthropic/OpenAI's own statement names no algorithm and withholds methods and timelines. |
| "Anthropic stopped a harness from instructing Claude to break encryption" | **Unfound as worded; likely a same-day conflation** | On 8 Dec 2026 Anthropic published two separate items: (1) a cryptanalysis ban on using Claude to develop new ways to break widely used cryptography, and (2) "Unhobbling agent harnesses," guidance to *remove* stale prescriptive instructions (e.g. "double-check your work") from agent harnesses because newer models no longer need them. A 9 Dec newsletter carried both stories together. No credible source describes Anthropic stopping a harness that was adding instructions to break encryption. Separately, Anthropic's own researchers *did* use harnesses and directive prompts to push Claude to attack HAWK and reduced-round AES in mid-2026, and published this openly. |
| "Encryption is broken now; rotate everything immediately" | **Overreaction** | US agencies explicitly assessed no "immediate and widespread threat." The correct response is accelerated, prioritised migration — inventory, hybrid key exchange for long-lived data, patch implementation flaws — not emergency replacement of RSA-2048. |
| "Post-quantum standards are ready" | **True** | NIST FIPS 203 (ML-KEM), 204 (ML-DSA), and 205 (SLH-DSA) were finalised 13 August 2024, with HQC selected in March 2025 as an additional key-encapsulation mechanism. |
| "A quantum computer will break RSA soon" | **Unknown date; risk window shrinking** | Resource estimates fall every few years; hardware logical-qubit counts remain orders of magnitude below requirements. No credible forecast gives a date. Treat as a planning horizon of years, not a countdown. |

---

## 1. Why post-quantum cryptography exists

### 1.1 Two different quantum threats

Public-key cryptography protects key exchange and digital signatures for most internet security: TLS, VPNs, SSH, code signing, certificate authorities, cryptocurrency wallets, and secure messaging all depend on it.

- **Shor's algorithm (1994)** factors integers and solves discrete logarithms in polynomial time *on a sufficiently large fault-tolerant quantum computer*. That breaks RSA, Diffie–Hellman, DSA, ECDH, ECDSA, and EdDSA — essentially all widely deployed public-key systems. It does not break AES, SHA-2, or SHA-3 in the same way.
- **Grover's algorithm** gives only a quadratic speedup for unstructured search. AES-128 would fall to roughly 128→64-bit effective security, AES-256 to roughly 256→128-bit. Because each Grover iteration is a full reversible AES circuit and the algorithm parallelises poorly, peer-reviewed resource estimates (Grassl et al.) put AES-256 key search at roughly 2^151 T-gates even before error-correction overheads. **Symmetric cryptography is not broken by quantum computing.** The standard mitigation — prefer AES-256 and 256-bit-or-larger hashes where long-term quantum margin matters — is sufficient, and NIST does not require replacing AES or SHA-2/SHA-3 for quantum reasons.

The quantum threat is therefore specific: **public-key key establishment and signatures today will be forgeable/decryptable by a future quantum computer.** Everything else is a key-size adjustment.

### 1.2 Harvest now, decrypt later, and Mosca's inequality

An adversary who records encrypted traffic today can store it cheaply and decrypt it when a cryptographically relevant quantum computer (CRQC) exists. Confidentiality therefore expires for any recorded ciphertext whose protection depends on RSA/ECC key exchange — regardless of when the quantum machine arrives.

Michele Mosca's inequality frames the planning problem:

> If **X** (how long the data must stay secret) **+ Y** (how long migration takes) **> Z** (time until a CRQC exists), you have a problem *now*, even though the break is in the future.

For state secrets, health and genomic data, long-lived trade secrets, and cloned credentials with long lifetimes, X is often 10–30 years. Y for large organisations — inventory, vendor coordination, HSM and PKI replacement, protocol changes — is realistically 3–7 years. That arithmetic, not any single breakthrough, is why governments set 2030–2035 deadlines (Section 5).

CISA states the position plainly: "Although quantum computing technology capable of breaking modern public-key encryption does not yet exist, government agencies and critical infrastructure entities … must begin preparing now." NSA's December 2026 advisory similarly warns that adversaries are already collecting encrypted information for later decryption. Documented telecommunications intrusions (notably China's Salt Typhoon campaign against US carriers) demonstrate the *access* needed for large-scale collection; whether any specific campaign was quantum-motivated harvesting, as opposed to conventional espionage that incidentally creates harvest-now-decrypt-later exposure, is inference rather than proven fact. The risk does not depend on proving motive: any bulk collection of RSA/ECC-protected traffic creates the exposure.

### 1.3 What post-quantum cryptography is

Post-quantum cryptography (PQC) means classical algorithms believed resistant to both classical and quantum attacks — *not* quantum key distribution, which NSA does not recommend for national security systems until its limitations are overcome. The NIST-standardised families are:

| Family | Standard | Role | Assumption |
|---|---|---|---|
| Module lattices | FIPS 203 ML-KEM; FIPS 204 ML-DSA | Key establishment; signatures | Module learning-with-errors / module-SIS |
| Hash-based | FIPS 205 SLH-DSA | Signatures | Security of SHA-2/SHAKE only |
| Code-based | HQC (selected 11 Mar 2025, IR 8545; planned FIPS 207, draft pending) | Key establishment (backup diversity) | Syndrome decoding |
| Lattice (compact signatures) | FN-DSA/Falcon (selected 2022; planned FIPS 206, in development — **no initial public draft published as of 9 Dec 2026**) | Signatures | NTRU lattice / GPV |

**Procurement warning on FIPS 206/207:** neither had been published even as an initial public draft on NIST's lists by early December 2026, despite repeated "soon" signals through 2025. FN-DSA underwent a substantive redesign proposal in September 2026 (a single fixed-point signing procedure, replacing floating-point arithmetic); HQC's original plan (draft in about a year from March 2025, final in 2027) has already slipped past the draft milestone. Falcon submission sizes (Falcon-512: 897-byte public key, 666-byte padded signature; Falcon-1024: 1,793 / 1,280 bytes) and HQC v5.1 sizes are pre-standard and may change in encoding or arithmetic. Do not procure or hard-code against them as finished standards. NIST's operative instruction remains: there is no need to wait for future standards — start using FIPS 203/204/205. A related trap: draft SP 800-230 proposes six limited-use SLH-DSA parameter sets (capped at 2^24 signatures per key) for signing use cases; it is an initial public draft (13 Apr 2026), explicitly not approved for general-purpose use, and must not be deployed as if it were FIPS 205.

The diversity matters. SIKE, an isogeny-based NIST candidate, was completely broken in 2022 by a *classical* attack running in about an hour on a laptop — a reminder that candidate algorithms can fail classically, and that standardisation with public scrutiny, plus retaining algorithm diversity, is protective. Lattice assumptions are currently the most scrutinised; hash-based SLH-DSA rests on the narrowest assumptions at the cost of very large signatures.

---

## 2. The standards and their real costs

NIST finalised FIPS 203, 204, and 205 on 13 August 2024 after an eight-year public process. These are production standards, not candidates. The engineering cost is size: PQC keys, ciphertexts, and signatures are roughly 4–100× larger than the elliptic-curve equivalents they replace.

### ML-KEM (FIPS 203) — key establishment

| Parameter set | NIST category | Public key | Ciphertext |
|---|---|---|---|
| ML-KEM-512 | 1 (≈AES-128) | 800 B | 768 B |
| ML-KEM-768 | 3 (≈AES-192) | 1,184 B | 1,088 B |
| ML-KEM-1024 | 5 (≈AES-256) | 1,568 B | 1,568 B |

For comparison, an X25519 key share is 32 bytes. NIST IR 8547 (final, October 2026) recommends **ML-KEM-768 as the default parameter set**: "a large security margin at a reasonable performance cost." CNSA 2.0 profiles for national security systems specify ML-KEM-1024 for the highest assurance.

### ML-DSA (FIPS 204) — signatures

| Parameter set | NIST category | Public key | Signature |
|---|---|---|---|
| ML-DSA-44 | 2 | 1,312 B | 2,420 B |
| ML-DSA-65 | 3 | 1,952 B | 3,309 B |
| ML-DSA-87 | 5 | 2,592 B | 4,627 B |

An Ed25519 signature is 64 bytes; an RSA-2048 signature is 256 bytes. ML-DSA-65 is therefore roughly 8× the key and 13× the signature of RSA-2048. In TLS certificate chains, every handshake carries this multiplication.

### SLH-DSA (FIPS 205) — hash-based signatures

| Parameter set | NIST category | Public key | Signature |
|---|---|---|---|
| 128s | 1 | 32 B | 7,856 B |
| 128f | 1 | 32 B | 17,088 B |
| 192s | 3 | 48 B | 16,224 B |
| 256s | 5 | 64 B | 29,792 B |
| 256f | 5 | 64 B | 49,856 B |

Tiny keys, enormous signatures, slower signing. SLH-DSA's niche is where signature size barely matters but assumption-minimality does: firmware signing, root-of-trust anchors, and long-lived signed artifacts. It is not a general TLS signature.

### Migration-relevant consequences

- **Hybrid key establishment is the interim norm for civilian/internet use — but authorities diverge, and the divergence is binding.** Combining X25519/P-256 with ML-KEM (now standardised for TLS 1.3 in IETF RFC 10024, Aug 2026: X25519MLKEM768, SecP256r1MLKEM768, SecP384r1MLKEM1024) protects against both a future quantum break of the classical half and any unforeseen break of ML-KEM. UK NCSC, Germany's BSI, France's ANSSI, and the EU roadmap all recommend hybrid as the interim form; NIST IR 8547 accommodates hybrids in FIPS 140 validation (at least one approved component) but describes them as typically temporary measures leading to a second transition to post-quantum-only. NSA takes the opposite position for National Security Systems: it does **not** require hybrid certified products, only NSA-identified hybrids count toward CNSA 2.0, and the ubiquitous browser hybrid X25519MLKEM768 is *not* a CNSA 2.0 configuration (it uses ML-KEM-768, not -1024). A design compliant in one regime may be non-compliant in the other; document the regime per system. Separately, NIST SP 800-227 (final Sep 2025) warns that a naive combiner that merely hashes the two shared secrets does not in general preserve IND-CCA security — bind ciphertexts, keys, and domain separation, and plan for downgrade attacks.
- **Signatures migrate more slowly than key exchange.** Re-issuing certificate hierarchies, hardware credentials (smart cards, TPMs), HSMs, and firmware-signing pipelines is the long pole. NIST names LMS/XMSS (SP 800-208) alongside SLH-DSA for firmware signing.
- **Middleboxes, fragmentation, and stored-key sizes** are practical deployment issues: multi-kilobyte handshakes can trigger TLS fragmentation, TCP issues, and database column overflows. These are solvable engineering problems, but they are why migration takes years.

---

## 3. Has RSA been broken? The evidence

### 3.1 What "breaking RSA-2048" would require

Shor's algorithm needs a fault-tolerant machine: roughly a thousand-plus logical qubits (each itself many physical qubits plus error-correction overhead), billions of fault-tolerant gates, and error rates low enough to sustain them.

| Estimate | Physical qubits | Runtime | Status |
|---|---|---|---|
| Gidney & Ekerå 2019 (peer-reviewed, *Quantum* 2021) | ~20 million noisy qubits | ~8 hours | Established baseline; 0.1% gate error, 1 µs cycle assumptions |
| Gidney, May 2025 (arXiv:2505.15917) | **Under 1 million** noisy qubits | **Under one week** | Preprint; same hardware assumptions, better algorithms (approximate residue arithmetic, yoked surface codes, magic-state cultivation); trades 20× fewer qubits for longer runtime |
| Iceberg Quantum "Pinnacle," Feb 2026 | Under 100,000 | ~1 month (reported) | Company/architectural estimate using quantum LDPC codes |
| Oratomic/Cain et al., Mar 2026 | ~10,000 minimum; ~102,000 for fast RSA-2048 | ~97 days at 102,000 neutral atoms; years at minimum size | Preprint; neutral atoms, ~1 ms cycles (1,000× slower per cycle) |
| Alice & Bob, Oct 2026 | 22,593 cat qubits | 3.14 days | Preprint; assumes near-zero bit-flip errors from cat-qubit physics |

These numbers are **not like-for-like and none is a demonstration**. They answer: "*If* hardware reaches these error rates at this scale, *then* the machine needed is this size." The recurring headline error of 2024–2026 was reporting a smaller conditional estimate as a break.

### 3.2 Where quantum hardware actually is

- **Google Willow (Dec 2024, *Nature* 2025):** 105 physical qubits. The genuine milestone was quantum error correction *below threshold*: a distance-7 surface code (101 physical qubits for one logical qubit) whose logical error rate improved as the code grew. One logical qubit is not a factoring machine.
- **Quantinuum Helios (Nov 2025):** 98 trapped-ion physical qubits with excellent fidelities; company-reported figures up to 48 error-corrected logical qubits under one encoding, with definitional caveats between "logical," "error-corrected," and "error-detected" counts.
- **IBM:** roadmaps target Starling in 2029 (200 logical qubits, 100 million gates) and Blue Jay in 2033 (2,000 logical qubits). Note that 200 logical qubits is still well below the roughly 1,400 logical qubits in Gidney's 2025 RSA-2048 design — even IBM's own 2029 target would not factor RSA-2048 on that estimate.
- **PsiQuantum, IonQ:** million-qubit and logical-qubit figures are funded targets and marketing metrics ("algorithmic qubits" are not physical or logical qubits), not delivered fault-tolerant systems.

Demonstrated logical qubits remain in the single digits to low tens (architecture-dependent), versus the thousand-plus needed. Vendor roadmaps uniformly place cryptographically relevant machines no earlier than roughly 2029–2033, and all such dates are targets.

**Genuine quantum factoring to date:**

- On digital quantum hardware with Shor's algorithm: integers up to **35** only (Willsch et al. survey, 2025), and even the canonical 15/21/35 circuits were compiled with prior knowledge of the answers.
- On quantum annealers: hybrid classical–quantum methods reached roughly 90-bit integers by 2025, with scaling still exponential. These are academic benchmarks, orders of magnitude from real keys.

### 3.3 Classical records: RSA-896 is real, and it does not break RSA-2048

Classical factoring records are verifiable by multiplication and need no quantum hardware:

- **RSA-250 (829 bits)**, February 2020: roughly 2,700 CPU core-years.
- **RSA-260 (862 bits)**, 3 September 2026: Eric Lu factored it with a GPU-ported CADO-NFS built with an AI coding agent, about 13.5 GPU-years. He stated there were "essentially no algorithmic advancements" and RSA-2048 is "not meaningfully affected."
- **RSA-896 (896 bits)**, 19 September 2026: Stephen Weis used Claude to port CADO-NFS to GPUs, running up to 2,048 GPUs for 10 days in otherwise idle capacity (about 30 GPU-years, 177,929 GPU-hours). His own assessment: the work "did not meaningfully improve the runtime of the General Number Field Sieve" and "does not impact the security of deployed RSA-2048 keys," but it does demonstrate that **RSA-1024-class keys are vulnerable to actors with data-centre-scale GPU fleets**.

Two clarifications prevent most misreadings. First, these are RSA *Factoring Challenge numbers* — public semiprimes with no production traffic — not compromised production keys. Second, the GNFS cost curve is brutally steep: RSA-2048 is not "a bit harder" than RSA-896, it is many orders of magnitude harder. The correct conclusion from RSA-896 is "retire RSA-1024 and anything near it, if you have not already," not "RSA-2048 is falling."

### 3.4 Debunked or overstated "RSA broken" claims

A pattern repeats: a method that factors small or specially structured numbers is extrapolated, without its caveats, to RSA-2048.

- **Schnorr lattice factoring (2021):** claimed to "destroy RSA" with small lattices. Withdrawn; independent implementation by Leo Ducas found zero usable relations in 1,000 trials at the claimed settings.
- **Yan et al., "372 qubits to break RSA-2048" (Dec 2022):** factored integers up to 48 bits using 10 superconducting qubits plus classical lattice reduction, and estimated a 372-qubit circuit might "challenge" RSA-2048. The authors caveated that the quantum speedup was unclear. Scott Aaronson's rebuttal ("No. Just No.") and a formal comment showing failure at 80 bits even with a perfect quantum optimiser settled the matter. The 372-qubit figure counts circuit width for one subroutine; it never established total cost or speedup.
- **Wang Chao et al., "factorization of RSA-2048 integer by D-Wave" (2024/25):** factored 2048-bit integers from a special class whose prime factors differ in only two bit positions — trivially factorable classically. The paper itself states RSA "remains secure against commonly known general attack methods."
- **JVG algorithm (Mar 2026):** a non-peer-reviewed manuscript claiming under 5,000 qubits and 11 hours, tested only on integers under 17 bits, excluding the exponential cost of preparing the input state and conflating logical with physical qubits.
- **November 2026 social-media rumours:** remarks by Scott Aaronson (explicitly "much, much less confident" about the nature of rumoured AI-lab findings, and certain only that they fell "well short of Factoring in P") amplified into "AI broke RSA." *Nature*'s explainer concluded there was "no indication as of 1 December that RSA encryption had been broken."

### 3.5 Grover and symmetric cryptography

For completeness: Grover does not break AES-256 or SHA-256 in any practical resource model (Section 1.1). Organisations do not need to replace symmetric algorithms for quantum reasons; preferring AES-256 and larger hashes for long-lived secrets is cheap insurance, not emergency remediation.

---

## 4. December 2026: what Anthropic and OpenAI actually found and did

This is the genuinely new development, and it is also where reporting has been least precise. The sequence below distinguishes primary statements from reported claims.

### 4.1 The public research record (July 2026)

On 28 July 2026 Anthropic published "Discovering cryptographic weaknesses with Claude," reporting two AI-assisted cryptanalytic results obtained with an unreleased model (Claude Mythos Preview):

1. **HAWK (a NIST additional-signatures candidate, not deployed anywhere):** Claude found a non-trivial automorphism in HAWK's lattice, halving its effective key size (for the smallest parameter set, expected attack cost fell from about 2^64 to 2^38). The attack remains exponential, is specific to HAWK, and does not affect ML-DSA, SLH-DSA, or lattice cryptography generally. Finding it took about 60 hours of mostly autonomous agent work and roughly $100,000 in API cost. On 29 July 2026 NIST recorded that the HAWK team withdrew HAWK from the additional-signatures process following Anthropic's announcement — leaving eight of the nine Round 3 candidates announced in May 2026 (FAEST, MAYO, MQOM, QR-UOV, SDitH, SNOVA, SQIsign, UOV) in a roughly two-year evaluation. This is the standards process working as designed: a candidate was weakened before deployment, publicly, and removed.
2. **Reduced-round AES:** Claude improved the best attack on AES-128 reduced from 10 rounds to 7, by a factor of 200–800×, under an impractical chosen-plaintext model requiring about 2^105 plaintexts and costing hundreds of millions of dollars to implement. Full AES was not broken. Similar limited improvements were reported against reduced-round LEA (13 of 24 rounds) and Serpent (6 of 32), and sub-10× gains against Salsa20, Poseidon, and SHA-1.

**The "harness" detail — because the user's question mentions it.** Anthropic's researchers did not merely ask a chatbot questions. They built **agent scaffolds/harnesses** (built on Claude Code, sandboxed, with Python/Sage tools and multi-agent workers) and gave Claude directive prompts. Anthropic published the real prompts, including: an instruction that models "tend to think it is impossible to solve so they don't try… they need a good amount of prompting," after which Claude **rewrote its own agent harness** to search for novel ideas; and follow-up prompts insisting on 7-round AES and "proper research to find genuinely hard findings" rather than low-hanging fruit. Over three days Claude produced several hundred million tokens before finding the AES idea, and about a billion output tokens in total; human researchers then spent weeks learning enough cryptography to validate the result. Validation, not discovery, was the human bottleneck.

So the historical record is: *harness instructions telling Claude to break (candidate/reduced) cryptography are exactly how Anthropic produced its published July results.* That context matters for interpreting December.

Anthropic also reported (May 2026, Project Glasswing) that Mythos Preview autonomously found **implementation** vulnerabilities in major cryptography libraries — including a critical wolfSSL certificate-forgery flaw (CVE-2026-5194) and an OpenSSL flaw (CVE-2026-45445). These are classical software bugs in how algorithms were *coded*, of the kind AI now finds at scale and humans must triage. They are a present-day risk of a different kind from algorithmic breaks.

Shortly before the December statements, on 30 November 2026, Anthropic published four lattice-cryptography papers including a quasi-polynomial *quantum* algorithm for certain structured Module-LWE/Ring-LWE problems underlying ML-KEM/ML-DSA. The Cryptography Incident Review Group and Anthropic assessed it as impractical at standard parameters — the required scale was described as "galactic," with even 2^1000 quantum operations far below the cost for the smallest parameter sets — and recommended continuing PQC migration. Anthropic and OpenAI later stated explicitly that the December weaknesses are **unrelated** to these lattice papers.

### 4.2 The undisclosed October–November findings

According to New York Times reporting (7 December 2026), relayed by TechCrunch and others, Anthropic's models found a weakness in **elliptic-curve cryptography** in October 2026, OpenAI largely reproduced it in November, and the NSA asked both laboratories to limit further work. These specifics — algorithm family, months, and the NSA request — come from the Times' sources, **not** from Anthropic or OpenAI, whose joint statement deliberately names no algorithm.

What Anthropic and OpenAI stated themselves (5 December 2026):

- While testing unreleased models, researchers at both companies "separately found weaknesses in some of the cryptography that protects the internet. The weaknesses are in the underlying mathematics and have always existed."
- "These findings do not affect NIST's post-quantum standards and they aren't an immediate threat to the public."
- They promptly reported the weaknesses to the US government and consulted on disclosure.
- They have "restricted access to these findings, tightened security around our most capable models, and are not publishing our methods or exact discovery timelines."
- Both companies are bringing migration of their own systems forward from several years out to the **first half of 2027**, with critical systems earlier.

What is *not* established by any primary source: the algorithm, the parameter sizes affected, the attack cost, whether it is classical or quantum-assisted, whether a full key recovery is possible, or whether it concerns RSA at all. Cloudflare CEO Matthew Prince's social-media posts — "assume anything that uses RSA or Elliptic Curve cryptography is affected," and a since-deleted "there are things worse than that" in reply to an RSA-2048 question — are speculation by an executive under no obligation of proof, and they appear to have triggered a sharp crypto-market sell-off (Bitcoin fell roughly 11–14% on 3–4 December, to two-year lows) without any disclosed technical fact changing. Skeptical expert commentary at the time characterised the episode as uncertainty stacked on uncertainty. The honest summary is: **something was privately found and reported; its severity is officially assessed as not an immediate widespread threat; everything beyond that is currently inference.**

### 4.3 The government and industry response (2–3 December 2026)

- **2 December — ONCD/NSA/CISA joint statement (CISA press release):** frontier AI models have solved complex mathematical problems with implications for cryptographic systems; US companies have disclosed discoveries affecting "some cryptography currently in use"; the government's assessment is that recent advances "do not present an immediate and widespread threat to that cryptography" — but industry and government must "expeditiously upgrade" digital infrastructure. The statement references Executive Order 14412 (June 2026), which had already accelerated PQC migration.
- **2 December — NSA advisory "Immediate Actions to Push Toward Post-Quantum" (PP-26-4956):** National Security Systems owners, operators, and vendors were urged to immediately accelerate CNSA 2.0 adoption, prioritise inventory of quantum-vulnerable cryptography, and treat harvest-now-decrypt-later collection as an existing exposure.
- **2/3 December — nine-company joint statement** (Amazon, Anthropic, Apple, Cloudflare, Google, Meta, Microsoft, OpenAI, Oracle): strong support for the government's guidance, work to accelerate transition across the internet.
- **5 December — Anthropic/OpenAI joint statement** (Section 4.2).

Notably, UK NCSC and Australian ACSC assessments reported at the time likewise judged near-term practical impact on deployed systems limited, while endorsing accelerated migration for harvest-now-decrypt-later reasons.

### 4.4 Anthropic's 8 December 2026 restriction — what it is and is not

Anthropic's changelog entry "Updates to our Usage Policy and cyber safeguards for cryptanalysis" (8 December 2026) states:

- The Usage Policy now prohibits using Claude "to develop novel or improved methods to break widely used cryptography, or to solve the mathematical problems its security relies on."
- Safeguards are live on Claude Opus 5.5, Fable 5.2, and Mythos 5.2, expected to affect under 0.006% of Opus sessions, and apply to **all customers, including the Cyber Verification Program** for vetted security professionals. Blocked requests will appear under a "cryptanalysis" category.
- Covered research includes attacks on today's standard algorithms, their post-quantum replacements, and secure-communication protocol design.
- **Not intended to be blocked:** adding encryption to an application, developing non-cryptographic quantum algorithms, finding bugs in cryptography code, fixing outdated cipher suites or weak random seeds, or updating code to best practices.
- **Acknowledged false positives:** the safeguards may block some non-violative work, including designing new cryptography and overlapping mathematics such as number theory, and Anthropic says it will refine them.

**Interpretation relative to the "harness" claim.** Four distinct things are easily conflated, and the fourth is the most likely origin of the garbled phrase:

1. *Anthropic's own July research harnesses*, whose prompts instructed Claude to find novel attacks on HAWK and reduced-round AES. These were internal, deliberate, sandboxed, and subsequently published — including the prompts. Nothing in the December announcement retracts or apologises for that research; the July post explicitly frames adversarial cryptanalysis as how standards earn trust.
2. *The December policy*, which blocks external users (including vetted professionals) from using Claude for cryptanalysis of widely used cryptography. Its stated rationale is the accelerating mathematical capability of frontier models and the October–November findings, not a disclosed incident involving any particular user's harness or prompt injection. The Usage Policy text effective 8 December 2026 ("Do Not Develop Cryptographic Attacks") prohibits novel/improved methods to break widely used cryptography and novel/improved techniques for solving its underlying mathematical problems, while expressly *not* prohibiting learning, teaching, or explaining published work, using or implementing cryptography, designing new schemes, or unrelated mathematics — provided none is used for the prohibited purposes. Anthropic acknowledges the real-time classifier is drawn broader than this policy line and may block some allowed new-cryptography design and adjacent number-theory work anyway; "policy allows" does not guarantee "request will pass." The ban is also narrower than "no decryption help": it targets developing attacks and solving the underlying problems, not implementing encryption, fixing implementation bugs, replacing weak settings, or (per the policy text) learning from published work; unauthorised access remains separately prohibited under the computer-compromise rules, and ordinary security research on systems you own or are authorised to test remains allowed, with the Cyber Verification Program adjusting cyber safeguards — but never the cryptanalysis safeguards, which apply in every tier.
3. *A hypothetical rogue-harness incident* in which a third party instructed an agent harness to break production encryption. No primary source — Anthropic's changelog, its joint statement, or wire coverage (Reuters, TechCrunch, The Verge, AFP) — describes such an incident. If it occurred, it has not been publicly evidenced; the documented change is a blanket platform policy. (As a matter of policy mechanics, a harness-delivered request for prohibited cryptanalysis would be blocked by the December safeguards regardless of wrapper, and deliberately instructing a model to bypass guardrails is separately prohibited; but that is inference from policy text, not a reported incident.)
4. *Anthropic's same-day harness guidance.* Also on 8 December 2026, Anthropic published "Unhobbling agent harnesses," recommending that harness builders remove "verification ritual" instructions such as "double-check your work," redundant per-step reviewers, scripted reasoning scaffolds, and emphatic boosters ("IMPORTANT/MUST/CRITICAL"), because models from the Opus 5 generation increasingly verify and delegate without being told — citing, for example, a re-lookup ritual that raised support-desk cost about 23% with no performance gain. That post contains no instruction to break encryption and no accusation that harnesses were adding break-encryption instructions. A 9 December 2026 newsletter opened with the cryptanalysis ban as its lead story and later carried the harness story in the same issue, which is the most plausible mechanism by which "Anthropic + harness + removing instructions + break encryption" fused into the claim examined here. Treat any stronger version ("Claude Code's harness was caught instructing Claude to break ECC and Anthropic intervened") as unverified unless a primary Anthropic or security-advisory source is produced.

The policy is also genuinely contestable, and Anthropic concedes the trade-off: cryptographers quoted in coverage (including Turing Award winner Shafi Goldwasser, cited by Anthropic itself) argue that slowing legitimate defensive research does not slow adversaries, who will make the same discoveries privately. The restriction protects against one misuse channel — a frontier lab's own models being used at scale to develop attacks — at the cost of friction for legitimate researchers and for mathematics that merely overlaps cryptanalysis. Both effects are real; neither implies that encryption has been broken.

---

## 5. Deadlines: what migration is now required, and by when

The December statements accelerated political attention, but the legal/standards machinery predates them:

- **NIST IR 8547 (final, 27 October 2026).** Every approved quantum-vulnerable public-key algorithm — RSA signatures and key establishment, ECDSA, EdDSA, finite-field and elliptic-curve Diffie–Hellman/MQV — at *any* approved key size, is **deprecated after 2030** and **disallowed under NIST standards after 2035**. The 2024 draft would have deprecated only 112-bit parameter sets after 2030, leaving RSA-3072/P-256 nominally acceptable until 2035; the final removes that distinction. "Deprecated" means usable only with documented risk acceptance; for federal high-value/high-impact systems, earlier hard deadlines apply regardless.
- **Executive Order 14412 (22 June 2026) and OMB M-26-15.** Federal high-value assets and high-impact systems must use PQC for **key establishment by 31 December 2030** and for **digital signatures by 31 December 2031**. A FAR rule requiring covered contractors to comply with PQC FIPS by end-2030 was expected in proposed form around December 2026; CISA cryptographic bill of materials (CBOM) minimum elements were due around March 2027. Through procurement, these become vendor obligations well beyond government itself.
- **NSA CNSA 2.0 (National Security Systems; binding CNSSP 15 dates, per NSA FAQ v2.2, Oct 2026):** by **1 January 2027** CNSA 2.0 algorithms are required in all new NSS acquisitions; by **31 December 2030** all NSS equipment and services that cannot support CNSA 2.0 must be phased out unless excepted; by **31 December 2031** CNSA 2.0 use is mandated to achieve full quantum resistance — well ahead of the 2035 NSM-10 goal. CNSA 2.0 for general NSS use is deliberately narrower than NIST approval: **ML-KEM-1024 and ML-DSA-87 only** (category 5), AES-256, SHA-384/512, and LMS/XMSS for software/firmware signing. SLH-DSA is "not approved for any use in NSS"; HSS/XMSS multi-tree and HashML-DSA are not allowed at present; NSA does not anticipate adding FN-DSA. ML-KEM-512/768 and ML-DSA-44/65 can be fully NIST-conformant yet NSS-non-compliant — "CNSA 2.0 compliant" without parameter sets and validated modules is meaningless. Beware superseded guidance: NSA's September 2022 per-category timetable (several "exclusively by 2033" dates) is no longer reprinted and is superseded in presentation by CNSSP 15; plans still quoting 2033 as the binding NSS deadline are out of date.
- **UK / EU / Germany / France (converging on the same endpoints by different legal force):** UK NCSC — discovery and initial plan by 2028, highest-priority migration by 2031, complete migration by 2035 (reaffirmed unchanged 1–2 Dec 2026, with highest-priority actions by 1 Jan 2031). EU coordinated roadmap — high-risk transition complete by end-2030 (quantum-vulnerable public-key mechanisms not to be used stand-alone thereafter), medium-risk by end-2035; a recommendation whose force arrives via NIS2/CRA/DORA duties and national transposition, not directly. Germany's BSI follows the EU dates and adds algorithm-level cutoffs (sole classical key agreement recommended only to end-2031, end-2030 for very-high-protection uses; classical signatures to end-2035). France's ANSSI recommends migrating all sensitive systems to (hybrid) PQC by end-2030, with quantum requirements entering product qualification in 2027/2028. Australia's ASD similarly recommends ceasing traditional asymmetric cryptography by end-2030. The legal force differs (binding for NSS and US federal high-impact systems; guidance hardened by sector regulation elsewhere) — do not flatten "2030/2035" into a single universal deadline, and check the FAR contractor rule and CISA CBOM guidance in the Federal Register before asserting contractor obligations.
- **Anthropic and OpenAI** committed to complete migration of their own systems in the first half of 2027 (critical systems earlier) — a meaningful signal because these firms operate large-scale TLS, signing, and internal PKI estates.
- **December 2026 flux (flag, do not over-read):** on 3 December 2026 NIST stated it "remains confident in the security of our post-quantum cryptography standards" but "will soon release a revised and more aggressive deprecation timeline" — no new dates had been published as of 9 December. NCSC on 1 December said its advice "remains unchanged." Treat any claim that deprecation dates have already moved, or that ML-KEM/ML-DSA are broken in practice, as uncertain/contested: NIST has signalled tightening, but has not published it.
- **Crypto-agility is now a requirement, not advice.** NIST CSWP 39-upd1 (final, 29 Jun 2026) defines crypto-agility as the capabilities needed to replace and adapt algorithms across protocols, applications, software, hardware, and firmware while preserving security and operations. OMB M-26-15 requires US federal systems to be cryptographically agile in Phases 3–4 (key establishment by 2030, signatures by 2031); NCSC, BSI *Kryptoagilität*, and ANSSI impose equivalent expectations. Minimum viable agility: a maintained cryptographic inventory/CBOM (algorithm, parameter set, library/module, owner, data lifetime); no hard-coded algorithms or key/signature sizes; configuration-driven selection with downgrade protection; updatable validated libraries and HSMs; PQ-ready roots of trust at manufacture (the hardest element to retrofit); dual-stack PKI with measured deprecation criteria — including testing that deployments have not silently fallen back to classical-only cryptography.

Two cautions. First, these dates are **governance deadlines driven by lead times and harvest-now-decrypt-later exposure, not predictions that RSA falls in 2030**. Second, "PQC-capable" products are not automatically PQC-*enabled* deployments; buyers should demand evidence of enabled/default hybrid configurations, a current cryptographic inventory/CBOM, and dated vendor commitments — the questions CISA and NSA now publish for exactly this purpose.

---

## 6. Recent attacks and the real present-day risk picture

**Documented:**

- **No quantum decryption incident exists in the public record.** No production RSA/ECC-protected traffic has been shown decrypted by a quantum computer, because no machine capable of it exists.
- **Bulk collection capability is real; a proven quantum-harvesting operation is not in the public record.** China's Salt Typhoon campaign is verified as a major PRC-linked compromise of telecommunications backbone/provider-edge infrastructure for persistent espionage access (CISA/NSA/FBI joint advisory AA25-239A, Aug 2025) — exactly the interception substrate a harvest-now-decrypt-later strategy would need. But, as the Cloud Security Alliance's May 2026 assessment puts it, Salt Typhoon "has not been publicly confirmed as an HNDL operation": the advisories describe espionage and persistent access, not a confirmed plan to store ciphertext for a future quantum computer. Volt Typhoon should not be cited as harvesting at all: the February 2024 advisory (AA24-038A) assesses pre-positioning on US critical-infrastructure networks to enable disruption in a conflict, with targeting inconsistent with traditional intelligence collection. The correct formulation is: agencies assess that adversaries collect encrypted data for future exploitation (NSA's December 2026 advisory states adversaries "are already collecting encrypted information to decrypt once the capabilities become available"), and verified intrusions demonstrate the access to do so at scale — but no public document names a harvested archive, a victim set, or a later quantum decryption. Any bulk collection of RSA/ECC-protected traffic creates the exposure regardless of proven motive.
- **Classical breaks of *candidate* PQC schemes are real and instructive.** SIKE (2022, classical, about an hour) and the HAWK weakening (2026, AI-assisted, candidate only) show why deployed trust requires standardisation scrutiny. Neither touched production systems.
- **Implementation and protocol flaws are the present-day frontier — and they are documented, named, and patched.** AI-assisted discovery (Anthropic's Glasswing programme reported thousands of high/critical flaws across critical open-source software in 2026, including certificate-forgery in wolfSSL) means cryptography *libraries* are being attacked faster than humans can triage. The recent public record is overwhelmingly downgradeable negotiation, verification mistakes, predictable randomness, and weak key generation — not breaks of RSA/ECC mathematics:
  - *Terrapin* (CVE-2023-48795): SSH prefix-truncation downgrade against ChaCha20-Poly1305 and CBC Encrypt-then-MAC modes; an integrity/downgrade flaw requiring an active man-in-the-middle, not a cipher break.
  - *Chilkat* (CVE-2024-26329, 2024): a commercial library used the non-cryptographic R250 PRNG for key material; researchers reconstructed its state from 76 consecutive messages in about 11 seconds on a laptop (proof-of-concept against test accounts; patched).
  - *OpenSSL raw-public-key authentication* (CVE-2024-12797, 2025): clients could fail to abort on failed server authentication in that opt-in configuration (disabled by default; fixed).
  - *CrowdStrike Falcon Linux* (CVE-2025-1146, 2025): certificate-validation logic error enabling man-in-the-middle; vendor reported no indication of wild exploitation.
  - *Sakai* `EncryptionUtilityServiceImpl` (CVE-2025-62710, 2025): AES server secret generated with `java.util.Random` — predictable within a feasible seed window (patched; no recorded exploitation).
  - *librnp* (CVE-2025-13470, 2025): weak PKESK session keys such that messages "might be readable by an attacker with just the public key" (upgrade to 0.18.1+; treat affected mail as potentially viewable).
  In each case the algorithm was sound and its implementation, configuration, or negotiation was not. That distinction — demonstrated vulnerability or proof-of-concept versus confirmed theft — matters when citing these as "encryption attacks."
- **Sub-2048 RSA is a classical problem now.** RSA-896's fall, and RSA-1024's exposure to large GPU fleets, mean any lingering 1024-bit (or 112-bit-class ECC) deployments protecting live secrets should be treated as broken for planning purposes. This is a classical GNFS economics story, accelerated by GPU ports — with AI agents now able to do the porting work.

**Not documented:** any incident in which AI cryptanalysis broke a production algorithm at production parameters; any quantum-motivated harvesting campaign proven as such; any factored production key. The October–November 2026 findings might, when eventually disclosed, change the first item — which is precisely why their undisclosed status should be tracked rather than assumed in either direction.

---

## 7. What to do now

Ordered by urgency and by shelf-life of the data at risk. This aligns with NSA's December 2026 advisory, CISA guidance, and NIST IR 8547.

1. **Inventory everything (CBOM).** You cannot migrate what you have not found: TLS endpoints, VPNs, SSH, code-signing, firmware signing, HSMs, PKI hierarchies, embedded libraries, third-party SaaS. Automate discovery where possible; record algorithm, parameter size, vendor, FIPS validation status, and data lifetime for each.
2. **Protect long-lived confidentiality first.** For data that must stay secret beyond a few years, enable **hybrid key establishment (X25519MLKEM768 or P-256MLKEM768 in TLS 1.3 for civilian/internet use; pure ML-KEM-1024 CNSA 2.0 profiles for National Security Systems, where hybrid is not required)** on externally facing and inter-site links now. This is the harvest-now-decrypt-later mitigation; it cannot be applied retroactively to recorded traffic.
3. **Kill weak classical cryptography.** Eliminate RSA-1024, 112-bit ECC, export-grade and otherwise deprecated suites, weak RNG, and custom crypto. Patch cryptography-library CVEs promptly — AI-accelerated discovery makes unpatched implementation flaws shorter-lived hiding places than ever.
4. **Plan signature migration as a programme, not a flag.** ML-DSA-65 (general) and SLH-DSA (firmware/root anchors) require certificate re-issuance, HSM/TPM refresh cycles with multi-year lead times, and protocol work for size. Start with roots and firmware signing, where signature lifetime is longest.
5. **Buy crypto-agility contractually.** Require dated PQC commitments, algorithm negotiation with downgrade protection, externalised algorithm configuration (no hard-coded sizes), and notification of cryptographic changes from vendors — especially HSM, PKI, VPN, identity, and cloud KMS suppliers.
6. **Prefer validated modules and test the sizes.** Use FIPS 140-3 validated ML-KEM/ML-DSA implementations when available; load-test handshakes with multi-kilobyte keys/signatures against your middleboxes and clients.
7. **Use symmetric headroom cheaply.** AES-256-GCM and SHA-384 where long-term margin is wanted costs little and removes Grover from the conversation entirely.
8. **Do not panic-rotate RSA-2048.** There is no evidence production RSA-2048 keys are compromised. Emergency re-keying of everything destroys operational margin that the real migration needs. Do follow disclosure of the October–November findings: if a named algorithm/parameter set is eventually published, reprioritise accordingly.
9. **For cryptocurrency exposure specifically:** addresses whose public keys are exposed on-chain (spent-from P2PKH/P2SH outputs, reused addresses) face textbook Shor risk *if* a CRQC arrives; unexposed hashed addresses do not, until signing. The December 2026 price falls reflected this conditional risk plus rumour, not a demonstrated break. Migration of coins to quantum-resistant address types is a long-term protocol question, not a December 2026 emergency action.

---

## 8. Open uncertainties and watch list

1. **The unnamed October–November weakness.** Algorithm, parameters, attack cost, classical vs quantum-assisted, and disclosure timeline are all withheld. The New York Times characterisation (elliptic-curve cryptography) is plausible reporting but unconfirmed by the laboratories. A related expert inference requires equal care: crypto engineer Filippo Valsorda's reading of NSA's December advisory notes that its inventory guidance flags "elliptic curves other than P-384 or P-521" while naming RSA-3072/P-384 as interim root bases, and infers that 256-bit ECC (P-256, X25519/Curve25519, Ed25519) is "likely broken or significantly weaker than we thought." NSA did not state that in its press release or the CISA joint statement. Treat the P-256 claim as expert inference from advisory wording — a reason to prioritise the P-384/SHA-384 direction NSA already recommends for roots, not as an agency confirmation that P-256 has fallen. Watch for: a NIST/NSA technical advisory, parameter-specific guidance, or eventual publication. NSA's published six immediate actions are a useful checklist in the meantime: inventory cryptography; move TLS to 1.3 with PQC/approved profiles; stand up PQC certificate authorities/roots; replace or reconfigure certificates, PKI, and code signing; update software/firmware to enable PQC; and triage non-upgradable systems while monitoring residual weak cryptography.
2. **Anthropic's November lattice results.** Assessed impractical at standard parameters by the Cryptography Incident Review Group; worth monitoring whether quasi-polynomial progress on structured Module-LWE improves. ML-KEM/ML-DSA remain recommended; SLH-DSA diversity is the hedge.
3. **Quantum resource estimates.** Each halving of required qubits (20M → <1M → <100k-class architectures) compresses planning margins. The binding constraint remains demonstrated logical qubits and error rates at scale, not paper estimates.
4. **AI cryptanalysis capability trajectory.** Anthropic's own benchmark (CryptanalysisBench) exists to track this. The July 2026 results were the first published frontier-model attacks at research level; the December episode suggests the unpublished frontier is ahead of the published one. Expect the human validation bottleneck, not model capability, to govern disclosure pace.
5. **Regulatory detail.** The FAR contractor rule's definition of "covered contractors" and subcontractor flow-down, CBOM minimum elements, and SP 800-52 hybrid-TLS guidance were all pending as of December 2026. Organisations selling to the US federal market should track these directly.

---

## 9. Bottom line

RSA-2048 has not been broken — by quantum computers, by classical computers, or by AI. An 896-bit challenge number fell to classical GPU computing with AI-assisted software engineering; quantum factoring remains a small-number demonstration on hardware that is orders of magnitude short of relevance; and the theoretical cost of a future break keeps falling on paper.

The December 2026 episode is nonetheless a genuine inflection point, for a different reason: frontier AI models have crossed into producing credible cryptanalytic research, including undisclosed findings serious enough to trigger coordinated government–industry disclosure handling, accelerated migration commitments from the laboratories themselves, and the first major model's blanket prohibition on cryptanalysis assistance to its users. Anthropic did not stop a rogue harness in any documented incident; it published its own harness-driven attacks in July, then in December closed the same capability to everyone else, including vetted defenders. That tension — between AI as accelerator of cryptanalysis and AI access as a controlled capability — is now a permanent feature of cryptographic security.

Post-quantum cryptography is no longer a research topic awaiting standards. The standards exist (FIPS 203/204/205, HQC), the deadlines exist (deprecated after 2030, disallowed after 2035; US federal key establishment by end-2030), and the collection exposure exists today. The organisations that will be fine are the ones that inventory now, hybridise long-lived confidentiality now, plan signature migration as the multi-year programme it is, and patch the implementation flaws AI is finding faster than any quantum computer will arrive.

---

## Sources

### Primary statements and standards

- Anthropic & OpenAI, "Joint statement on recent advances in cryptography," 5 Dec 2026. https://www.anthropic.com/news/joint-statement-cryptography
- Anthropic, "Updates to our Usage Policy and cyber safeguards for cryptanalysis," 8 Dec 2026. https://claude.com/changelog/cyber-safeguards-cryptanalysis
- Anthropic, "Discovering cryptographic weaknesses with Claude," 28 Jul 2026. https://www.anthropic.com/research/discovering-cryptographic-weaknesses
- Anthropic, joint statement on transition to post-quantum cryptography (Amazon, Anthropic, Apple, Cloudflare, Google, Meta, Microsoft, OpenAI, Oracle), 2 Dec 2026. https://www.anthropic.com/news/joint-statement-post-quantum-cryptography
- ONCD / NSA / CISA, "Joint Statement on Recent Advances in Cryptographic and Cybersecurity Capabilities," 2 Dec 2026. https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities
- NSA, "NSA Advises Immediate Transition to Post-Quantum Cryptography to Protect National Security Systems," 2 Dec 2026. https://www.nsa.gov/Press-Room/Press-Releases-Statements/Press-Release-View/Article/4662430/
- CISA, Post-Quantum Cryptography Initiative (incl. NIST FIPS 203/204/205 note, 13 Aug 2024). https://www.cisa.gov/topics/risk-management/quantum
- Anthropic, "Unhobbling agent harnesses," 8 Dec 2026 (same-day harness guidance: remove stale prescriptive instructions such as "double-check your work"). https://claude.dev/blog/unhobbling-agent-harnesses
- NIST, "Statement on Implications of Recent Research on Cryptographic Security," 3 Dec 2026 (confident in PQC standards; revised, more aggressive deprecation timeline to follow). https://www.nist.gov/pqc/nist-statement-implications-recent-research-cryptographic-security
- NSA, CNSA Suite 2.0 FAQ v2.2 (Oct 2026) and "Immediate Actions to Push Toward Post-Quantum" advisory PP-26-4956 (Dec 2026). https://www.nsa.gov/Resources/CNSA-Suite/ · https://media.defense.gov/2026/Dec/01/2004039413/-1/-1/0/CSA_Immediate_Actions_Push_Toward_PQC.PDF
- NCSC, "Timelines for migration to post-quantum cryptography" (2028/2031/2035) and statement on recent PQC research, 1–2 Dec 2026. https://www.ncsc.gov.uk/guidance/pqc-migration-timelines · https://www.ncsc.gov.uk/news/ncsc-statement-on-recent-post-quantum-cryptography-research
- IETF RFC 10024, "Post-Quantum/Traditional Hybrid Key Agreement Mechanisms for TLS 1.3" (Aug 2026). https://www.rfc-editor.org/rfc/rfc10024.html
- NIST CSWP 39-upd1, "Considerations for Achieving Crypto Agility" (final, 29 Jun 2026); NIST SP 800-227, "Recommendations for Key-Encapsulation Mechanisms" (final, Sep 2025). https://csrc.nist.gov/pubs/cswp/39/upd1 · https://csrc.nist.gov/pubs/sp/800/227/final
- NIST IR 8547 (final), "Transition to Post-Quantum Cryptography Standards," Oct 2026, via Cloud Security Alliance analysis, 30 Oct 2026. https://labs.cloudsecurityalliance.org/research/csa-research-note-nist-ir8547-pqc-transition-20261030-csa-st and https://csrc.nist.gov/pubs/ir/8547/final
- NIST, "Post-Quantum Cryptography FIPS Approved," 13 Aug 2024 (FIPS 203/204/205). https://csrc.nist.gov/news/2024/postquantum-cryptography-fips-approved
- Executive Order 14412, "Securing the Nation Against Advanced Cryptographic Attacks," 22 Jun 2026. https://www.whitehouse.gov/presidential-actions/2026/06/securing-the-nation-against-advanced-cryptographic-attacks/
- OMB M-26-15, "Execution of the Migration to Post-Quantum Cryptography," Jun 2026. https://www.whitehouse.gov/wp-content/uploads/2026/06/M-26-15-Execution-of-the-Migration-to-Post-Quantum-Cryptography.pdf

### RSA factoring and quantum resources

- Gidney, "How to factor 2048 bit RSA integers with less than a million noisy qubits," arXiv:2505.15917 (2025). https://arxiv.org/abs/2505.15917
- Gidney & Ekerå, *Quantum* 5:433 (2021), arXiv:1905.09749. https://arxiv.org/abs/1905.09749
- Willsch et al., "The State of Factoring on Quantum Computers," arXiv:2410.14397 (2025). https://arxiv.org/abs/2410.14397
- Weis, "RSA-896" (primary factoring record, 19 Sep 2026). https://saweis.net/posts/rsa-896.html
- Cognition, "Factoring RSA-260" (3 Sep 2026). https://cognition.com/blog/factoring-rsa-260
- Google Willow quantum error correction, *Nature* 638:920 (2025). https://www.nature.com/articles/s41586-024-08449-y
- Yan et al. (arXiv:2212.12372) and Khattar & Yosri comment (arXiv:2307.09651) on the "372 qubits" claim. https://arxiv.org/abs/2212.12372 , https://arxiv.org/abs/2307.09651
- Alice & Bob RSA-2048 cat-qubit estimate, IACR ePrint 2026/2665. https://eprint.iacr.org/2026/2665

### December 2026 coverage and expert reaction

- TechCrunch, "Anthropic bans use of Claude to research vulnerabilities in widely used encryption," 8 Dec 2026. https://techcrunch.com/2026/12/08/anthropic-bans-use-of-claude-to-research-vulnerabilities-in-widely-used-encryption
- TechCrunch, "OpenAI and Anthropic say newfound cryptography vulnerabilities aren't an immediate threat," 5 Dec 2026. https://techcrunch.com/2026/12/05/openai-and-anthropic-say-newfound-cryptography-vulnerabilities-arent-an-immediate-threat/
- The Verge, "Anthropic blocks Claude from cybersecurity research that could crack encryption," 8 Dec 2026. https://www.theverge.com/ai-artificial-intelligence/1052360/anthropic-claude-cryptography-encryption-research
- Reuters, "Anthropic bars Claude use for new methods to break encryption," 8 Dec 2026. https://www.reuters.com/legal/litigation/anthropic-bars-claude-use-new-methods-break-encryption-2026-12-08/
- New York Times, "A.I. May Threaten Vital Tool for Digital Security, N.S.A. Fears," 7 Dec 2026 (reported elliptic-curve characterisation; via secondary coverage). https://www.nytimes.com/2026/12/07/us/politics/nsa-encryption-ai.html
- Nature news explainer on November 2026 rumours, Nov–Dec 2026. https://www.nature.com/articles/d41586-026-03875-6
- Cryptography Incident Review Group statement on Anthropic lattice results. https://cirg.org/statements/1/

### Videos — December 2026 RSA explainers (annotated; see Industry Guide “Watch” section for full notes)

- Fireship, “Did AI just crack the 49 year old math that secures the internet?” (2 Dec 2026) — retelling of how the rumour spread. https://www.youtube.com/watch?v=_uakNjlJ718
- “Quantum Computers vs. RSA 2048: Who Actually Wins?” (Dec 2026) — systematic: three meanings of “AI broke encryption,” Shor, hardware limits, ML-KEM/ML-DSA. https://www.youtube.com/watch?v=ohywCdMic6w
- “Did AI Just Crack RSA-2048? What's Real and What Would Be the Consequences?” (Dec 2026) — factoring records RSA-250/260/896. https://www.youtube.com/watch?v=161H4Poa1GQ
- “NSA Encryption Warning: What the AI Labs Found, Explained” (Dec 2026). https://www.youtube.com/watch?v=vHDWIv-sAZo
- “Did AI Break Encryption? The Dec 2 NSA Advisory Explained” (Dec 2026). https://www.youtube.com/watch?v=UZVIo91NS-Q
- KryptoMindz Technologies, “The Wake-Up Call: AI Changed the Encryption Timeline” (2 Dec 2026). https://www.youtube.com/watch?v=20EcxhXnQjI
- Anastasia Marchenkova, “Quantum Computing: One Weird Trick to Break RSA Encryption” (background foundations on Shor's algorithm; dated hardware numbers). https://www.youtube.com/watch?v=lnSFpxkftuM
- Palo Alto Networks, “A CISO's Guide to Quantum Security” (YouTube series linked from Cyberpedia). https://www.youtube.com/playlist?list=PLqATPiC_Bcl8ZGx_EAxQHq0PKa2ii6pNE
- NIST official PQC videos via the NIST PQC hub (“Post-Quantum Cryptography: the Good, the Bad, and the Powerful”). https://www.nist.gov/pqc

### Industry and vendor engineering sources used for the Industry Guide/PDF

- Zscaler Zpedia, “What Is Post-Quantum Cryptography (PQC)?” https://www.zscaler.com/zpedia/what-is-post-quantum-cryptography-pqc
- Zscaler blog, “Interactive Reporting and Logging for PQC” (22 Sep 2025). https://www.zscaler.com/blogs/product-insights/introducing-post-quantum-cryptography-pqc-interactive-reporting-and-logging
- Zscaler blog, “Future-Proof Your Security with a Quantum-Ready SSE” (17 Feb 2026). https://www.zscaler.com/blogs/product-insights/future-proof-security-first-quantum-ready-security-service-edge-sse
- Zscaler blog, “Future-Proofing Enterprise Traffic: Govern and Inspect Post-Quantum Traffic” (12 Nov 2026). https://www.zscaler.com/blogs/product-insights/future-proofing-enterprise-traffic-how-govern-and-inspect-post-quantum
- Zscaler white paper, “Post-Quantum Cryptography: Challenges and Opportunities.” https://www.zscaler.com/resources/white-papers/post-quantum-cryptography-pqc-challenges-opportunities.pdf
- Zscaler blogs: “Demystifying Key Exchange” (14 Jul 2026), “Successful Transition to PQC” (5 Feb 2026), “Staying the Course: Cryptographic Agility” (30 Nov 2026) — URLs in Industry Guide bibliography [S3][S6][S20].
- Palo Alto Networks Cyberpedia, “What Are NIST PQC Standards?” https://www.paloaltonetworks.in/cyberpedia/pqc-standards (plus linked CBOM, HNDL, quantum-readiness, and migration-strategy pages)
- Google Cloud Blog, “Moving to post-quantum cryptography: How enterprises can prepare now” (4 Dec 2026). https://cloud.google.com/blog/products/identity-security/moving-to-post-quantum-cryptography-how-enterprises-can-prepare-now
- Anthropic, “Joint statement on transition to post-quantum cryptography” (nine companies, 2 Dec 2026). https://www.anthropic.com/news/joint-statement-post-quantum-cryptography

### Parameter sizes

- FIPS 203/204/205 tables as reproduced in RFC 9980 (OpenPGP PQC) and wolfSSL documentation. https://www.rfc-editor.org/rfc/rfc9980 , https://www.wolfssl.com/documentation/manuals/wolfprovider/chapter11.html

---

*Evidence note: Statements attributed to Anthropic, OpenAI, NSA, CISA, ONCD, and NIST above are taken from their published primary documents linked here. The elliptic-curve characterisation of the undisclosed October–November findings is attributed to New York Times reporting and is not confirmed in the companies' joint statement. Resource estimates for future quantum machines are conditional projections under stated hardware assumptions, not demonstrations. Market figures (Bitcoin declines, 3–4 Dec 2026) are from contemporaneous financial reporting and reflect rumour-driven trading, not disclosed technical facts.*
