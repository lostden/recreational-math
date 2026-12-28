// Exclude all exact covers of 108 free heptominoes using fewer than 150 cells.
// Manas Agarwal with OpenAI Codex. MIT license. C++20 with __int128.
// Run after pieces.cpp. See README.md for the order of the steps.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <fstream>
#include <cmath>
#include <cstdint>
#include <stdexcept>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
using U=uint64_t;
using B=unsigned __int128;
int lo(B a){return U(a)?countr_zero(U(a)):64+countr_zero(U(a>>64));}
int cnt(B a){return popcount(U(a))+popcount(U(a>>64));}
constexpr int N=108;
constexpr B all=(B(1)<<N)-1;
struct Row{B m;int n,s;};
vector<Row> pool;
using V=vector<int>;
int weight[N];
int price[N];
constexpr int goal=150;

using Clock=chrono::steady_clock;
Clock::time_point start;
double seconds(){return chrono::duration<double>(Clock::now()-start).count();}
uint64_t nodes,edges;

uint64_t maxnodes=~uint64_t(0);
void report(int total, B){
    if(total<goal)throw runtime_error("Found a solution below the proposed lower bound.");
}
#include "price_cut.h"
void dfs(const V& ids,B free,int cost,int depth){
    if(nodes>=maxnodes)return;
    nodes++;edges+=ids.size();
    if((nodes&1048575)==0)cerr<<seconds()<<" nodes "<<nodes<<" edges "<<edges<<" best "<<goal<<" depth "<<depth<<endl;
    if(ids.empty()){report(cost+7*cnt(free),free);return;}
    if(depth==1 || (depth<=5 && ids.size()>70 && ids.size()<1600)){
        V use=ids;
        if(cut.reduce(use,free,cost,depth==1?rounds:12,true))return;
        if(use.size()<ids.size()){
            dfs(use,free,cost,depth+1);
            return;
        }
    }
    int freq[N]={};
    B can=0;
    for(int i:ids){
        B m=pool[i].m;
        can|=m;
        for(;m;m&=m-1)freq[lo(m)]++;
    }
    int mincost=7*cnt(free^can)+cost;
    if(mincost>=goal)return;
    // Cheap dual. Initialize from feasible global weights or zero.
    int available[N],rank=0,most=-1,mx=-1;
    for(B v=can;v;v&=v-1){
        int x=lo(v);available[rank++]=x;
        if(freq[x]>mx)mx=freq[x],most=x;
    }
    // Every component contains at most four types per cell.
    if(mincost+(rank+3)/4>=goal)return;
    int bestcost=0;
    int bound[108];
    constexpr int W=256;
    if(ids.size()<=8000&&rank>1){
        int z[N];
        // Split slack across all incident shapes, then saturate by raising
        // the rarest prices first. Every resulting integer bound is valid.
        for(int wh=0;wh<(ids.size()<1800?2:1);wh++){
            for(int k=0;k<rank;k++){
                int j=available[k];z[j]=7*W;bound[j]=wh?0:price[j];
            }
            for(int i:ids){
                auto r=pool[i];int d=r.n*W;
                for(B t=r.m;t;t&=t-1)d-=bound[lo(t)];
                if(d<0)throw runtime_error("dual");
                int q=d/r.s;
                for(B t=r.m;t;t&=t-1){
                    int j=lo(t);z[j]=min(z[j],q);
                }
            }
            int lb=0;
            for(int k=0;k<rank;k++){
                int j=available[k];bound[j]=min(7*W,bound[j]+z[j]);lb+=bound[j];
            }
            if(lb>(goal-mincost-1)*W)return;
            int gain[N];
            for(int k=0;k<rank;k++){int j=available[k];gain[j]=7*W-bound[j];}
            for(int i:ids){
                auto r=pool[i];
                int d=r.n*W;
                for(B t=r.m;t;t&=t-1)d-=bound[lo(t)];
                for(B t=r.m;t;t&=t-1){
                    int j=lo(t);int x=min(d,gain[j]);gain[j]=x;d-=x;
                }
            }
            for(int k=0;k<rank;k++)lb+=gain[available[k]];
            bestcost=max(bestcost,lb);
            if(bestcost>(goal-mincost-1)*W)return;
        }
    }
    if(ids.size()<280&&depth>=2){
        if(mx==1){
            int total=cost;
            for(int i:ids)total+=pool[i].n;
            report(total+7*cnt(free^can),free^can);
            return;
        }
    }
    B bit=B(1)<<most;
    V rest,sub,branch;
    rest.reserve(ids.size()-mx);branch.reserve(mx);
    for(int i:ids)((pool[i].m&bit)?branch:rest).push_back(i);
    sub.reserve(rest.size());
    dfs(rest,free^bit,cost+7,depth+1);
    for(int i:branch){
        if(nodes>=maxnodes)break;
        auto r=pool[i];
        if(cost+r.n>=goal)continue;
        sub.clear();
        for(int k:rest)if(!(pool[k].m&r.m))sub.push_back(k);
        dfs(sub,free^r.m,cost+r.n,depth+1);
    }
}

