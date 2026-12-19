# Verification guide for Working Paper 05

Run `python3 -B verify.py` from the **parent directory** to run all four checks with Python 3.10 or later and a C++20 compiler. The runner uses `c++` by default and honors `CXX`. It compares each complete transcript, including the final `PASS` line. The commands below refer to individual checks in this directory.

## Fixed-cardinality spectrum

Run in this directory using Python 3.10 or later, with assertions enabled. The script uses the standard library and accepts no input.

```sh
python3 -B verify.py
```

The complete reference output in `expected.txt` ends in `PASS`.

### Exhaustive census

For each dimension n from 1 through 4, the script enumerates every nonempty labelled subset S of the binary vector space. It builds the direction space by spanning differences from one element of S, then tests each translation directly for preservation of S. The dimension difference is b. Within each fixed size M, the frequencies must sum to the corresponding binomial coefficient. The transcript prints only nonzero frequencies as `b:count`.

For every candidate b from 0 through n the check compares the observed frequency against the criterion of Theorem 2.

- A value of 0 occurs exactly for a power-of-two M.
- A value of 1 never occurs.
- For b at least 2, some integer u from 0 through the smaller of the two-adic valuation of M and n minus b must give a quotient M/2^u between b+1 and 2^b−1 inclusive, excluding 2^b−2.

The comparison covers 65,808 subsets, 30 size classes and 128 candidate triples. Exactly 39 triples occur and 89 are absent.

### Fixed examples

Variable x_i occupies bit i−1. For dimensions 3 through 10 the script evaluates the clauses `(x1 OR x2 OR xi)` for all i from 3 through n. Adding `(x1 OR x2 OR NOT x3)` removes exactly one assignment. The affine hull still has dimension n, while the period dimension changes from zero to n−2.

Two additional examples are the five-variable clauses `(x1 OR x2 OR x3)` and `(NOT x1 OR x4 OR x5)`, and the six-variable positive triples on disjoint supports. They give (M,b) equal to (24,5) and (49,6), respectively. The five-variable augmented core gives (24,2), illustrating two different values of b at the same n and M.

For each n from 6 through 10 the final family starts with the clauses `(x1 OR x2 OR xi)` for i from 3 through n−2 and the clause `(x1 OR x_{n−1} OR x_n)`. All supports contain x1 and no second variable is common to them all. Starting at h = 3, add the positive star clause at i = n−1 for h = 2 and the one at i = n for h = 1. Add `(x1 OR x2 OR NOT x3)` to that last formula for h = 0.

The script checks that h counts exactly the assignments with x1 and x2 both zero. Across the 20 examples, M = 11·2^(n−4)+h. For h in {1,2,3} the period is trivial and b = n. At h = 0 the period dimension is n−4 and b = 4.

At the same cardinality as h = 0, two further examples achieve b = n. Each edge ij specifies the clause `(x1 OR xi OR xj)`. In dimension 6 the edges are 23, 34, 45, 52 and 26. In dimension 7 they are 23, 24, 25, 36 and 37. The x1 = 0 slices have 12 and 24 assignments respectively, giving total counts 44 and 88. These examples show that the drop to b = 4 at h = 0 is specific to the preceding family.

These finite checks supplement the proof for general dimensions. The only Boolean evaluations are the listed examples.

## Connected unions of faces

Run `python3 -B face_census.py` and compare with `face_census.txt`. It is confined to cubes of dimensions 6, 7, and 8. One face is held fixed by symmetry. The program enumerates distinct forbidden sets of density at most 5/16 containing this face, then retains only those admitting a connected family covering all coordinates. It tests all possible translation periods directly. Each period lies in the forbidden set because the fixed face contains the origin. Counts are for sets with the specified starting face. Different formulas can produce a single union, and multiple labelled unions can belong to one symmetry class.

For n = 8 the script additionally lowers the model cutoff by three, from 176 to 173. The high-range totals are recorded separately. Besides the main table, it finds 15,360 connected unions at 173 models, and none at 174 or 175. Theorem 1 gives the general gap by a separate mathematical proof.

## Endpoint examples

Run `python3 -B examples.py` and compare with [examples.txt](examples.txt). This evaluates the two endpoint constructions on 8 through 12 variables, the disconnected example with 343 models, and the fixed-face incidence count at 341 models.

## Nine-variable census

Compile [census.cpp](census.cpp) using a C++20 compiler and compare with [census.txt](census.txt). The parent runner handles compilation automatically. To run this check on its own, use the following commands.

```sh
c++ -O3 -std=c++20 census.cpp -o census
./census
```

The program fixes one of the 672 possible forbidden faces in the nine-dimensional cube. It counts distinct unions containing that face and excluding at most 171 assignments. The three columns give all such unions, those admitting coverage of all nine variables, and those admitting a connected covering family. The last column includes 34,560 unions with 341 models and 540 with 352. Every intermediate entry is zero. Section 14 explains why the fixed face suffices.

The finite checks address only their stated dimensions and families. The proofs for unbounded dimensions appear in the paper.
