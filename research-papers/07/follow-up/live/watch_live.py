"""Compare compiled LockLab Engine::add watch tables to signed-literal lists."""
import argparse
import ast
import hashlib
from itertools import combinations, islice, product
import json
from pathlib import Path
import subprocess
import tempfile
import zipfile

ARCHIVE = 'd3c34562b0e00f7309e036b250a384f2bc5bbdc177446845a2276565016e25b0'
UNIFIED = 'c6eea0fc3e2159e989cbefd6258c74bf14f62bff61553117bdf9d14655f3179b'
MATCHED = 'b7fae9d7d189f62185d297da02c849f9f06a7886d0fc80ad8d9c1428af828bce'
HEADER = 'f0dc15ad4a78d5c57185ee50a3471b099f0f8fe0b3bd1d9030fcd3901f4d191b'
EXAMPLE = [(-1,), (-2,), (-3,), (1, 2, 3)]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def matched_source(root):
    """Use the archive's source-generation statements before the shared-library build."""
    source = (root / 'variants.py').read_text()
    tree = ast.parse(source)
    funcs = {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}
    build = funcs['build']
    require(isinstance(build.body[-1], ast.With), 'Unrecognized build structure')
    # Only the generation prefix runs. The resulting C++ bytes must match Paper 7.
    scope = {'ROOT': root, 'ast': ast, 'm': 'matched'}
    prefix = ast.Module(body=[funcs['snippet'], *build.body[:-1]], type_ignores=[])
    exec(compile(prefix, 'pinned-variants-generator', 'exec'), scope)
    return scope['src'].encode()


DRIVER = r"""
#include "engine.cpp"
#include <iostream>
#include <stdexcept>
static_assert(WIDTH == CHECK_WIDTH);
using Reference = std::array<std::vector<Clause>, 2 * WIDTH>;
static void check(bool ok) {
    if (!ok) throw std::runtime_error("Watch audit mismatch");
}
static bool equal_row(Clause a, Clause b) {
    return a.m == b.m && a.bad == b.bad;
}
static B take_word() {
    B x = 0;
    for (int i=0; i<WIDTH/64; i++) {
        Word limb; check(bool(std::cin >> limb));
#ifdef CHECK_NATIVE
        x.d[i] = limb;
#else
        x |= B(limb) << (i * 64);
#endif
    }
    return x;
}
int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    Word batches=0, adds=0, entries=0, element_checks=0, snapshots=0;
    int size;
    while (std::cin >> size && size != -1) {
        check(size > 0 && size <= 96);
        Engine e; e.mode=COMBINED;
        Reference ref;
        std::vector<Clause> rows;
        auto inspect = [&]() {
            check(e.f.size()==rows.size());
            for (std::size_t i=0;i<rows.size();i++) check(equal_row(e.f[i],rows[i]));
            for (std::size_t addr=0;addr<ref.size();addr++) {
                const auto& got=e.watch[addr];
                const auto& expected=ref[addr];
                check(got.size()==expected.size());
                for (std::size_t j=0;j<got.size();j++) {
                    check(equal_row(got[j],expected[j]));
                    ++element_checks;
                }
            }
            ++snapshots;
        };
        inspect();
        for (int r=0; r<size; r++) {
            const B support=take_word(), bad=take_word();
            Clause c{support,bad};
            int count; check(bool(std::cin>>count));
            check(count>=0 && count<=3);
            rows.push_back(c);
            for (int j=0;j<count;j++) {
                int a; check(bool(std::cin>>a));
                check(a>=0 && a<2*WIDTH);
                ref[a].push_back(c);
                ++entries;
            }
            e.add(c);
            ++adds;
            inspect();
        }
        if (batches==0) {
            check(size==4 && entries==6);
            for (int i=0;i<2*WIDTH;i++) check(e.watch[i].size()==(i<6 ? 1u : 0u));
            // This is the original engine on the four illustrative rows only.
            check(!e.solve() && !e.found && e.stats[NODES]==0);
        }
        ++batches;
    }
    check(bool(std::cin) && size==-1);
    std::cout<<batches<<" "<<adds<<" "<<entries<<" "<<element_checks<<" "<<snapshots<<"\n";
}
"""


def supports(n):
    labels = range(1, n+1)
    yield from ((i,) for i in labels)
    yield from combinations(labels, 2)
    # Complete sign cubes over selected triples. Include every adjacent triple
    # and every triple made from a boundary label or a neighbor of one.
    landmarks = sorted({i for b in range(0, n+1, 64)
                        for i in (b-1, b, b+1, b+2) if 1 <= i <= n})
    triples = set(combinations(landmarks, 3))
    triples.update((i, i+1, i+2) for i in range(1, n-1))
    yield from sorted(triples)


