// Independent two-row count. Fix the empty cell in the top left half,
// and sort set names by the chronological order of their incidence words.
#include <algorithm>
#include <array>
#include <bit>
#include <iostream>
#include <chrono>
#include <cstdint>
using namespace std;
template<int N> struct Solver {
 static constexpr int M=1<<N,W=M/2,HALF=W/2,ALL=M-1;
 using U=uint32_t;
 U include[M]={},canon[M]={};
 int unite[1<<16]={};
 uint64_t count[W+1]={},byzero[HALF]={},first[M][M]={};
 chrono::steady_clock::time_point start=chrono::steady_clock::now();
 int grid[2*W];
 double elapsed(){return chrono::duration<double>(chrono::steady_clock::now()-start).count();}
 int joined(U u){if constexpr(N<5)return unite[u];else return unite[u&65535]|unite[u>>16]|((u>=65536)?16:0);}
 // If a set has points before AND after a cut, an edge in its
 // induced subgraph must cross that cut. No other condition is needed.
 void walk(int t,int zero,int tied,U free,int a,int b){
 ++count[t];
 if(t==W){
 if(zero>0 && !byzero[zero]){
 for(int i=0;i<2;i++){
 for(int j=0;j<W;j++) cout<<grid[2*j+i]<<" ";
 cout<<"\n";
 }}
 ++byzero[zero];++first[grid[0]][grid[1]];return;}
 if((free&1)&&t>=HALF)return;
 if((free&1)&&((a|b)==ALL))return; // every set in the prefix would have to cross to the nonempty row, duplicating its label.
 const int link=(a|b)&joined(free);
 U rows=free&include[link&~b]&canon[tied];
 if(t==0)rows&=~1u; while(rows){
    int c=countr_zero(rows);rows&=rows-1;
    U f=free&~(1u<<c);
    int q=tied&~(c^(c<<1));
    U cols=f&include[link&~(a&c)]&canon[q]&~U(1);
    grid[2*t]=c;
    while(cols){
       int d=countr_zero(cols);cols&=cols-1;
       grid[2*t+1]=d;
       walk(t+1,c?zero:t,q&~(d^(d<<1)),f&~(1u<<d),c,d);
       if(t==0)cerr<<"n "<<N<<" start "<<c<<" "<<d<<" seen "<<count[W]<<" seconds "<<elapsed()<<"\n";
    }
 }
 }
 void run(){
 for(int x=0;x<M;x++)for(int y=0;y<M;y++){
    if((x|y)==y)include[x]|=1u<<y;
    if(!(x&y&~(y<<1)))canon[x]|=1u<<y;
 }
 for(int u=1;u<65536;u++)unite[u]=countr_zero(unsigned(u))|unite[u&(u-1)];
 walk(0,-1,ALL-1,UINT32_MAX>>(32-M),0,0);
 cout<<N<<" orbits "<<count[W]<<" by columns";
 for(auto k:byzero)cout<<" "<<k;
 cout<<" nodes";for(auto k:count)cout<<" "<<k;cout<<" time "<<elapsed()<<"\n"<<flush;
 }
};
int main(){Solver<5>().run();}
