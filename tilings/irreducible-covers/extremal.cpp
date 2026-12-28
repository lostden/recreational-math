// Largest irreducible connected edge-cover for the twelve pentaedges.
// Grow a simple graph outwards from the forced copy of K4 minus an edge.
// Manas Agarwal with OpenAI Codex. MIT license.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <string>
using namespace std;
using U=uint64_t;
using Clock=chrono::steady_clock;
Clock::time_point t0;
double elapsed(){return chrono::duration<double>(Clock::now()-t0).count();}
struct State{
    U core[12]={};
    U joined=0;
    unsigned absent=4095;
    int room=60;
};
int u[64],v[64],deg[64],added[64],layer[64],dl[65];
U incident[64],neighbours[64],adj[64];
int types[32768];
int ident(int a,int b){return 5*(a-1)+(b-1);}
int code(int a,int b){
    if(a>b)swap(a,b);
    if(a==1)return b-2;
    if(a==2)return b+2;
    if(a==3&&b==3)return 7;
    throw runtime_error("bad degree");
}
int signature[12][5]={
    {12,12,13,23,23},{12,12,22,22,22},{12,13,13,22,23},
    {12,14,14,14,24},{12,22,23,23,23},{13,13,13,13,33},
    {13,13,23,23,33},{13,22,22,23,23},{14,14,22,24,24},
    {15,15,15,15,15},{22,22,22,22,22},{23,23,23,23,33}};
