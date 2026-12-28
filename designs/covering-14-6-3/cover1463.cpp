// C(14,6,3) = 25.  Manas Agarwal, with OpenAI Codex, 28 December 2026.
// Compile with c++ -std=c++17 -O3 cover1463.cpp -o cover1463
// No input files, external libraries or random choices.
// Each point of a link has a support: a 10-bit mask of the rows containing it.
// A family is the sorted list of these 13 masks, with repetitions.
#include <algorithm>
#include <array>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <set>
#include <stdexcept>
#include <vector>
using namespace std;

using Link = array<int,13>;
using Blocks = vector<int>;  // ordinary subsets stored as point masks
using Domain = set<Blocks>;
int weight(int a) { int n=0; for(;a;a&=a-1) ++n; return n; }
#define check(b) do { if(!(b)) { fprintf(stderr,"Check failed on line %d\n",__LINE__); exit(1); } } while(false)
vector<int> bits(int a) {
    vector<int> v;
    while(a) { int t=a&-a; v.push_back(t); a-=t; }
    return v;
}
bool again(vector<int>& a) { return next_permutation(a.begin(),a.end()); }

// Relabel two distinguished degree-three points, then all rows fixing them.
// All equivalent links have the same least representative.
Link normal(Link a) {
    Link best; best.fill(1024);
    for(int u:a) if(weight(u)==3) for(int v:a) if(weight(v)==3 && v!=u) {
        check(weight(u&v)==1);
        auto x=bits(u&~v), y=bits(v&~u), z=bits(1023^(u|v));
        do { do { do {
            int order[]={u&v,x[0],x[1],y[0],y[1],z[0],z[1],z[2],z[3],z[4]};
            Link b={};
            for(int i=0;i<13;++i) for(int j=0;j<10;++j)
                if(a[i]&order[j]) b[i]|=1<<j;
            sort(b.begin(),b.end());
            best=min(best,b);
        } while(again(z)); } while(again(y)); } while(again(x));
    }
    check(best[0]<1024);
    return best;
}
namespace catalogue {
    set<Link> all;
    int leaves=0;
    int kind[13], spare[5];
    Link a;
    // Lexicographic order on the eleven free columns, grouped by their
    // first five bits. Equal row prefixes are broken by a 1 before a 0.
    void fillColumn(int i,int total,int tied) {
        if(i==13) {
            check(total==0);
            int row[10]={};
            for(int j=0;j<10;++j) for(int p=0;p<13;++p)
                if(a[p]>>j&1) row[j]|=1<<p;
            for(int b:row) check(weight(b)==5);
            if(set<int>(row,row+10).size()!=10) return;
            for(int u=0;u<13;++u) for(int v=0;v<u;++v) check(a[u]&a[v]);
            ++leaves;
            all.insert(normal(a));
            return;
        }
        int available=0,forced=0;
        for(int b=0;b<5;++b) {
            if(spare[b]>0) available|=1<<b;
            if(spare[b]==13-i) forced|=1<<b;
        }
        int first=(i>2 && kind[i-1]==kind[i]) ? a[i-1]>>5 : 1;
        for(int w=available;w>=first;w=(w-1)&available) {
            if((w&forced)!=forced || (w&tied&~(w<<1))) continue;
            int d=weight(w);
            if(d+weight(kind[i])<3 || total-d<12-i+max(0,4-i)) continue;
            a[i]=(w<<5)|kind[i];
            bool ok=true;
            for(int j=0;j<i;++j) if(!(a[i]&a[j])) {ok=false;break;}
            if(!ok) continue;
            for(int j=0;j<5;++j) spare[j]-=(w>>j)&1;
            fillColumn(i+1,total-d,tied&~(w^(w<<1)));
            for(int j=0;j<5;++j) spare[j]+=(w>>j)&1;
        }
    }
    void run() {
        // Rows 0,1,2 contain point 0 and rows 0,3,4 contain point 1.
        // Each other point uses row 0 alone or one row of each of {1,2},
        // {3,4} among these five. Their 2 by 2 count matrix has margins 4.
        a[0]=7; a[1]=25;
        for(int q=0;q<=2;++q) {
            for(int i=2;i<13;++i)
                kind[i]=i<5?1 : i<5+q?10 : i<9?12 : i<13-q?18 : 20;
            for(int& r:spare) r=5;
            fillColumn(2,25,30);
        }
        printf("Completed labelings %d. Link types %zu.\n",leaves,all.size());
        for(const auto& L:all) {
            printf("Link");
            for(int m:L) printf(" %d",m);
            puts("");
        }
    }
}

