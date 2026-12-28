// Solutions to Alexandre Muñiz's pentaedge puzzles, Problems 22 to 24.
// Manas Agarwal with OpenAI Codex, 2026. MIT license.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using Mask=uint64_t;
using Ids=vector<int>;
struct Piece {Mask m;int t,v;};
vector<Piece> p;
constexpr int full=4095;
int bit(int i){return 1<<p[i].t;}
uint64_t nodes=0;
void answer(const Ids& ids,int no){
    if(ids.size()!=12)throw runtime_error("length");
    int ts=0;
    for(int i:ids){
        cout<<no<<" "<<char(65+p[i].t)<<" "<<p[i].m<<"\n";
        ts|=bit(i);
    }
    if(ts!=full)throw runtime_error("types");
    cout<<flush;
}
struct Pair{
    unsigned m;
    int t,i,j;
    bool operator<(const Pair& r)const{return m<r.m;}
};
vector<Pair> partners;
bool board22(int want,Ids& result,bool star){
    // Each colour is two vertex-disjoint graphs. Use the star in the first
    // board; choose any rare type to start the second one.
    int t=star?9:11;
    if(!(want>>t&1))for(t=11;t>=0;t--)if(want>>t&1)break;
    Ids start;
    int starID=-1;
    for(int i=0;i<int(partners.size());i++){
        auto q=partners[i];if(q.t&~want || !(q.t>>t&1))continue;
        if(star){
            int a=p[q.i].t==9?q.i:q.j;
            if(starID<0)starID=a;
            if(starID!=a)continue; // vertex transitivity
        }
        start.push_back(i);
    }
    auto fit=[&](int i,int depth){
        auto a=partners[i];
        unsigned open=((1u<<30)-1)^a.m;
        unsigned b=open&-open;
        for(auto &d:partners){
            if(!(b&d.m)||d.t&~want||(d.t&a.t)||(d.m&a.m))continue;
            unsigned c=open^d.m;
            auto it=lower_bound(partners.begin(),partners.end(),Pair{c,0,0,0});
            for(;it!=partners.end()&&it->m==c;++it){
                if(it->t&~want||it->t&(a.t|d.t))continue;
                int types=a.t|d.t|it->t;
                Ids rest;
                if(depth==0&&!board22(full^types,rest,false))continue;
                result={a.i,a.j,d.i,d.j,it->i,it->j};
                result.insert(result.end(),rest.begin(),rest.end());
                return true;
            }
        }
        return false;
    };
    // On the second icosahedron the six types are fixed. First reduce the
    // pair list to that set, so a typical trial only uses a few hundred rows.
    if(star){
        for(int i:start)if(fit(i,0))return true;
    }else{
        static vector<bool> bad(4096);
        if(bad[want])return false;
        Ids shortList;
        for(int k=0;k<int(partners.size());k++)if(!(partners[k].t&~want))shortList.push_back(k);
        for(int i:start){
            auto a=partners[i];unsigned open=((1u<<30)-1)^a.m;
            unsigned b=open&-open;
            for(int k:shortList){
                auto d=partners[k];if(!(d.m&b)||d.t&a.t||d.m&a.m)continue;
                unsigned c=open^d.m;
                auto it=lower_bound(partners.begin(),partners.end(),Pair{c,0,0,0});
                for(;it!=partners.end()&&it->m==c;++it)if((it->t^a.t^d.t)==want){
                    result={a.i,a.j,d.i,d.j,it->i,it->j};
                    return true;
                }
            }
        }
        bad[want]=true;
    }
    return false;
}
void solve22(){
    for(int i=0;i<int(p.size());i++)for(int j=0;j<i;j++){
        if(p[i].t==p[j].t||p[i].v&p[j].v)continue;
        partners.push_back({unsigned(p[i].m|p[j].m),bit(i)|bit(j),i,j});
    }
    sort(partners.begin(),partners.end());
    cerr<<"disjoint pairs "<<partners.size()<<endl;
    Ids result;
    if(board22(full,result,true))answer(result,22);
    else cerr<<"No solution"<<endl;
}
Ids triples[4096];
uint64_t multiplicity[4096],partitions=0,labellings=0;
Ids sol23;
void join23(int free,Ids& chosen,uint64_t product){
    if(!free){
        ++partitions;labellings+=product;
        if(sol23.empty())sol23=chosen;
        return;
    }
    int fixed=free&-free;
    for(int t=free;t;t=(t-1)&free){
        if(!(t&fixed)||triples[t].empty())continue;
        chosen.insert(chosen.end(),triples[t].begin(),triples[t].end());
        join23(free^t,chosen,product*multiplicity[t]);
        chosen.resize(chosen.size()-3);
    }
}
void solve23(){
    Ids indices(1<<15,-1);
    for(int i=0;i<int(p.size());i++)indices[p[i].m]=i;
    for(int i=0;i<int(p.size());i++)for(int j=0;j<i;j++){
        if(p[i].t==p[j].t||p[i].m&p[j].m)continue;
        int k=indices[32767^(p[i].m|p[j].m)];
        if(k<0||k>=j||p[k].t==p[i].t||p[k].t==p[j].t)continue;
        int t=bit(i)|bit(j)|bit(k);
        triples[t]={k,j,i};multiplicity[t]++;
    }
    Ids path;join23(full,path,1);
    cerr<<"types "<<count_if(triples,triples+4096,[](auto&t){return !t.empty();})
        <<" one board "<<accumulate(multiplicity,multiplicity+4096,uint64_t(0))
        <<" groups "<<partitions<<" distinctly placed on four named boards "<<24*labellings<<endl;
    answer(sol23,23);
}
constexpr Mask board=(Mask(1)<<60)-1;
struct Contacts{Mask adj[60];};
vector<Ids> rings;
bool separate(Contacts& c,int i,Mask free){
    // At each vertex, other pentaedges cannot use two different gaps
    // between the ends belonging to this pentaedge.
    Mask m=p[i].m;
    for(auto &r:rings){
        int start=-1,n=r.size();
        for(int k=0;k<n;k++)if(m>>r[k]&1){start=k;break;}
        if(start<0)continue;
        Mask whole=0;for(int a:r)whole|=Mask(1)<<a;
        Mask gap=0;
        for(int j=1;j<=n;j++){
            int e=r[(start+j)%n];
            if(m>>e&1){
                for(Mask b=gap;b;b&=b-1)c.adj[countr_zero(b)]&=~(whole^gap);
                gap=0;
            }else gap|=Mask(1)<<e;
        }
    }
    // Every component among the remaining edges needs a multiple of 5.
    while(free){
        Mask seen=0,q=free&-free;
        while(q){
            int e=countr_zero(q);
            seen|=Mask(1)<<e;q&=q-1;
            q|=c.adj[e]&free&~seen;
        }
        if(popcount(seen)%5)return false;
        free^=seen;
    }
    return true;
}
Mask common[60];
bool compatible(int i,const Contacts& c){
    Mask m=p[i].m;
    for(Mask v=m;v;v&=v-1){
        int e=countr_zero(v);
        if((common[e]&~c.adj[e])&m)return false;
    }
    return true;
}
Ids sol;
bool tile(const Ids& choices,Mask free,int need,const Contacts& c){
    if(!need)return !free;
    if(++nodes%100000==0)cerr<<"nodes "<<nodes<<" depth "<<sol.size()<<endl;
    int edge[60]={},types[12]={};
    for(int i:choices){
        ++types[p[i].t];
        for(Mask v=p[i].m;v;v&=v-1)++edge[countr_zero(v)];
    }
    int pivot=-1,best=100000000;
    for(int t:{7,10,11,9,8,6,4,3,5,0,1,2})if(need>>t&1){
        if(!types[t])return false;
        if(types[t]<best){best=types[t];pivot=60+t;}
    }
    for(Mask v=free;v;v&=v-1){
        int e=countr_zero(v);
        if(!edge[e])return false;
        if(edge[e]<best){best=edge[e];pivot=e;}
    }
    if(need>>7&1)pivot=67;
    else if(need>>10&1)pivot=70;
    Ids sub;
    for(int i:choices){
        if(pivot>=60?p[i].t!=pivot-60:!(p[i].m>>pivot&1))continue;
        Contacts d=c;
        Mask left=free^p[i].m;
        if(!separate(d,i,left))continue;
        sub.clear();
        for(int j:choices)if(!(p[i].m&p[j].m)&&p[i].t!=p[j].t&&compatible(j,d))sub.push_back(j);
        sol.push_back(i);
        if(tile(sub,left,need^bit(i),d))return true;
        sol.pop_back();
    }
    return false;
}
void solve24(ifstream& f){
    Contacts c{};
    for(int i=0;i<22;i++){
        int k;if(!(f>>k))throw runtime_error("bad rotation");
        Ids r(k);Mask m=0;for(int &a:r){f>>a;m|=Mask(1)<<a;}
        for(int a:r)c.adj[a]|=m;
        rings.push_back(r);
    }
    copy(c.adj,c.adj+60,common);
    Ids choices;
    for(int i=0;i<int(p.size());i++){
        auto d=c;
        if(separate(d,i,board^p[i].m))choices.push_back(i);
    }
    cerr<<"compatible "<<choices.size()<<endl;
    if(tile(choices,board,full,c)){cerr<<"found after "<<nodes<<" nodes"<<endl;answer(sol,24);}
    else cerr<<"none after "<<nodes<<endl;
}
int main(int argc,char**argv){
    if(argc!=2)return 1;
    int no=atoi(argv[1]);ifstream f("p"+to_string(no)+".dat");
    int n;if(!(f>>n))return 1;
    p.resize(n);for(auto&r:p)f>>r.m>>r.t>>r.v;
    if(no==22)solve22();else if(no==23)solve23();else if(no==24)solve24(f);
}