// A search tree for masks disjoint from a given first piece.
#include <map>
struct Branch{B common;int l,r,x,y;};
vector<Branch> indexlist;
int indexmake(int a,int b,B prev){
    int k=int(indexlist.size());
    B c=pool[a].m;
    for(int j=a+1;j<b;j++)c&=pool[j].m;
    indexlist.push_back({c,a,b,-1,-1});
    if(b-a<=15)return k;
    int f[N]={};
    for(int j=a;j<b;j++)for(B t=pool[j].m&~(prev|c);t;t&=t-1)f[lo(t)]++;
    int pivot=int(max_element(f,f+N)-f);
    if(f[pivot]==0)throw runtime_error("duplicate row");
    B mask=B(1)<<pivot;
    int m=partition(pool.begin()+a,pool.begin()+b,[&](auto r){return (r.m&mask)==0;})-pool.begin();
    int x=indexmake(a,m,prev|mask|c),y=indexmake(m,b,prev|mask|c);
    indexlist[k].x=x;indexlist[k].y=y;
    return k;
}
void retrieve(int i,B used,V& rows){
    auto&r=indexlist[i];
    if(r.common&used)return;
    if(r.x<0){
        for(int j=r.l;j<r.r;j++)if(!(pool[j].m&used))rows.push_back(j);
    }else{
        retrieve(r.x,used,rows);retrieve(r.y,used,rows);
    }
}

// Verify harder cases using additional integer price vectors.
constexpr int K=65536;
using Pr=array<int,108>;

struct Choice{int i,d;};
using Rows=vector<Choice>;
uint64_t calls[110],cuts[110],chs[110],lens[110];

