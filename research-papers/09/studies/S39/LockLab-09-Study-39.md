# LockLab · Paper 09 · Study 39
## What survives a recursive search?

27 December 2026 · Path A · Working study pending independent review

**Finding.** Under explicit ownership and write conditions, every live saved sibling retains its assignment and the formula and facts it depends on. We checked these conditions in a mathematical model and observed the parent’s own local objects during instrumented recursion. We have not established the conditions for every instruction or service call in the deployed engines. The universal production theorem remains open.

### 1. The lifetime that matters

Unified-64 and Unified-128 use the disjunction at unified.cpp line 373. The generated matched Native-256 source uses line 404. Both expressions select one of the local states zero and one, pass it by value and evaluate the second call only if the first returns false. Native adds a search wrapper around body. The saved alternative is a parent local. Its formula and facts belong to the shared Engine object. A child receives a copy of the assignment, not ownership of these stores.

The obligation lasts from the split through selection of the next child or abandonment of the continuation. On normal success the other child is skipped. On normal failure the selected sibling must still have exactly its saved known bits K and values V. If an exception escapes the child, the expression does not resume. Unwinding ends the parent objects’ lifetimes. Reading a retired object is outside the contract even when its address is reused.

### 2. Conditional preservation theorem

Fix any live ancestor and any byte p of a protected object. Give each object lifetime a distinct ownership token. Protect both child states, the selection flag, the used mask, original and derived clauses, watch entries, Native codes, equations and their owning container metadata. Require legal lifetimes and nonoverlapping live allocations. Assume that every step writes only within an authorized range disjoint from these protected bytes, or to storage with a distinct live token. A free or retag operation must satisfy the same rule. Addresses in the proof are mathematical integers. Concrete address arithmetic must be legal and nonwrapping.

**Induction.** At suspension record the sibling value, owner and fact version in a new stack slot. For an arbitrary older slot, the new top index is different. A disjoint write, fresh allocation or child retirement leaves both the saved byte and its token unchanged. Apply this argument at each live byte and each finite step. A pop removes only the top obligation. On resumption the saved values and identifiers therefore agree with the recorded ones. On an exception, apply the same rule through each cleanup while the ancestor remains live, then retire its slot. Fresh storage at the same address cannot validate an old token.

**Connection to Studies 37 and 38.** Equal K and V give the same agreement predicate for every assignment. The same inherited commitments and unchanged facts preserve the establishing context, assuming validity at suspension. Consequently the saved sibling represents the same set of compatible models when it resumes. This supplies the conditional storage argument for Study 38. It does not establish the original facts or the completeness of the split independently.

**Why shared writes matter.** Root learning and repair require depth zero. Given a valid split depth below the width, the child depth is positive. Both engines still update statistics, the found flag, candidate answers and optional logs. Native can also mutate ranking scratch. The theorem requires these effects to stay within their own storage. Proving this for all helpers, lifetime changes and exceptional paths is the outstanding refinement step.

### 3. Mechanical evidence

Z3 checked 24 implications with satisfiable premises and unsatisfiable negated conclusions. Twelve cover byte ownership, stack operations, depth and return control. Four per width check opposite selection, model agreement, retained commitments and object extent. Four weakened cases admitted counterexamples involving overlap, loss of ownership despite identical bytes, a changed sibling and a changed fact version. These are manually encoded obligations. The induction connecting them is a written proof.

**Compiler check.** The script readonly.py pins each C++ source, omits construction and startup, specializes root to false and removes the root-only equation insertion block. It makes the protected Engine members const and checks the remaining code with g++. It also checks the by-value signature, trivial State copy and destruction, and 16, 32 and 64 byte State sizes. All three variants passed. All 13 direct-write mutations were rejected. This checks the specialized source. Const qualification cannot establish absence of invalid aliasing, out-of-bounds writes or unauthorized runtime effects.

### 4. Observing the parent’s actual objects

Study 38 introduced copies to observe recursion. Here a guard holds references to the existing locals and leaves the original recursive disjunction intact. It compares both states and the preference flag, exact logical store contents, and vector data addresses, lengths and capacities. It also checks the incoming value and distinct parameter address at child entry. During unwind the guard runs before the referenced locals leave scope. The monitor itself changes allocation, layout and optimization. Address equality alone cannot detect all retire-and-reuse histories.

|Build|Base runs|Splits|Resumes|Skipped|Faults|Unwound frames|
|---|---:|---:|---:|---:|---:|---:|
|Unified-64|16019|54|28|26|41|42|
|Unified-128|16019|54|28|26|41|42|
|Native-256|16016|64|20|44|42|67|

The 48,054 base runs reuse Study 38’s panel. The 70 base runs that split were repeated with logging. Split, resume and skip counts include both logging settings. There were 172 observed splits, 76 resumes and 96 short circuits. Equations were present at 52 splits. The maximum observed live depth was three. No specific claim is made that the nonglobal link from Study 37 crossed a sibling transition.

Separately, each observed recursive child-entry ordinal was forced to throw std::bad_alloc in a logged replay. All 124 such runs returned C status −1 and 151 guards checked their frames during unwind. Across all monitored runs 5,204 guard comparisons passed. These checkpoint observations cannot exclude a transient write that was restored before inspection.

### 5. Allocation failures without the guard

A separate executable links a replacement scalar operator new with unchanged engine translation units compiled at −O2. It uses the initial 16,012 formulas per build without the additional sibling-triggered replays. For the 52 build/input combinations whose normal logged run split, it fails each observed scalar allocation ordinal in a separate run. The failure can happen anywhere in the invocation, including startup or reporting, and can prevent recursion altogether.

|Build|Injected failures|Error status|Normal decisions|Mismatches|
|---|---:|---:|---:|---:|
|Unified-64|2211|2192|19|0|
|Unified-128|2211|2192|19|0|
|Native-256|1654|1640|14|0|

Of 6,076 failures, 6,024 produced the distinct error status. The remaining 52 decisions agreed with exhaustive evaluation over fourteen active positions. Returned SAT witnesses in those 52 replays were checked against the original clauses. This experiment does not identify why each normal return survived, cover every allocator or prove that Python handles each status correctly.

### 6. Remaining proof and replay

The next storage obligation is to derive the authorized write ranges and lifetime tokens from every reachable operation in the pinned program, including logging, scratch growth, external services, cleanup and unwinding. A source-level proof can rely on Study 32’s runtime contracts only after proving their preconditions. The public status and witness proof, termination and Paper 07 composition remain open.

The package uses release 222b00ff18b47cd07c0dc854ee6000e4b4829fc1 with the Study 33 matched Native source. Use Linux, Python 3, libz3.so.4 and g++ with C++17. Keep assertions enabled. Compare the outputs with proof.log, readonly.log, trace.log and alloc39.log. Allocation counts may vary by toolchain.

    sha256sum -c SHA256SUMS
    python3 -IB prove.py
    python3 -IB readonly.py
    python3 -IB audit.py
    bash alloc.sh