def signed_rows(n):
    for group in supports(n):
        for signs in product((1,-1), repeat=len(group)):
            yield tuple(x*s for x,s in zip(group, signs))


def batches(n):
    yield EXAMPLE
    # Repeated rows interleaved with distinct rows sharing the same address.
    a = (-n, 1, -2)
    yield [(), a, (1,), (1, -2), a, a, (-2, 1, -n), (), (-1,), (n,), (-n,)]
    it = signed_rows(n)
    while block := list(islice(it, 96)):
        yield block


def write_panel(path, n):
    counts = [0]*4
    sizes = [0]*4
    keys = set()
    cold = adds = regs = comparisons = 0
    with path.open('w', encoding='ascii', newline='\n') as stream:
        for rows in batches(n):
            cold += 1
            prefix = 0
            print(len(rows), file=stream)
            for row in rows:
                k = len(row)
                require(k<=3 and len({abs(x) for x in row})==k, 'Invalid support')
                require(all(1<=abs(x)<=n for x in row), 'Out of range')
                support = sum(1 << (abs(x)-1) for x in row)
                bad = sum(1 << (-x-1) for x in row if x < 0)
                chunks = [(word >> offset) & ((1<<64)-1)
                          for word in (support,bad) for offset in range(0, n, 64)]
                # Reference addresses come from the signed literals themselves.
                slots = [2*(abs(x)-1) + int(x<0) for x in row]
                keys.update(slots)
                print(*chunks, k, *slots, file=stream)
                counts[k] += 1
                prefix += k
                comparisons += prefix
                regs += k
                adds += 1
        print(-1, file=stream)
    for support in supports(n):
        sizes[len(support)] += 1
    require(keys==set(range(2*n)), 'Missing address')
    return dict(cold_engines=cold, appends=adds, registrations=regs,
                watch_element_comparisons=comparisons, snapshots=cold+adds,
                bucket_comparisons=(cold+adds)*2*n,
                distinct_addresses=len(keys), appends_by_width=counts,
                distinct_signed_triples=8*sizes[3], distinct_signed_pairs=4*sizes[2],
                panel_sha256=sha(path.read_bytes()))


def verify(archive):
    raw = archive.read_bytes()
    require(sha(raw)==ARCHIVE, 'Expected the exact Paper 06 solver archive')
    result = dict(archive_sha256=ARCHIVE,
                  compiler=subprocess.check_output(['g++','--version'], text=True).splitlines()[0],
                  builds={})
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        with zipfile.ZipFile(archive) as z:
            for name in ['benchmarks/unified/locklab.cpp', 'solvers/engine/variants.py',
                         'solvers/engine/solver/locklab.cpp', 'solvers/engine/solver/bits.hpp',
                         'solvers/engine/legacy/pairpass.py']:
                z.extract(name, root)
        unified = (root/'benchmarks/unified/locklab.cpp').read_bytes()
        native = matched_source(root/'solvers/engine')
        header = (root/'solvers/engine/solver/bits.hpp').read_bytes()
        require([sha(x) for x in [unified,native,header]]==[UNIFIED,MATCHED,HEADER],
                'Unexpected compiled source')
        (root/'bits.hpp').write_bytes(header)
        (root/'watch.cpp').write_text(DRIVER)
        for n in (64,128,256):
            code = native if n==256 else unified
            (root/'engine.cpp').write_bytes(code)
            flags = {64:[],128:['-DWIDE'],256:['-march=native','-DIMPROVED=1','-DCHECK_NATIVE']}[n]
            cmd = ['g++','-std=c++17','-O3','-fPIC',f'-DCHECK_WIDTH={n}',*flags,
                   'watch.cpp','-o','watch']
            subprocess.run(cmd,cwd=root,check=True)
            panel = root/'rows.txt'
            entry = write_panel(panel,n)
            with panel.open('rb') as stream:
                rec = subprocess.check_output(['./watch'],stdin=stream,cwd=root).split()
            expected = [entry[k] for k in ('cold_engines','appends','registrations',
                                          'watch_element_comparisons','snapshots')]
            require(list(map(int,rec))==expected, 'Panel ingestion or count mismatch')
            entry.update(source_sha256=sha(code),flags=cmd[1:-3],
                         example=dict(watch_slots=[0,1,2,3,4,5],registrations=6,
                                      engine_return=False,main_nodes=0))
            if n==256:
                entry['bits_sha256']=sha(header)
            result['builds'][str(n)] = entry
    result['status']='pass'
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    report=verify(args.archive)
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+'\n')
    print('PASS: all ordered watch buckets matched after each append.')
