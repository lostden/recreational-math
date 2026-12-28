// Mike Keith's prime islands, Prime Puzzles problem 74.
// Manas Agarwal with OpenAI Codex.
// c++ -std=c++17 -O3 islands.cpp -lprimesieve -o islands
// ./islands ORDER FIRST_ODD [SIEVE_DEPTH=1] [LEAF_ORDER=8] [REPORT_FROM=12]
// For sieve depth > 1 use FIRST_ODD=1. Labels then start after 1 at
// the first integer coprime to all the primes removed, as in question 3.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>
#include <primesieve.hpp>
using namespace std;
using U=uint64_t;
using Clock=chrono::steady_clock;
struct Position{int x,y;};
Position xy(int order,U d){
    int x=0,y=0;
    for(int l=1;l<(1<<order);l*=2,d/=4){
        int a=(d/2)%2,b=(d^a)%2;
        if(!b){if(a){x=l-1-x;y=l-1-y;}swap(x,y);}
        x+=l*a;y+=l*b;
    }
    return {x,y};
}
struct Input{
    U start,next,label,seen=0,period=1,phi=0;
    int depth;
    vector<int> rank;
    primesieve::iterator it;
    Input(U first,int m):start(first),depth(m){
        if(!first||!(first&1)||m<1||m>8||(m>1&&first!=1))throw runtime_error("Label parameters");
        int p[]={2,3,5,7,11,13,17,19};
        if(m>1){
            for(int i=0;i<m;i++)period*=p[i];
            rank.resize(period);
            for(U a=1;a<period;a++)rank[a]=rank[a-1]+(gcd(a,period)==1);
            phi=rank.back();
        }
        it.jump_to(max<U>(first,p[m-1]+1));
        read();
    }
    void read(){
        label=it.next_prime();
        if(depth==1)next=(label-start)/2;
        else next=(label/period)*phi+rank[label%period]-2;
    }
    void pop(){seen++;read();}
};
struct Item{
    U cells,first;
};
enum{LEFT,RIGHT,BOTTOM,TOP};
struct Edge{
    array<vector<int>,4> at;
    vector<Item> items;
    Edge(int width=0){for(auto& e:at)e.assign(width,-1);}
};
struct Report{
    vector<U> count;
    U largest=0,seed=0,total=0,threshold;
    vector<Item> big;
    Report(U t):threshold(t){}
    void add(Item c){
        if(c.cells>=count.size())count.resize(c.cells+1);
        count[c.cells]++;total+=c.cells;
        if(c.cells>=threshold)big.push_back(c);
        if(c.cells>largest){largest=c.cells;seed=c.first;}
    }
};
struct Program{
    int n,leaf,s,pitch;
    Input in;
    Clock::time_point start=Clock::now();
    Report closed;
    vector<int> where[8],inv[8],list,Q;
    vector<unsigned char> flags,perimeter;
    U leaves=0;
    double elapsed()const{return chrono::duration<double>(Clock::now()-start).count();}
    Program(int order,U odd,int m,int small,int detail):n(order),leaf(min(order,small)),s(1<<leaf),pitch(s+2),in(odd,m),closed(detail){
        if(n<1||n>22||small<2||small>10)throw runtime_error("Order");
        flags.resize(pitch*pitch);perimeter.resize(pitch*pitch);
        for(int i=1;i<=s;i++)perimeter[i*pitch+1]=perimeter[i*pitch+s]=perimeter[pitch+i]=perimeter[s*pitch+i]=1;
        for(int t=0;t<8;t++){
            inv[t].resize(pitch*pitch,-1);where[t].resize(s*s);
            for(int i=0;i<s*s;i++){
                auto [x,y]=xy(leaf,i);
                if(t&4)swap(x,y);
                if(t&1)x=s-1-x;
                if(t&2)y=s-1-y;
                int v=(y+1)*pitch+1+x;
                if(inv[t][v]>=0)throw runtime_error("Not a permutation");
                where[t][i]=v;inv[t][v]=i;
            }
        }
    }
    Edge tile(U offset){
        ++leaves;
        auto a=xy(n,offset),b=xy(n,offset+s*s-1);
        int t=(b.x==a.x?4:0)|(a.x%s?1:0)|(a.y%s?2:0);
        auto& slots=where[t];
        list.clear();
        while(in.next<offset+U(s)*s){
            if(in.next<offset)throw runtime_error("Stream order");
            int v=slots[in.next-offset];
            flags[v]=1;list.push_back(v);in.pop();
        }
        Edge out(s);
        for(int v:list)if(flags[v]){
            flags[v]=0;
            Q.clear();Q.push_back(v);
            bool outer=false;
            for(size_t i=0;i<Q.size();i++){
                int k=Q[i];
                outer|=perimeter[k];
                for(int u:{k-1,k+1,k-pitch,k+pitch}){
                    if(flags[u]){flags[u]=0;Q.push_back(u);}
                }
            }
            Item part={U(Q.size()),offset+inv[t][v]};
            if(!outer){closed.add(part);continue;}
            int j=int(out.items.size());out.items.push_back(part);
            for(int w:Q){
                int x=w%pitch-1,y=w/pitch-1;
                if(!x)out.at[LEFT][y]=j;
                if(!y)out.at[BOTTOM][x]=j;
                if(x+1==s)out.at[RIGHT][y]=j;
                if(y+1==s)out.at[TOP][x]=j;
            }
        }
        if(leaves%32768==0)printf("Blocks %llu in %.2fs\n",(unsigned long long)leaves,elapsed());
        return out;
    }
    // Quadrants are stored by physical position, first x and then y.
    // Join the two pairs of vertical seams and two pairs of horizontal
    // seams. A component that now misses the perimeter is final.
    Edge merge(array<Edge,4>& part,int h){
        vector<Item> items;
        for(auto& z:part){
            int bump=int(items.size());
            items.insert(items.end(),z.items.begin(),z.items.end());
            for(auto& edge:z.at)for(int& i:edge)if(i>=0)i+=bump;
        }
        int m=int(items.size());
        vector<int> parent(m),translate(m,-1);
        iota(parent.begin(),parent.end(),0);
        auto root=[&](int a){
            while(parent[a]!=a){parent[a]=parent[parent[a]];a=parent[a];}
            return a;
        };
        auto unite=[&](int a,int b){
            if(a<0||b<0)return;
            a=root(a);b=root(b);
            if(a==b)return;
            if(items[a].cells<items[b].cells)swap(a,b);
            items[a].cells+=items[b].cells;
            items[a].first=min(items[a].first,items[b].first);
            parent[b]=a;
        };
        for(int k=0;k<h;k++)for(int a=0;a<=1;a++){
            unite(part[2*a].at[RIGHT][k],part[2*a+1].at[LEFT][k]);
            unite(part[a].at[TOP][k],part[a+2].at[BOTTOM][k]);
        }
        Edge out(2*h);
        auto outer=[&](int d,int k,int a){
            if(a<0)return;
            a=root(a);
            if(translate[a]<0){
                translate[a]=int(out.items.size());out.items.push_back(items[a]);
            }
            out.at[d][k]=translate[a];
        };
        for(int k=0;k<h;k++)for(int a=0;a<=1;a++){
            outer(LEFT,k+a*h,part[2*a].at[LEFT][k]);
            outer(RIGHT,k+a*h,part[2*a+1].at[RIGHT][k]);
            outer(BOTTOM,k+a*h,part[a].at[BOTTOM][k]);
            outer(TOP,k+a*h,part[a+2].at[TOP][k]);
        }
        for(int i=0;i<m;i++)if(parent[i]==i&&translate[i]<0)closed.add(items[i]);
        return out;
    }
    void summary(int order,const Edge& result){
        Report all=closed;
        for(auto c:result.items)all.add(c);
        if(in.seen!=all.total)throw runtime_error("Component total");
        U sum=0;
        cout<<"COUNT "<<order<<" "<<in.start<<" "<<in.depth<<" "<<all.total<<" "<<all.largest<<" "<<all.seed;
        for(size_t k=1;k<all.count.size();k++){cout<<" "<<all.count[k];sum+=k*all.count[k];}
        cout<<endl;
        if(sum!=all.total)throw runtime_error("Histogram");
        printf("Time %.3fs\n",elapsed());
        for(auto c:all.big){
            auto [x,y]=xy(order,c.first);
            cout<<"ISLAND "<<order<<" "<<in.start<<" "<<in.depth<<" "<<c.cells<<" "<<c.first<<" "<<x<<" "<<y<<endl;
        }
    }
    Edge walk(int order,U base){
        Edge out;
        if(order==leaf)out=tile(base);
        else{
            array<Edge,4> parts;
            int h=1<<(order-1);
            for(int i=0;i<4;i++){
                U offset=base+U(i)*h*h;
                auto a=xy(n,offset);
                int pos=((a.x/h)&1)+2*((a.y/h)&1);
                parts[pos]=walk(order-1,offset);
            }
            for(auto& v:parts)if(int(v.at[0].size())!=h)throw runtime_error("Quadrants");
            out=merge(parts,h);
        }
        if(!base)summary(order,out);
        return out;
    }
};
int main(int argc,char**argv){
    setbuf(stdout,nullptr);
    if(argc<3||argc>6)return 1;
    try{
        int n=atoi(argv[1]),s=argc>4?atoi(argv[4]):8;
        if(n<1||n>22||s<2||s>10)return 1;
        Program p(n,strtoull(argv[2],nullptr,10),argc>3?atoi(argv[3]):1,s,argc>5?atoi(argv[5]):12);
        p.walk(n,0);
    }catch(const exception& e){cerr<<e.what()<<'\n';return 1;}
}
