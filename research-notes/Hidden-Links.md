# Can we uncover hidden links between dials?

**Boolean Lock Lab · Research note 05 · 13 December 2026**

[Research synopsis](../SYNOPSIS.md) · [Six-page PDF](LockLab-Note-05.pdf) · [Algorithm and experiments](../experiments/hidden-links/) · [Proof checker](../experiments/hidden-links/replay.py)

## Two dials that never share a rule

Dials 1 and 1,098 never appear together in any of 11,520 rules. Yet whenever this lock opens, the two dials point in opposite directions. Here is how a program discovered that.

A literal is a test such as “dial 46 reads 1.” Each three-literal rule needs one true test. A key must pass every rule. The program first proves small implications by ruling out impossible settings, then follows those implications across the lock.

| Path | Start | Step 1 | Step 2 | Step 3 | Step 4 | Result |
| --- | --- | --- | --- | --- | --- | --- |
| Out | 1=1 | 46=1 | 130=0 | 689=0 | 209=1 | 1098=0 |
| Back | 1098=0 | 676=1 | 774=0 | 481=0 | 1127=0 | 1=1 |

Read each row from left to right. `46=1` means dial 46 is on. Each setting forces the next in every valid key. [Inspect the shuffled clauses](../experiments/hidden-links/instances/shuffled1152.cnf) or [download the offline walkthrough](https://raw.githubusercontent.com/helenristov/pnp-lab/main/experiments/hidden-links/Follow-the-Link.html) and open the saved file in a browser.

The outward path rules out both dials being 1. The return path rules out both being 0. Two possibilities remain, 01 and 10. Both occur in valid keys. We can now represent these two dials by one bit and recover the other by flipping it.

### What the search recovered

The solver received a shuffled list of clauses with no group labels or answer key. It recovered all 24 groups of 48 dials, including which dials in each group had reversed labels. Any one dial in a group determines the other 47. The lock has exactly 2²⁴ valid keys by construction.

**1,152** dials in the input · **24** independent choices · **27,072** equal or opposite pairs

We designed this lock to test whether the relationships could be recovered. On 100 random 64-dial locks, the stronger version of the method decided only one and missed every nonconstant equal or opposite pair. Both findings matter for understanding the limits of this approach.

Boolean Lock Lab  /  Prepared with ChatGPT. This study builds on Note 04 [1]. The method combines established SAT techniques. The examples and results describe this implementation, with no claim of priority.

## Turn an impossible pair into a rule

Suppose we want to know if turning on A requires B to be on. Try the one setting that would disprove it, A = 1 and B = 0. A contradiction proves the implication. When the check finds no contradiction, the question stays open.

### A link hidden in six rules

These six rules never mention A and B together. The symbols ¬ and ∨ mean NOT and OR. Under the trial setting, each first alternative fails. Each resulting pair gives the implication shown.

| Original rule | After setting A to 1 and B to 0 | Implication |
| --- | --- | --- |
| ¬A ∨ ¬h ∨ r | ¬h ∨ r | h → r |
| B ∨ ¬r ∨ s | ¬r ∨ s | r → s |
| B ∨ ¬s ∨ ¬h | ¬s ∨ ¬h | s → ¬h |
| ¬A ∨ h ∨ t | h ∨ t | ¬h → t |
| ¬A ∨ ¬t ∨ u | ¬t ∨ u | t → u |
| B ∨ ¬u ∨ h | ¬u ∨ h | u → h |

If h is on, the first three rules force it off. If h is off, the last three force it on. Neither value works. We have proved A → B. This proof works even when the five intermediate dials appear in other rules.

### How to find the links without knowing which dials matter

1. **Test one or two dials.** Keep all rules that become unit or binary under the assumptions, together with the existing short rules. Ignore the remaining triples for this test. A contradiction in this subset rules out the trial in the full lock.

2. **Record a consequence.** For a failed single setting, record its opposite. For a failed pair, record that at least one setting must change. Check each short formula with a 2-SAT implication graph [2]. A literal and its negation reaching each other certify a contradiction.

3. **Connect the implications.** In the graph of recorded rules, two mutually reachable literals always agree. Collapse each strongly connected component, carrying signs along. If a literal implies its own negation, set it false. Simplify and repeat until no new facts appear [3].

4. **Try one more dial when stalled.** Choose the most frequent unfixed dial, breaking ties by lowest index. Run both values separately. Keep a relationship only when every case still possible proves it. An unresolved case counts as possible. This bounded look-ahead is related to earlier SAT work [4].

The detector checks every reported key against the input. A contradiction rules out a branch. Anything left unresolved is UNKNOWN. Learning that some settings are impossible can help even if no complete key is found.

### One arrow in the real input

Consider the first arrow, `1=1 → 46=1`. Assume instead that dial 1 is on and dial 46 is off. Here are the six rules that rule out this trial. Clause numbers start at 1 after the DIMACS header. Positive numbers ask for 1, negative numbers ask for 0. Each row requires at least one of its three tests to pass.

| Clause | Three tests | Implication under the trial |
| --- | --- | --- |
| 9,105 | `-408 46 10` | 408=1 → 10=1 |
| 4,148 | `-1 -10 -908` | 10=1 → 908=0 |
| 10,939 | `-1 908 -408` | 908=0 → 408=0 |
| 1,837 | `-689 -1 408` | 408=0 → 689=0 |
| 6,486 | `689 253 46` | 689=0 → 253=1 |
| 3,635 | `408 -253 46` | 253=1 → 408=1 |

Try dial 408 in either position. The first three clauses take 1 to 0. The other three take 0 to 1. Since dial 408 must have a value, the trial was impossible. This proves the first arrow without consulting a key.

## What survives the disguise?

The old six-dial ring has two keys. A 1 forces the next dial to 1 around the ring. A 0 forces its predecessor to 0. Note 04 needed all six positions to settle a fixed group. Now the program discovers all 15 pairwise equalities in one sweep and returns 000000.

**Break one link.** Remove the last implication. The zeros can now precede a run of ones. A six-dial path has seven keys and no pair of dials that always agrees or always disagrees. The program correctly reports zero such pairs. The same comparison passed on 12, 30 and 60 dials.

### Shuffle the clauses and reverse the labels

To construct the larger lock, arrange 24 separate rings of 48 dials. Replace each directed link by the [six-rule construction](#a-link-hidden-in-six-rules), drawing the intermediate dials from the same ring. This uses 6,912 rules. The implications force the ring to be uniform. Both uniform settings satisfy all six clauses of each link.

Add 4,608 distractors. Each contains two dials of one ring in opposite signs and a third dial chosen from the entire lock. They pass for every uniform ring setting. Every triple of dial positions is distinct. Permute dial labels, flip selected polarities everywhere, then shuffle clauses and literals. The detector receives only this final list.

| Input | Dials | Rules | Pairs recovered | Outcome |
| --- | --- | --- | --- | --- |
| Ring | 6 | 12 | 15 | Key verified |
| Open path | 6 | 10 | 0 | Key verified |
| 24 rings | 1,152 | 11,520 | 27,072 | Key verified |
| 28 rings + puzzle | 1,120 | 11,276 | 21,840 | 28 dials left |

Pair counts include transitive consequences. One 48-dial group gives 48 × 47 / 2 = 1,128 pairs. They express 47 independent equalities or oppositions. We also recovered every group in ten smaller randomized constructions.

### Can the method uncover a second puzzle?

We repeated the experiment with 28 rings of 40 dials. For each of the 76 rules in the 28-dial lock from Note 04, we picked one representative of each relevant ring. This embeds the old puzzle in the larger formula. The solver found all 28 groups but could not decide the remaining puzzle.

Using just the discovered equalities and reversals, we rewrote the original rules on the representatives. The 76 surviving clauses encode the original problem up to relabeling. The fixed-group method from Note 04 solved it in five moves in this order. Reconstructing the full key passed all 11,276 rules.

The large locks are constructed controls. The detector was given no hidden labels. Verification compared the discovered groups with the generator’s map and separately replayed the deductions from the shuffled clauses.

## When every pair test misses

A striking failure occurs when every clause uses three distinct dials and any two dials occur together in at most one clause. Such a formula is called linear 3-CNF. Regardless of the signs, our initial one- and two-dial tests derive nothing.

### Proof for the short-clause test

1. **Set one dial.** Each new binary clause connects two remaining dials. Two such clauses cannot share a dial because that dial would occur with the assumed one twice. The edges are a matching, which is always satisfiable.

2. **Set a second dial.** The binary part is now the union of at most two matchings. A shared triple can also produce one unit clause, but its remaining dial then appears in neither matching. It can be set independently.

3. **Follow the edges.** Each component is a path or a cycle, possibly with two parallel edges. Orient the edges along the path or around the cycle. For each edge, set the dial at its head to satisfy that literal. No vertex receives two assignments. Thus all the retained clauses can pass.

The untouched triples may still be impossible. This proof applies to the partial 2-SAT test above. The 31-dial locks S and U from Note 03 both give zero deductions. S has a unique key, while U has none. Allowing two levels of outer case splits decides both.

### A 10,795-rule puzzle with two keys

Label the dials 1 through 255. For distinct labels a and b, add the triple (a, b, a ⊕ b) once, ignoring order. Here ⊕ means bitwise XOR. Use a mix of positive and negative signs in each triple so that both constant keys work. Finally permute and flip labels. Each pair occurs exactly once. Independent counting found exactly two complementary keys.

| Stage | Trials | Deductions | Dials forced |
| --- | --- | --- | --- |
| Before splitting | 130,050 | 0 | 0 |
| Assume dial 1 = 0 | 129,032 | 1,031 | 255 |
| Assume dial 1 = 1 | 129,032 | 809 | 255 |

The first assumption turns some original triples into permanent binary rules for that case. A pair trial can now combine evidence from three dials. Each case produced a unique verified key. Comparing their bits recovered all 32,385 equal or opposite pairs with no globally forced dial.

> **Why two keys are enough here.** The verifier checked both keys and proved every bit forced in each branch. Merely seeing two examples would leave open the possibility of a third key that breaks a proposed relationship.

## Does it work on unplanted locks?

We reused the 1,500 formulas from Note 04 and matched each hash and solution count. At each of 15 sizes, 100 formulas contain 4n distinct signed triples sampled without replacement. These cases carry no planted groups. A separate exact search supplied the answers for auditing only.

### Locks decided by each version

| Dials | Locks | One sweep | Repeat | One split | Unresolved |
| --- | --- | --- | --- | --- | --- |
| 4–9 | 600 | 518 | 541 | 599 | 1 |
| 10–16 | 400 | 105 | 254 | 389 | 11 |
| 20–32 | 300 | 0 | 89 | 237 | 63 |
| 48 | 100 | 0 | 0 | 24 | 76 |
| 64 | 100 | 0 | 0 | 1 | 99 |
| Total | 1,500 | 623 | 884 | 1,250 | 250 |

Repeat runs to a fixed point. One split adds one two-way case analysis only after a stall. The last column belongs to that version. Each decided lock has either a checked key or a refutation confirmed by the independent counter.

The strongest version found 999 keys and proved 251 locks impossible. It left 250 unresolved. Among the 900 locks with 10 to 64 dials, it decided 651. Note 04’s reductions alone fully solved none of those 900. The new procedure does more work and can also prove impossibility. These counts do not establish a speed advantage.

### How many real relationships did it find?

| Dials | True pairs | One sweep | Repeat | One split | Recovered |
| --- | --- | --- | --- | --- | --- |
| 4–9 | 501 | 430 | 501 | 501 | 100.0% |
| 10–16 | 1,465 | 300 | 1,448 | 1,458 | 99.5% |
| 20–32 | 2,508 | 1 | 969 | 2,426 | 96.7% |
| 48 | 3,123 | 0 | 0 | 297 | 9.5% |
| 64 | 2,229 | 0 | 0 | 0 | 0.0% |
| Total | 9,826 | 731 | 2,918 | 4,682 | 47.6% |

A pair counts when both dials vary across valid keys but their XOR stays constant. Fixed bits and impossible locks are excluded. A large group contributes many pairs. The percentage compares One split with True pairs.

Of 683 locks containing such a pair, the one-split version found at least one pair on 531 and every pair on 523. We observed no false relationships on satisfiable cases. On the 64-dial sample, 74 locks had a real relationship and the procedure found none of them.

Sizes tested were 4 through 10, then 12, 14, 16, 20, 24, 32, 48 and 64. Fixed seeds and all measurements appear in the experiment bundle. This is a single clause density and a reused benchmark.

## What would a perfect detector imply?

Do two named dials agree in *every* valid key? A polynomial-time test that always answers correctly would settle P versus NP, even for locks guaranteed to open.

### Hide an arbitrary 3-SAT puzzle behind two dials

Take any 3-SAT formula F. Introduce two fresh dials s and t. The new lock G opens if s and t agree or if F opens. For each clause C of F include both rules below.

> (¬s ∨ t ∨ C)   and   (s ∨ ¬t ∨ C)

| Dials s and t | What happens to the original puzzle? | Can G open? |
| --- | --- | --- |
| 00 or 11 | The extra literals already pass every rule. | Always |
| 01 or 10 | One copy of every clause C must pass. | Exactly when F can |

G always has a key and both dials vary. They must agree exactly when F is unsatisfiable. Negating the detector’s answer would decide 3-SAT. A key where they differ certifies a “no” answer to equality, so the general equality test is coNP-complete [5, 6].

**Return to 3-SAT.** Replace each five-literal rule with these three clauses. Use fresh helper dials u and v per rule. Letters a through e denote its literals.

> (a ∨ b ∨ u) ∧ (¬u ∨ c ∨ v) ∧ (¬v ∨ d ∨ e)

If all five fail, the first two clauses force both helpers on and the last fails. Otherwise set u on exactly when a and b fail, and v on exactly when a, b and c fail. All three clauses pass.

### Cost and remaining question

A sweep runs at most 2n² short tests, each polynomial. Until the variable count drops, each productive sweep adds a new short rule from O(n²) possibilities. Fixed split depth keeps the cost polynomial. Unrestricted splitting can be exponential.

For a satisfiable lock, a solver needs only one key. Can we certify a safe choice cheaply even when we miss a true relationship? Our experiments leave that question open.

### Sources

1. [Boolean Lock Lab. Note 04 and the original benchmark. Repository snapshot 01aadf0](https://github.com/helenristov/pnp-lab/tree/01aadf0b003115e47b92a70391f2a62351fb3e76/experiments/safe-groups).

2. [Aspvall, Plass and Tarjan (1979). A linear-time algorithm for testing the truth of certain quantified Boolean formulas](https://mathweb.ucsd.edu/~sbuss/CourseWeb/Math268_2007WS/2SAT.pdf).

3. [Biere, Järvisalo and Kiesl (2021). Preprocessing in SAT Solving. Probing and equivalent-literal substitution](https://fmv.jku.at/papers/BiereJarvisaloKiesl-SAT-Handbook-2021-Preprocessing-Chapter-Manuscript.pdf).

4. [Heule and van Maaren. Effective Incorporation of Double Look-Ahead Procedures](https://www.cs.cmu.edu/~mheule/publications/doublelook.pdf).

5. [Trevisan. Complexity theory lecture notes, §2.4. Reductions to 3-SAT](https://theory.stanford.edu/~trevisan/notes/complexitynotes01.pdf#page=14).

6. [Cook. The P versus NP Problem. Clay Mathematics Institute](https://www.claymath.org/wp-content/uploads/2022/06/pvsnp.pdf).