int decode[1<<16],goal=24,limit=60,mode=0;
void init(){
    fill(decode,decode+(1<<16),-1);
    for(int j=0;j<12;j++){
        int s=0;
        for(int x:signature[j])s+=1<<(2*code(x/10,x%10));
        if(s>=65536||decode[s]!=-1)throw runtime_error("lookup");
        decode[s]=j;
    }
}
inline int typeOf(U mask){
    int b[5],n=0;
    for(U z=mask;z;z&=z-1){
        int j=countr_zero(z);b[n++]=j;
        ++deg[u[j]];++deg[v[j]];
    }
    int x=0;
    for(int j:b)x+=1<<(2*code(deg[u[j]],deg[v[j]]));
    for(int j:b)deg[u[j]]=deg[v[j]]=0;
    if(x>=65536||decode[x]<0)throw runtime_error("unrecognised");
    return decode[x];
}
uint64_t nodes=0,found[64],sizes[64],active[64],seen=0;
bool record(U set,State& s){
    int id=typeOf(set);
    U& I=s.core[id];
    if(s.absent>>id&1){s.absent^=1u<<id;I=set;}
    else{
        U fresh=I&set;
        if(fresh==I)return true;
        I=fresh;
    }
    s.joined=0;
    for(auto x:s.core)s.joined|=x;
    s.room=popcount(s.joined)+5*popcount(s.absent);
    return s.room>=goal;
}
bool rooted(U chosen,U open,U dead,int steps,State& s){
    if(steps==0)return record(chosen,s);
    while(open){
        int e=countr_zero(open);
        U bit=U(1)<<e;open^=bit;dead|=bit;
        if(!rooted(chosen|bit,open|(adj[e]&~dead),dead,steps-1,s))return false;
    }
    return true;
}
void insertEdge(int e,int i,int j){
    u[e]=i;v[e]=j;
    U m=U(1)<<e;
    adj[e]=incident[i]|incident[j];
    for(U b=adj[e];b;b&=b-1)adj[countr_zero(b)]|=m;
    incident[i]|=m;incident[j]|=m;
    neighbours[i]|=U(1)<<j;neighbours[j]|=U(1)<<i;
    dl[e]=min(layer[i],layer[j]);
}
void undo(int e){
    int i=u[e],j=v[e];
    U m=U(1)<<e;
    for(U b=adj[e];b;b&=b-1)adj[countr_zero(b)]^=m;
    incident[i]^=m;incident[j]^=m;
    neighbours[i]^=U(1)<<j;neighbours[j]^=U(1)<<i;
}
bool viable(int e,int i,int n,const State& s){
    U todo=((U(1)<<e)-1)^s.joined;
    if(popcount(todo)>4*popcount(s.absent))return false;
    if(!todo)return true;
    int z=countr_zero(todo);
    if(dl[z]+4<layer[i])return false;
    if(mode==0)return true;
    // A new occurrence containing any uncovered edge must reach a vertex
    // still allowed to acquire a new edge, through at most three old edges.
    U alive=((U(1)<<n)-1)&(~U(0)<<i);
    for(int j=0;j<3;j++){
        U more=alive;
        for(U b=alive;b;b&=b-1)more|=neighbours[countr_zero(b)];
        alive=more;
    }
    for(U b=todo;b;b&=b-1){
        int k=countr_zero(b);
        if(!((alive>>u[k]|alive>>v[k])&1))return false;
    }
    return true;
}
void emit(int e){
    cout<<"graph "<<e;
    for(int j=0;j<e;j++)cout<<" "<<u[j]<<","<<v[j];
    cout<<endl;
}
void visit(int e,int n,int i,int next,const State& s);
// Insert all edges between current vertex i and known vertices in order,
// then create any new vertices adjacent to i. At that point close its row.
void advance(int e,int n,int i,int next,const State& s){
    if(i>=n||e==limit||!viable(e,i,n,s))return;
    for(int j=next;j<n;j++){
        if(i<4&&j<4)continue;
        if(neighbours[i]>>j&1)continue;
        if(mode>=2){
            // If two available vertices have the same old neighbors, they
            // can be exchanged. Only the first available one need be tried.
            bool same=false;
            for(int k=i+1;k<j;k++)if(k>=4&&neighbours[k]==neighbours[j]){same=true;break;}
            if(same)continue;
        }
        insertEdge(e,i,j);
        State t=s;
        if(rooted(U(1)<<e,adj[e],U(1)<<e,4,t))visit(e+1,n,i,j+1,t);
        undo(e);
    }
    layer[n]=layer[i]+1;added[n]=i;
    insertEdge(e,i,n);
    State t=s;
    if(rooted(U(1)<<e,adj[e],U(1)<<e,4,t))visit(e+1,n+1,i,n+1,t);
    undo(e);
    advance(e,n,i+1,i+2,s);
}
void visit(int e,int n,int i,int next,const State& s){
    ++nodes;sizes[e]++;
    if((nodes&4194303)==0)cerr<<elapsed()<<" nodes "<<nodes<<" e "<<e<<" n "<<n<<" i "<<i<<endl;
    if(!s.absent){
        if(popcount(s.joined)==e&&e>=goal){
            found[e]++;
            if(found[e]<=50000)emit(e);
        }
        return;
    }
    advance(e,n,i,next,s);
}
int main(int argc,char**argv){
    t0=Clock::now();init();
    if(argc>1)goal=atoi(argv[1]);
    if(argc>2)limit=min(60,atoi(argv[2]));
    mode=argc>3?atoi(argv[3]):0;
    insertEdge(0,0,1);insertEdge(1,0,2);insertEdge(2,0,3);
    insertEdge(3,1,2);insertEdge(4,1,3);
    State s;
    if(!record(31,s))throw runtime_error("anchor");
    for(int complete=0;complete<2;complete++){
        State t=s;
        if(complete){
            insertEdge(5,2,3);
            if(!rooted(32,adj[5],32,4,t))continue;
        }
        visit(5+complete,4,0,1,t);
        cerr<<elapsed()<<" completed "<<complete<<" "<<nodes<<endl;
    }
    for(int i=5;i<=limit;i++)if(sizes[i])cerr<<i<<" "<<sizes[i]<<" "<<found[i]<<endl;
    cerr<<"done "<<elapsed()<<" "<<nodes<<endl;
}
