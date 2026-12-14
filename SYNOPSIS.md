# From hidden links to safe choices

**Boolean Lock Lab · Research synopsis · 13 December 2026**

[Finding Safe Choices in 3-SAT](papers/Branch-Repair.pdf) · [Latest experiments](experiments/branch-repair/) · [Full text of Hidden Links](papers/Hidden-Links.md) · [PDF](papers/Hidden-Links.pdf) · [Code and data](experiments/hidden-links/) · [All six studies](README.md#research-papers)

Can the rules of a puzzle tell us how to open it without trying every combination? We built a series of programs to find out. The last two studies ask different questions. Hidden Links looks for relationships that must hold in every key. Finding Safe Choices asks whether we can choose a setting even when valid keys exist on both sides. In the latest comparison, that distinction helped us decide 146 previously unresolved problems. It also revealed a three-dial puzzle where the method runs out of moves.

## How the question changed

The lock is a model of 3-SAT. Each dial is a Boolean variable. Each visible rule gives three alternatives, at least one of which must hold. A key must satisfy every rule. Checking a key takes one pass. Finding one requires choices that work across all the rules at once. The dials interact through shared rules.

1. **[All ones](papers/All-Ones-Orientation.pdf).** Could we flip the labels on selected dials so the key always reads all ones? Any working key gives a way to do that. A successful choice of flips also gives a key, by reversing those flips. Finding the right labels carries the original search problem with it.
2. **[Algebra](papers/Algebraic-Lock.pdf).** We translated each rule into an equation over bits. Combining equations exposed dependencies that individual rules concealed. Limiting the degree of the equations kept the calculations manageable, but two 31-dial puzzles remained undecided.
3. **[One safe dial](papers/One-Safe-Dial.pdf).** Trying all eight settings of three selected dials before using algebra resolved both puzzles. One had a unique key and the other had none. A 28-dial lock with 26,411 keys defeated the bounded procedure. Every dial could take either value across the keys.
4. **[Safe groups](papers/Safe-Groups.pdf).** We looked for settings that satisfy every rule touching a small group. That lets us put the group aside. On the 28-dial lock, setting dials 5–9 to `01000` settled all 18 rules they touched. Six moves finished the lock. The same five-dial limit stalled on a simple six-dial ring.
5. **[Hidden links](papers/Hidden-Links.md).** The ring has just two keys, `000000` and `111111`. Neither value is forced on any one dial, yet every pair must agree. The new program recognized all 15 equalities in one sweep. A single choice now determines the whole ring.
6. **[Finding safe choices](papers/Branch-Repair.pdf).** Propose the settings forced by a trial. Check whether applying them to any key on the opposite branch would leave every rule satisfied. A successful check lets us keep the trial and its consequences.

## How Hidden Links works

Suppose we suspect that when A is on, B must be on. Only **A on and B off** could disprove that claim.

1. Try single settings and pairs of settings. Simplify the rules under each trial. Keep the short rules with one or two alternatives. Set aside the untouched triples for this test.
2. Turn short rules into arrows. For example, “A is off or B is on” gives “if A is on, B is on.” If the arrows force some dial from on to off and also from off to on, the trial is impossible. Even the short rules alone contradict it.
3. Record what the failed trial proves. Connect the arrows across the entire formula. If two settings force each other, represent them by one bit, reversing a label when needed. Simplify and repeat.
4. If progress stops, choose one frequently occurring dial and try its two values separately. Keep only links proved in every case that could still work. Check any complete key against the original rules. If neither a key nor an impossibility proof emerges, return `UNKNOWN`.

**A concrete example.** Dials 1 and 1,098 never share a rule in the 11,520-rule test. A five-step chain shows that setting dial 1 to 1 forces dial 1,098 to 0. A second chain shows that setting dial 1,098 to 0 forces dial 1 to 1. The first chain eliminates `11` and the second eliminates `00`. We verified complete keys with both `01` and `10`. One bit now represents both dials. [Follow the proof](papers/Hidden-Links.md#two-dials-that-never-share-a-rule).

## What Hidden Links can do

| Experiment | What the detector established |
| --- | --- |
| 1,152 dials and 11,520 shuffled rules | Recovered all 24 deliberately hidden groups of 48. Only 24 independent choices remained. |
| 1,120 dials and 11,276 rules | Recovered the earlier 28-dial puzzle. The safe-group method finished it. The expanded key passed every original rule. |
| 255 dials and 10,795 rules | All 130,050 initial trials missed. Splitting on one dial exposed exactly two complementary keys. |
| 1,500 random formulas with no planted groups | The one-split version found 999 keys, proved 251 formulas impossible and left 250 unresolved. It recovered 4,682 of 9,826 genuine pairs whose bits vary together. |
| The 100 random 64-dial formulas alone | It decided one and missed all 2,229 genuine pairs. |

This is useful as **preprocessing**. A configuration tool could replace two options that always agree with one switch, or explain why enabling one option rules out another. A SAT solver could hand the reduced puzzle to a second method and then expand its answer. The mixed 1,120-dial experiment demonstrates that handoff. Production performance and speed relative to existing solvers remain untested. The large examples were constructed controls. The random sample covered one clause density.

## When both settings work

In a [24-dial example](experiments/branch-repair/examples/case24-100.cnf), the rules force dial 20 off. They allow dial 5 to be on or off. Trying dial 5 off gives 20 settings that satisfy all 86 rules they touch. Just one rule remains. Setting dial 6 on and the two free dials off yields `101001010000000110000100`. A separate count found seven keys with dial 5 off and seventeen with it on.

In general a group can leave some touched rules unfinished. For each such rule, try to construct a failure by taking the opposite branch and making every unchanged alternative false. A contradiction proves that a key taking that branch cannot lose the rule when the group is changed. Require that proof for every affected rule before committing. [Read the algorithm and proof](experiments/branch-repair/README.md#algorithm-in-standard-notation).

Of the 250 cases left open by Hidden Links, an [earlier repair method](experiments/branch-repair/screen.py) resolved 30. We reran the remaining 220 original inputs. Stronger probing alone resolved 69. Adding one-dial repairs raised that to 141. Allowing the full inferred group raised it to 146, including 128 verified keys and 18 proofs of impossibility. This required about 4.56 times as many unit-propagation calls as stronger probing alone. On 100 fresh 64-dial inputs, the full procedure returned 42 keys, proved 12 impossible and left 46 unresolved. [Compare the seven configurations](experiments/branch-repair/results/summary.txt).

## What a proof would still need

A **forced** setting occurs in every key. A **safe** setting leaves at least one key possible. A solver only needs the second guarantee. In the six-dial ring, choosing either value is safe. In a lock with no keys, neither choice can succeed.

A proof of P = NP could give a deterministic procedure that always runs in polynomial time and always preserves at least one key whenever a key exists. Repeat on the simplified puzzle at most once per dial, then check the final string. If a solution existed, the procedure preserved one throughout. If none existed, the final check must fail. This would decide 3-SAT, an [NP-complete problem](README.md#why-3-sat-is-np-complete).

**The missing step is guaranteed progress at bounded cost.** Fixed-depth tests can stop with no conclusion. Allowing an unrestricted sequence of two-way splits can produce an exponential search tree. Detecting every equality is itself a demanding target. For any puzzle F, make a new lock that opens when two fresh dials agree **or** F opens. The new lock always opens. The two dials must agree in every key exactly when F has no key. A complete polynomial-time equality detector would therefore already decide 3-SAT. [The three-literal construction](papers/Hidden-Links.md#what-would-a-perfect-detector-imply) makes this precise.

The [three-dial counterexample](experiments/branch-repair/examples/three.cnf) rejects only `000` and `111`. Changing one dial can turn a working key into one of those failures. No dial forces a second setting. Choosing two different values together would solve the puzzle, yet our trial rule cannot propose that pair. Finding useful joint choices efficiently is an open direction for the lab. The experiments establish neither P = NP nor P ≠ NP.

[Reproduce the work](README.md#reproduce-the-work) · [Research references](README.md#research-references) · [Historical letters](README.md#historical-letters)