bool shrink(const Rows& src,Rows& dest,B free,int &rem,Pr& pay){
    // Each vertex must appear in one row. Split its row slack equally
    // among the vertices, then raise prices again without double counting.
    int minv[N];
    for(B b=free;b;b&=b-1){
        int j=lo(b);minv[j]=pay[j];
    }
    for(auto [i,d]:src){
        auto r=pool[i];int p=d/r.s;
        for(B b=r.m;b;b&=b-1){int j=lo(b);minv[j]=min(minv[j],p);}
    }
    int g[N];
    for(B b=free;b;b&=b-1){
        int j=lo(b);
        rem-=minv[j];g[j]=pay[j]-minv[j];
        if(rem<0)return true;
    }
    dest.clear();dest.reserve(src.size());
    for(auto [i,d]:src){
        auto r=pool[i];
        for(B b=r.m;b;b&=b-1)d-=minv[lo(b)];
        if(d<0)throw runtime_error("price sharing");
        dest.push_back({i,d});
        if(d>rem)continue;
        for(B b=r.m;b;b&=b-1){
            int j=lo(b);
            int z=min(g[j],d);g[j]=z;d-=z;
        }
    }
    // If a row whose individual excess exceeds the *current* budget is
    // omitted, that omission is permanent for this subtree.
    int before=rem;
    for(B b=free;b;b&=b-1){
        int j=lo(b);rem-=g[j];pay[j]-=g[j]+minv[j];
        if(rem<0)return true;
    }
    int n=0;
    for(auto [i,d]:dest){
        if(d>before)continue;
        for(B b=pool[i].m;b;b&=b-1)d-=g[lo(b)];
        if(d<0)throw runtime_error("price raise");
        if(d<=rem)dest[n++]={i,d};
    }
    dest.resize(n);
    return false;
}
void budget(const Rows& ids,B free,int rem,const Pr& old,int depth,int cost){
    if(nodes>=maxnodes||rem<0)return;
    ++nodes;edges+=ids.size();calls[depth]++;lens[depth]+=ids.size();
    if(ids.empty()){report(cost+7*cnt(free),free);return;}
    Pr pay=old;
    Rows active;
    if(shrink(ids,active,free,rem,pay)){cuts[depth]++;return;}
    while(!active.empty()&&active.size()*3<ids.size()*2){
        Rows tmp;
        if(shrink(active,tmp,free,rem,pay)){cuts[depth]++;return;}
        int num=active.size();swap(active,tmp);
        if(active.size()*3>=num*2)break;
    }
    if(active.empty()){report(cost+7*cnt(free),free);return;}
    int f[N]={};
    B can=0;
    for(auto [i,d]:active){
        auto r=pool[i];can|=r.m;
        for(B b=r.m;b;b&=b-1){
            int j=lo(b);f[j]++;
        }
    }
    for(B b=free^can;b;b&=b-1)rem-=pay[lo(b)];
    if(rem<0)return;
    int best=-999999999,j=-1;
    for(B b=can;b;b&=b-1){
        int k=lo(b),v=f[k];
        if(v>best){best=v;j=k;}
    }
    B bit=B(1)<<j;
    Rows rest,branch,sub;
    rest.reserve(active.size()-f[j]);branch.reserve(f[j]);
    for(auto x:active)((pool[x.i].m&bit)?branch:rest).push_back(x);
    if(pay[j]<=rem)budget(rest,can^bit,rem-pay[j],pay,depth+1,cost+7*(1+cnt(free^can)));
    sub.reserve(rest.size());
    for(auto [i,d]:branch){
        if(nodes>=maxnodes)break;
        auto r=pool[i];
        sub.clear();int next=rem-d;
        for(auto q:rest)if(q.d<=next&&!(pool[q.i].m&r.m))sub.push_back(q);
        chs[depth]++;
        budget(sub,can^r.m,next,pay,depth+1,cost+r.n+7*cnt(free^can));
    }
}

// The integer search has no cutoff on its final pass. A short initial
// search may give up, in which case the same root is searched afresh.
void priced_case(const Row& r,const V& sub,const Pr& p){
    Rows ids;
    Pr pay;
    int rem=(goal-r.n-1)*K;
    for(int j=0;j<N;++j){
        if(p[j]>7*K||p[j]<-128*K)throw runtime_error("price outside range");
        pay[j]=7*K-p[j];
        if((all^r.m)>>j&1)rem-=p[j];
    }
    for(int k:sub){
        auto x=pool[k];int d=x.n*K;
        for(B b=x.m;b;b&=b-1)d-=p[lo(b)];
        if(d<0)throw runtime_error("negative excess");
        if(d<=rem)ids.push_back({k,d});
    }
    budget(ids,all^r.m,rem,pay,1,r.n);
}

