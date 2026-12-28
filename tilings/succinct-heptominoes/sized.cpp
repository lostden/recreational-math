// Minimum area with the most efficient piece, the most prolific piece,
// or any one of the 80 largest pieces. Run after pieces.cpp.
// Manas Agarwal with OpenAI Codex. MIT license. Requires C++20.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <stdexcept>
#include <vector>
using namespace std;
using U=uint64_t;
using B=unsigned __int128;
constexpr B all=(B(1)<<108)-1;
int bits(B v){return popcount(U(v))+popcount(U(v>>64));}
int first(B v){return U(v)?countr_zero(U(v)):64+countr_zero(U(v>>64));}
struct Piece{B m;int n;};
using V=vector<Piece>;
V path,sol;
int target;
U calls;

void record(int c){
    if(c<target){target=c;sol=path;}
}
void visit(const V& rows,B needs,int cost){
    ++calls;
    if(rows.empty()){record(cost+7*bits(needs));return;}
    B active=0;
    int counts[108]={};
    for(auto r:rows){
        active|=r.m;
        for(B m=r.m;m;m&=m-1)++counts[first(m)];
    }
    cost+=7*bits(needs^active);
    if(cost>=target)return;
    // Split each cost equally to bound singleton prices, then increase
    // them in turn, without exceeding any residual piece cost.
    constexpr int scale=256;
    int price[108],raise[108],lower=0;
    for(B m=active;m;m&=m-1)price[first(m)]=7*scale;
    for(auto r:rows){
        int maxp=r.n*scale/bits(r.m);
        for(B m=r.m;m;m&=m-1){
            int j=first(m);
            price[j]=min(price[j],maxp);
        }
    }
    for(B m=active;m;m&=m-1)raise[first(m)]=7*scale-price[first(m)];
    for(auto r:rows){
        int d=r.n*scale;
        for(B m=r.m;m;m&=m-1)d-=price[first(m)];
        for(B m=r.m;m;m&=m-1){
            int j=first(m);
            raise[j]=min(d,raise[j]);
            d-=raise[j];
        }
    }
    for(B m=active;m;m&=m-1)lower+=price[first(m)]+raise[first(m)];
    if(lower>(target-cost-1)*scale)return;
    int j=int(max_element(counts,counts+108)-counts);
    if(counts[j]==1){
        // Lists are mutually disjoint. Each costs at most as much as
        // covering its members separately, checked when reading the file.
        int n=int(path.size());
        for(auto r:rows){path.push_back(r);cost+=r.n;}
        record(cost);path.resize(n);return;
    }
    V yes,no,sub;
    for(auto r:rows)(r.m>>j&1?yes:no).push_back(r);
    for(auto r:yes){
        sub.clear();
        for(auto p:no)if(!(p.m&r.m))sub.push_back(p);
        path.push_back(r);
        visit(sub,active^r.m,cost+r.n);
        path.pop_back();
    }
    visit(no,active^(B(1)<<j),cost+7);
}

int main(){
    ifstream in("pieces.dat",ios::binary);
    U v[3];
    V raw;
    raw.reserve(3942974);
    array<map<B,int>,3> choices;
    int big=0;
    while(in.read(reinterpret_cast<char*>(v),sizeof v)){
        B m=B(v[1])<<64|v[0];
        int n=int(v[2]);
        if(!m||(m&~all)||n<7||n>31||n>7*bits(m))throw runtime_error("bad piece");
        if(n>7)raw.push_back({m,n});
        if(n==31){choices[0][m]=n;big++;}
        if(bits(m)==65)choices[1][m]=n;
        if(3*bits(m)==11*n)choices[2][m]=n;
    }
    if(!in.eof()||in.gcount()!=0||raw.size()!=3942974-108||big!=80||
       choices[1].size()!=1||choices[2].size()!=1)throw runtime_error("input");
    for(auto& q:choices){
        calls=0;
        target=757;
        sol.clear();
        for(auto [m,n]:q){
            path={{m,n}};
            map<B,int> cheap;
            for(auto r:raw)if(!(r.m&m)){
                auto p=cheap.emplace(r.m,r.n).first;
                p->second=min(p->second,r.n);
            }
            V rows;
            for(auto [u,d]:cheap)rows.push_back({u,d});
            sort(rows.begin(),rows.end(),[](Piece a,Piece b){
                return a.n*bits(b.m)<b.n*bits(a.m);
            });
            visit(rows,all^m,n);
        }
        if(sol.empty())throw runtime_error("no answer");
        cout<<q.size()<<" first masks, minimum "<<target<<", nodes "<<calls<<endl;
        B avail=all;
        int check=0;
        for(auto r:sol){
            if((avail&r.m)!=r.m)throw runtime_error("overlap");
            check+=r.n;avail^=r.m;
            cout<<r.n<<" "<<U(r.m>>64)<<" "<<U(r.m)<<endl;
        }
        if(check+7*bits(avail)!=target)throw runtime_error("total");
        cout<<bits(avail)<<" more singletons"<<endl;
    }
}
