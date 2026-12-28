// Finite enumeration of unions of codimension-three faces in the 9-cube.
// No input files. Every equality used to merge unions compares all 512 bits.
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <map>
#include <stdexcept>
#include <unordered_set>
#include <vector>
using Word = std::uint64_t;
using Mask = std::array<Word,8>;
struct Hash {
    std::size_t operator()(const Mask& a) const noexcept {
        Word h = 0;
        for (Word x:a) h ^= x + 0x9e3779b97f4a7c15ULL + (h<<6) + (h>>2);
        return h;
    }
};
struct Face {unsigned support; Mask bits{};};
struct Tally {long long total=0, covered=0, connected=0;};
int weight(const Mask& d) {
    int c=0;
    for (auto x:d) c+=std::popcount(x);
    return c;
}
bool inside(const Mask& f, const Mask& d) {
    for (int j=0;j<8;j++) if (f[j] & ~d[j]) return false;
    return true;
}
void check(bool b) { if (!b) throw std::runtime_error("census invariant failed"); }
int main() {
    // Faces are specified by a set of three fixed bits and their values.
    std::vector<Face> faces;
    for (unsigned s=0;s<512;s++) if(std::popcount(s)==3) {
        for(unsigned v=0;v<512;v++) if((v & s)==v) {
            Face f{s,{}};
            for(unsigned p=0;p<512;p++) if((p & s)==v)
                f.bits[p/64] |= Word(1) << (p%64);
            check(weight(f.bits)==64);
            faces.push_back(f);
        }
    }
    check(faces.size()==672 && faces.front().support==7);
    const Mask anchor=faces.front().bits; // x1=x2=x3=0
    std::unordered_set<Mask,Hash> seen;
    std::vector<Mask> unions{anchor};
    seen.insert(anchor);
    for(const auto& f:faces) {
        const auto before = unions.size();
        for(std::size_t i=0;i<before;i++) {
            Mask next{};
            for(int j=0;j<8;j++) next[j]=unions[i][j] | f.bits[j];
            if(weight(next)<=171 && seen.insert(next).second) unions.push_back(next);
        }
    }
    check(seen.size()==unions.size());
    std::map<int,Tally> rows;
    std::vector<unsigned> supports;
    for(const auto& d:unions) {
        check(inside(anchor,d) && weight(d)<=171);
        // Every face within d can be used at the same time. Record the
        // maximal incidence graph, including logically redundant clauses.
        unsigned cover=0;
        supports.clear();
        for(const auto& f:faces) if(inside(f.bits,d)) {
            supports.push_back(f.support);
            cover |= f.support;
        }
        Tally& row=rows[512-weight(d)];
        ++row.total;
        if(cover!=511) continue;
        ++row.covered;
        unsigned old=0, hit=7;
        while(old!=hit) {
            old=hit;
            for(unsigned s:supports) if(s & hit) hit|=s;
        }
        if(hit==511) ++row.connected;
    }
    std::cout<<"Faces "<<faces.size()<<"\nAnchored unions "<<unions.size()
             <<"\nModels  All_anchored  Cover_all_9  Connected_all_9\n";
    long long total=0, connected=0;
    for(int m=341;m<=448;m++) {
        auto t=rows[m];
        if(t.total || m<=352)
            std::cout<<m<<" "<<t.total<<" "<<t.covered<<" "<<t.connected<<"\n";
        total+=t.total;
        connected+=t.connected;
    }
    std::cout<<"Connected total "<<connected<<"\n";
    check(total==static_cast<long long>(unions.size()));
    check(rows[341].connected>0 && rows[352].connected>0 && rows[343].covered>0);
    for (int m=342;m<=351;m++) check(rows[m].connected==0);
    std::cout<<"PASS\n";
}