map<B,Pr> extra;
void load(){
    // order used in pieces.cpp. Only the cheapest region for a mask matters.
    ifstream in("pieces.dat",ios::binary);
    vector<pair<B,int>> data;
    data.reserve(3942974);
    U v[3];
    while(in.read(reinterpret_cast<char*>(v),sizeof v)){
        B m=B(v[1])<<64|v[0];
        int t=cnt(m);
        if(!m||(m&~all)||v[2]<7||v[2]>31||v[2]>7u*t||t>65||t>4*v[2])
            throw runtime_error("bad piece");
        data.emplace_back(m,int(v[2]));
    }
    if(!in.eof()||in.gcount()!=0||data.size()!=3942974)throw runtime_error("piece file");
    sort(data.begin(),data.end());
    pool.reserve(3078981);
    B prev=0,singles=0;
    for(auto [m,n]:data)if(m!=prev){
        prev=m;
        if(n==7){
            if(cnt(m)!=1)throw runtime_error("singleton");
            singles|=m;
        }else pool.push_back({m,n,cnt(m)});
    }
    if(singles!=all||pool.size()!=3078981)throw runtime_error("mask count");
    ifstream hint("start.txt");
    for(int j=0;j<N;++j){
        if(!(hint>>price[j]>>weight[j])||price[j]<-8192||price[j]>7*256
            ||weight[j]<-32*4096||weight[j]>7*4096)throw runtime_error("bad starting price");
    }
    ifstream more("prices.txt");
    U a,b;
    while(more>>a>>b){
        B m=B(a)<<64|b;
        Pr p;
        for(int& x:p)if(!(more>>x))throw runtime_error("bad price row");
        if(!extra.emplace(m,p).second)throw runtime_error("duplicate price");
    }
    if(!more.eof()||extra.size()!=53323)throw runtime_error("price count");
}

int main(int argc,char** argv){
    // An optional argument restricts the run to one size class.
    start=Clock::now();
    int only=argc>1?stoi(argv[1]):0;
    if(only&&(only<6||only>65))throw runtime_error("first mask size must be 6 to 65");
    load();
    indexmake(0,int(pool.size()),0);
    vector<V> by(66);
    for(int i=0;i<int(pool.size());++i)by[pool[i].s].push_back(i);
    uint64_t tried=0,fast=0,other=0,passed=0;
    // If every mask has size at most 5, each cell pays for at most
    // 5/8 of a type, giving at least ceil(108 * 8/5) = 173 cells.
    for(int t=65;t>=6;--t){
        if(only&&only!=t)continue;
        V sub;
        U startcount=tried;
        for(int i:by[t]){
            const Row r=pool[i];
            ++tried;
            auto it=extra.find(r.m);
            // All remaining pieces have at most t types, at cost >= 8
            // for a nonsingleton. Singletons satisfy the same ratio.
            if((N-t)*8>t*(goal-r.n-1)&&it==extra.end())continue;
            sub.clear();
            retrieve(0,r.m,sub);
            int k=0;
            for(int l:sub){
                auto x=pool[l];
                if(x.s<t||(x.s==t&&x.m<r.m))sub[k++]=l;
            }
            sub.resize(k);
            nodes=0;
            maxnodes=~U(0);
            if(it!=extra.end()){
                priced_case(r,sub,it->second);
                ++passed;
            }else{
                maxnodes=95;
                rounds=60;
                dfs(sub,all^r.m,r.n,1);
                fast+=nodes;
                if(nodes>=maxnodes){
                    maxnodes=~U(0);
                    nodes=0;
                    rounds=230;
                    dfs(sub,all^r.m,r.n,1);
                    other+=nodes;
                }
            }
            if(nodes>=maxnodes)throw runtime_error("unfinished case");
        }
        cout<<t<<" types, "<<tried-startcount<<" roots. Total "<<tried<<" including "<<passed
            <<" supplied prices. "<<seconds()<<" seconds."<<endl;
    }
    if(only){
        cout<<"Checked one first-mask size only."<<endl;
        return 0;
    }
    if(tried!=3077665||passed!=extra.size())throw runtime_error("root count");
    cout<<"All cases checked. No cover with fewer than "<<goal<<" cells."<<endl;
}
