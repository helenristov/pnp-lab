// Optional CPython port of the fixed, published binary coverage checker.
// _binary_coverage.py + two_sat.py at 4436239. No general search code.
// The Python adapter delegates unsupported input back to the exact Python checker.
#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <algorithm>
#include <array>
#include <cstdlib>
#include <cstdint>
#include <memory>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>

namespace {
constexpr int MAX_N = 256, MAX_M = 100000, V = 2 * MAX_N;
using std::vector;
using Row = std::array<int,3>;  // zero padding after the last literal

struct Pair {
    int a, b;
    bool operator<(Pair p) const {
        // Tuple ordering, including () < (a,) and (a,) < (a,b).
        if (a != p.a) return !a || (p.a && a < p.a);
        if (b != p.b) return !b || (p.b && b < p.b);
        return false;
    }
    bool operator==(Pair p) const { return a == p.a && b == p.b; }
};
struct Source {
    Pair p;
    int i, j;  // 1-based. j=0 for a copied row.
    bool operator<(const Source &other) const {
        if (!(p == other.p)) return p < other.p;
        return std::make_tuple(j != 0, i, j) <
               std::make_tuple(other.j != 0, other.i, other.j);
    }
};
bool sequence(PyObject *p) { return PyList_CheckExact(p) || PyTuple_CheckExact(p); }
bool bounded(PyObject *obj, int limit, int &out) {
    if (!PyLong_CheckExact(obj)) return false;
    int overflow = 0;
    long value = PyLong_AsLongAndOverflow(obj, &overflow);
    if (overflow || value < -limit || value > limit) return false;
    out = static_cast<int>(value);
    return true;
}
bool read_rows(PyObject *input, int n, vector<Row> &out) {
    if (!sequence(input) || PySequence_Fast_GET_SIZE(input) > MAX_M) return false;
    int m = int(PySequence_Fast_GET_SIZE(input));
    // Avoid copying a pure binary input. The Python width path handles it.
    int first=0;
    while (first<m) {
        PyObject *r=PySequence_Fast_GET_ITEM(input,first);
        if (!sequence(r)) return false;
        if (PySequence_Fast_GET_SIZE(r)>2) break;
        ++first;
    }
    if (first==m) return false;
    out.reserve(m);
    for (int i=0; i<m; ++i) {
        auto *item = PySequence_Fast_GET_ITEM(input, i);
        if (!sequence(item) || PySequence_Fast_GET_SIZE(item) > 3) return false;
        int len = int(PySequence_Fast_GET_SIZE(item));
        Row r{};
        for (int j=0; j<len; ++j) {
            int x;
            if (!bounded(PySequence_Fast_GET_ITEM(item,j), n, x) || !x) return false;
            int k=j;
            while (k && std::abs(r[k-1]) > std::abs(x)) { r[k]=r[k-1]; --k; }
            if (k && std::abs(r[k-1]) == std::abs(x)) return false;
            r[k]=x;
        }
        out.push_back(r);
    }
    return true;
}

struct Candidate {
    vector<Source> clauses;
    vector<Row> pending;
    int direct = 0;
    explicit Candidate(const vector<Row> &rows) {
        // Same pairs as the three-record representation. One sortable
        // word per triple stores three variable IDs, the signs and row ID.
        // IDs fit in 9 bits, signs in 3 bits and row numbers in 17 bits.
        static_assert(MAX_N<512 && MAX_M<(1<<17));
        using Word = std::uint64_t;
        constexpr Word row_mask=(Word(1)<<17)-1;
        vector<Word> records;
        records.reserve(rows.size());
        int index = 0;
        for (auto [a,b,c] : rows) {
            ++index;
            if (!c) { clauses.push_back({{a,b},index,0}); continue; }
            Word ids=(Word(std::abs(a))<<18) | (Word(std::abs(b))<<9) | Word(std::abs(c));
            Word signs=(a<0) | ((b<0)<<1) | ((c<0)<<2);
            records.push_back((ids<<20) | (signs<<17) | Word(index));
        }
        std::sort(records.begin(), records.end());
        for (size_t start=0, end; start<records.size(); start=end) {
            Word ids=records[start]>>20;
            end=start+1;
            while (end<records.size() && (records[end]>>20)==ids) ++end;
            if (end==start+1) continue;
            // For each sign pattern retain its earliest source. Each
            // complementary pair is visited once, from its positive side.
            int parent[8]{};
            for (size_t k=start; k<end; ++k) {
                int signs=int((records[k]>>17)&7);
                if (!parent[signs]) parent[signs]=int(records[k]&row_mask);
            }
            for (int mask=0;mask<8;++mask) if (parent[mask]) {
                const auto [a,b,c]=rows[parent[mask]-1];
                for (int bit : {1,2,4}) if (!(mask & bit) && parent[mask|bit]) {
                    auto [i,j]=std::minmax(parent[mask], parent[mask|bit]);
                    Pair p = bit==1 ? Pair{b,c} : bit==2 ? Pair{a,c} : Pair{a,b};
                    clauses.push_back({p,i,j});
                }
            }
        }
        if (clauses.empty()) return;
        std::sort(clauses.begin(), clauses.end());
        auto stop=std::unique(clauses.begin(), clauses.end(),
                              [](const Source &s,const Source &t){return s.p==t.p;});
        clauses.erase(stop, clauses.end());
        auto has=[&](Pair p) {
            auto it=std::lower_bound(clauses.begin(),clauses.end(),p,
                                     [](const Source &s,Pair q){return s.p<q;});
            return it!=clauses.end() && it->p==p;
        };
        for (auto [a,b,c]:rows) if (c) {
            if (has({a,b}) || has({a,c}) || has({b,c})) ++direct;
            else pending.push_back({a,b,c});
        }
    }
};

// Match _compact and, for the base graph, two_sat._labels. Vertices for a
// query may include isolated variables. Only its Boolean decision is used.
struct Labels {
    int size=0;
    int original[MAX_N], position[MAX_N+1];
    Labels(const Candidate &c,int n,bool query) {
        unsigned char used[MAX_N+1]{};
        for (auto &s:c.clauses) { used[std::abs(s.p.a)]=2; used[std::abs(s.p.b)]=2; }
        for (auto &r:c.pending) for (int x:r) if (!used[std::abs(x)]) used[std::abs(x)]=1;
        size_t count=0,bits=0;
        for (int i=1;i<=n;++i) count += used[i]!=0;
        for (size_t m=c.clauses.size();m;m>>=1) ++bits;
        int need = (!query && count > c.clauses.size()*bits) ? 2 : 1;
        for (int i=1;i<=n;++i) if (used[i]>=need) {
            original[size]=i;
            position[i]=size++;
        }
    }
    int vertex(int x) const { return 2*position[std::abs(x)] + (x<0); }
};

struct Edge { int dest,next,number; };
struct Graph {
    int size, head[V], back[V], comp[V], components=0;
    vector<Edge> edges, reverse;
    void edge(int a,int b,int row) {
        edges.push_back({b,head[a],row}); head[a]=int(edges.size())-1;
        reverse.push_back({a,back[b],row}); back[b]=int(reverse.size())-1;
    }
    Graph(const Candidate &c, const Labels &labels, const Row *query=nullptr)
        :size(2*labels.size) {
        std::fill_n(head,size,-1);
        std::fill_n(back,size,-1);
        auto m=int(c.clauses.size());
        edges.reserve(2*m+3); reverse.reserve(2*m+3);
        // Prepend in reverse input order to reproduce Python adjacency order.
        if (query) for (int i=2;i>=0;--i) {
            int v=labels.vertex(-(*query)[i]);
            edge(v^1,v,m+1+i);
        }
        for (int i=m-1;i>=0;--i) {
            auto [a,b]=c.clauses[i].p;
            int x=labels.vertex(a),y=b?labels.vertex(b):x;
            if (x!=y) edge(y^1,x,i+1);
            edge(x^1,y,i+1);
        }
    }
    // Iterative Kosaraju with the same discovery and finishing order.
    int conflict() {
        int work[V],order[V],next[V],last=0;
        bool seen[V];
        std::fill_n(seen,size,false);
        std::copy_n(head,size,next);
        for (int root=0;root<size;++root) if (!seen[root]) {
            int top=0;
            work[top++]=root; seen[root]=true;
            while (top) {
                int v=work[top-1], k=next[v];
                if (k==-1) { order[last++]=v; --top; continue; }
                next[v]=edges[k].next;
                int w=edges[k].dest;
                if (!seen[w]) { seen[w]=true; work[top++]=w; }
            }
        }
        std::fill_n(comp,size,-1);
        while (last) {
            int root=order[--last];
            if (comp[root]>=0) continue;
            int top=0;
            comp[root]=components; work[top++]=root;
            while (top) {
                int v=work[--top];
                for(int k=back[v];k!=-1;k=reverse[k].next) {
                    int w=reverse[k].dest;
                    if (comp[w]<0) { comp[w]=components; work[top++]=w; }
                }
            }
            ++components;
        }
        for (int i=0;i<size;i+=2) if (comp[i]==comp[i+1]) return i/2;
        return -1;
    }
    vector<int> path(int start, int end) const {
        int parent[V],number[V],work[V],top=0;
        std::fill_n(parent,size,-1);
        work[top++]=start; parent[start]=start;
        while (top && parent[end]<0) {
            int v=work[--top];
            for (int k=head[v];k!=-1;k=edges[k].next) {
                auto e=edges[k];
                if (parent[e.dest]<0) {
                    parent[e.dest]=v; number[e.dest]=e.number;
                    work[top++]=e.dest;
                }
            }
        }
        if (parent[end]<0) throw std::logic_error("Missing SCC path");
        vector<int> result;
        for (int i=end;i!=start;i=parent[i]) result.push_back(number[i]);
        std::reverse(result.begin(),result.end());
        return result;
    }
};

// Python result construction. Owned references survive exceptions.
struct Error {};
struct Decref { void operator()(PyObject* p) const { Py_XDECREF(p); } };
using Ref=std::unique_ptr<PyObject,Decref>;
Ref own(PyObject *p) {
    if (!p) throw Error{};
    return Ref(p);
}
void put(Ref &dest, const char *key, const Ref &value) {
    if (PyDict_SetItemString(dest.get(),key,value.get())<0) throw Error{};
}
Ref integer(int x) { return own(PyLong_FromLong(x)); }
Ref pathlist(const vector<int> &path) {
    Ref out=own(PyList_New(path.size()));
    for (size_t i=0;i<path.size();++i)
        PyList_SET_ITEM(out.get(),i,integer(path[i]).release());
    return out;
}
Ref details(const Candidate &c, int checks) {
    auto clauses=own(PyList_New(c.clauses.size()));
    auto sources=own(PyList_New(c.clauses.size()));
    for (size_t k=0;k<c.clauses.size();++k) {
        const auto &s=c.clauses[k];
        int a=s.p.a,b=s.p.b;
        auto row=own(PyTuple_New(b?2:a?1:0));
        if (a) PyTuple_SET_ITEM(row.get(),0,integer(a).release());
        if (b) PyTuple_SET_ITEM(row.get(),1,integer(b).release());
        auto src=own(PyList_New(s.j?2:1));
        PyList_SET_ITEM(src.get(),0,integer(s.i).release());
        if (s.j) PyList_SET_ITEM(src.get(),1,integer(s.j).release());
        PyList_SET_ITEM(clauses.get(),k,row.release());
        PyList_SET_ITEM(sources.get(),k,src.release());
    }
    return own(Py_BuildValue("{s:s,s:i,s:i,s:i,s:O,s:O}",
        "method",c.pending.empty()?"direct":"implication","direct",c.direct,
        "uncovered",int(c.pending.size()),"checks",checks,
        "clauses",clauses.get(),"sources",sources.get()));
}

PyObject *run(int n, const vector<Row> &rows, bool decision) {
    Candidate c(rows);
    // No short rows or derived clauses. The first triple has distinct
    // variables so its three negated units are consistent in an empty base.
    // This is exactly the first failed implication test. Never answer SAT here.
    if (c.clauses.empty()) Py_RETURN_NONE;
    bool empty=!c.clauses.empty() && !c.clauses[0].p.a;
    Labels labels(c,n,false);
    // An empty clause always sorts first. It requires no graph.
    std::unique_ptr<Graph> g;
    int conflict=-1;
    if (!empty) {
        g=std::make_unique<Graph>(c,labels);
        conflict=g->conflict();
    }
    const bool sat=!empty && conflict<0;
    int checks=0;
    if (sat && !c.pending.empty()) {
        Labels all(c,n,true);
        for (const Row &r:c.pending) {
            ++checks;
            Graph test(c,all,&r);
            if (test.conflict()<0) Py_RETURN_NONE; // reject only this candidate
        }
    }
    auto info=own(Py_BuildValue("{s:s,s:i,s:i,s:i}",
        "algorithm","2-SAT","vertices",g?g->size:0,
        "edges",g?int(g->edges.size()):0,"components",g?g->components:0));
    Ref key=own(Py_NewRef(Py_None));
    if (empty) {
        put(info,"certificate",own(Py_BuildValue("{s:i}","empty_clause",1)));
    } else if (!decision && !sat) {
        int v=2*conflict;
        auto forward=pathlist(g->path(v,v+1));
        auto back=pathlist(g->path(v+1,v));
        put(info,"certificate",own(Py_BuildValue("{s:i,s:O,s:O}",
            "variable",labels.original[conflict],"to_negative",forward.get(),
            "to_positive",back.get())));
    } else if (!decision) {
        std::string bits(n,'0');
        for (int i=0;i<labels.size;++i) if (g->comp[2*i]>g->comp[2*i+1])
            bits[labels.original[i]-1]='1';
        auto holds=[&](int x) {
            return x && ((bits[std::abs(x)-1]=='1')==(x>0));
        };
        for (auto &s:c.clauses)
            if (!holds(s.p.a) && !holds(s.p.b))
                throw std::logic_error("Bad binary witness");
        for (auto [a,b,d]:rows)
            if (!holds(a) && !holds(b) && !holds(d))
                throw std::logic_error("Bad input witness");
        key=own(PyUnicode_FromStringAndSize(bits.data(),n));
    }
    auto answer=own(Py_BuildValue("{s:s,s:O,s:O}","status",sat?"SAT":"UNSAT",
                                  "key",key.get(),"two_sat",info.get()));
    if (!decision) put(answer,"coverage",details(c,checks));
    return answer.release();
}
PyObject *certify(PyObject *, PyObject *args) {
    PyObject *nobj,*input,*decision;
    if (!PyArg_UnpackTuple(args,"certify",3,3,&nobj,&input,&decision)) return nullptr;
    try {
        int n;
        vector<Row> rows;
        if (!PyBool_Check(decision) || !bounded(nobj,MAX_N,n) || n<3 ||
            !read_rows(input,n,rows)) {
            if (PyErr_Occurred()) return nullptr;
            Py_RETURN_NOTIMPLEMENTED;
        }
        return run(n,rows,decision==Py_True);
    } catch (const Error &) {
        return nullptr;
    } catch (const std::bad_alloc &) {
        return PyErr_NoMemory();
    } catch (const std::exception &exc) {
        PyErr_SetString(PyExc_RuntimeError,exc.what());
        return nullptr;
    }
}
PyMethodDef methods[]={{"certify",certify,METH_VARARGS,"Port of the Paper 06 checker."},
                       {nullptr,nullptr,0,nullptr}};
PyModuleDef module={PyModuleDef_HEAD_INIT,"_certfast",nullptr,-1,methods,
                     nullptr,nullptr,nullptr,nullptr};
}  // namespace
PyMODINIT_FUNC PyInit__certfast() { return PyModule_Create(&module); }