// Glue a proposed link B at point y to the fixed link A at point x.
// In B, w represents x. First align the rows containing both points.
// Every remaining point has a membership signature on those rows.
// Match *all* pairs of equal signatures, retaining all bijections.
void extensions(const Link& A,int y,const Link& B,int w,Domain& out) {
    if(weight(B[w])!=weight(A[y])) return;
    auto commonA=bits(A[y]), commonB=bits(B[w]), fresh=bits(1023^B[w]);
    do {
        int signature[13]={},point[13]={};
        for(int i=0;i<13;++i) for(size_t j=0;j<commonB.size();++j)
            if(B[i]&commonB[j]) signature[i]|=commonA[j];
        auto assign=[&](auto&& self,int i,int free)->void {
            if(i==13) {
                Blocks result;
                for(int row:fresh) {
                    int block=1<<y;
                    for(int p=0;p<13;++p)
                        if(p!=w && (B[p]&row)) block|=1<<point[p];
                    check(weight(block)==6);
                    result.push_back(block);
                }
                sort(result.begin(),result.end());
                out.insert(result);
                return;
            }
            if(i==w) {self(self,i+1,free);return;}
            for(int v=0;v<13;++v)
                if((free>>v&1) && (A[y]&A[v])==signature[i]) {
                    point[i]=v;
                    self(self,i+1,free^(1<<v));
                }
        };
        assign(assign,0,8191^(1<<y));
    } while(again(commonA));
}
Blocks through(const Blocks& p,int z) {
    Blocks t;
    for(int r:p) if(r>>z&1) t.push_back(r);
    return t;
}

// If y and z are both tight, their lists of blocks on y,z avoiding x agree.
// Each candidate must have a partner in all but at most four other domains.
// We ignore the points of multiplicity three at x, which only weakens the test.
bool survives(const Link& A,const vector<Link>& allowed,size_t& start,size_t& finish) {
    vector<int> Y;
    Domain D[13];
    for(int y=0;y<13;++y) if(weight(A[y])>=4) {
        Y.push_back(y);
        for(auto& B:allowed) for(int w=0;w<13;++w) extensions(A,y,B,w,D[y]);
        start+=D[y].size();
    }
    check(Y.size()>4);
    while(true) {
        set<Blocks> index[13][13];
        for(int y:Y) for(auto& p:D[y]) for(int z:Y) if(z!=y)
            index[y][z].insert(through(p,z));
        bool changed=false;
        for(int y:Y) {
            for(auto it=D[y].begin();it!=D[y].end();) {
                int miss=0;
                for(int z:Y) if(z!=y && !index[z][y].count(through(*it,z))) ++miss;
                if(miss>4) {it=D[y].erase(it);changed=true;}
                else ++it;
            }
        }
        if(!changed) break;
    }
    int nonempty=0;
    for(int y:Y) {
        finish+=D[y].size();
        nonempty+=!D[y].empty();
    }
    return size_t(nonempty)+4>=Y.size();
}
void lower() {
    catalogue::run();
    vector<Link> L(catalogue::all.begin(),catalogue::all.end());
    check(!L.empty());
    for(int round=1;!L.empty();++round) {
        vector<Link> next;
        size_t in=0,out=0;
        for(auto& A:L) if(survives(A,L,in,out)) next.push_back(A);
        printf("Round %d. Types %zu -> %zu. Candidates %zu -> %zu.\n",
               round,L.size(),next.size(),in,out);
        fflush(stdout);
        check(next.size()<L.size());
        L.swap(next);
    }
    puts("No covering by 24 blocks.");
}

// The 25 blocks from the La Jolla Covering Repository, via Leaps in Bounds.
// https://github.com/daniel-munro/leaps-in-bounds/blob/main/certificates/covering-design/covering-design-14-6-3-upper-25.yml
void upper() {
    int data[25][6]={
        {1,2,3,4,5,6},{1,2,3,4,7,8},{1,2,3,4,9,10},{1,2,3,4,11,12},
        {1,2,3,4,13,14},{1,3,5,7,9,11},{1,3,5,7,10,12},{1,3,5,8,13,14},
        {1,3,6,7,13,14},{1,3,6,8,9,11},{1,3,6,8,10,12},{1,3,9,12,13,14},
        {1,3,10,11,13,14},{2,5,6,7,8,13},{2,5,6,9,10,14},{2,5,6,11,12,14},
        {2,7,8,9,10,14},{2,7,8,11,12,14},{2,9,10,11,12,13},{4,5,7,9,11,14},
        {4,5,8,9,12,13},{4,5,8,10,11,13},{4,6,7,9,12,13},{4,6,7,10,11,13},
        {4,6,8,10,12,14}
    };
    set<int> triple,blocks;
    for(auto& row:data) {
        int b=0;
        for(int v:row) {check(1<=v && v<=14); b|=1<<(v-1);}
        check(weight(b)==6);blocks.insert(b);
        for(int t=b;t;t=(t-1)&b) if(weight(t)==3) triple.insert(t);
    }
    check(blocks.size()==25 && triple.size()==364);
    puts("25 distinct blocks cover all 364 triples.");
}
int main() {
    upper();
    lower();
    puts("C(14,6,3) = 25.");
}
