// Noncrossing tilings of Alexandre Muñiz's triangulated cube.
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
bool reduced;
vector<Mask> targets;
uint64_t solutions=0;
void tile(const Ids& choices,Mask free,int need,const Contacts& c){
    if(!need){if(free)throw runtime_error("missing edge");++solutions;return;}
    if(++nodes%1000000==0)cerr<<"nodes "<<nodes<<" solutions "<<solutions<<" depth "<<sol.size()<<endl;
    if(choices.size()<size_t(popcount(unsigned(need))))return;
    if(reduced && popcount(unsigned(need))==2){
        int st=need&-need;
        for(int i:choices)if(bit(i)==st){
            Mask m=free^p[i].m;
            for(int j:choices)if(p[j].m==m&&bit(j)!=st){
                Contacts d=c;
                if(separate(d,i,m)&&compatible(j,d))++solutions;
            }
        }
        return;
    }
    int edge[60]={},types[12]={};
    for(int i:choices){
        ++types[p[i].t];
        for(Mask v=p[i].m;v;v&=v-1)++edge[countr_zero(v)];
    }
    int pivot=-1,best=100000000;
    for(int t:{7,10,11,9,8,6,4,3,5,0,1,2})if(need>>t&1){
        if(!types[t])return;
        if(types[t]<best){best=types[t];pivot=60+t;}
    }
    for(Mask v=free;v;v&=v-1){
        int e=countr_zero(v);
        if(!edge[e])return;
        if(edge[e]<best){best=edge[e];pivot=e;}
    }
    if(need>>7&1)pivot=67;
    else if(need>>10&1)pivot=70;
    Ids sub;
    for(int i:choices){
        if(pivot>=60?p[i].t!=pivot-60:!(p[i].m>>pivot&1))continue;
        if(reduced && need==full && find(targets.begin(),targets.end(),p[i].m)==targets.end())continue;
        if(need==full)cerr<<"H "<<i<<" after "<<solutions<<" solutions "<<nodes<<" nodes"<<endl;
        auto prev=solutions;
        Contacts d=c;
        Mask left=free^p[i].m;
        if(!separate(d,i,left))continue;
        sub.clear();
        for(int j:choices)if(!(p[i].m&p[j].m)&&p[i].t!=p[j].t&&compatible(j,d))sub.push_back(j);
        sol.push_back(i);
        tile(sub,left,need^bit(i),d);
        sol.pop_back();
        if(need==full)cout<<p[i].m<<" "<<solutions-prev<<endl;
    }
    return;
}
void solve24(ifstream& f){
    ifstream keep("representatives.dat");
    Mask m;int size;
    while(keep>>m>>size){if(size!=16)throw runtime_error("stabilizer");targets.push_back(m);}
    if(reduced && targets.size()!=4)throw runtime_error("representatives");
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
    tile(choices,board,full,c);
    cerr<<"done "<<solutions<<" after "<<nodes<<endl;
}
int main(int argc,char**argv){
    reduced=argc==1;
    if(argc>2||(!reduced && string(argv[1])!="full"))return 1;
    ifstream f("p24.dat");
    int n;if(!(f>>n))return 1;
    p.resize(n);for(auto&r:p)f>>r.m>>r.t>>r.v;
    solve24(f);
}
