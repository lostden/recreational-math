#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <iomanip>
#include <iostream>
using namespace std;
template<int N> struct Ladder{
 using U=conditional_t<N==6,uint64_t,uint32_t>;
 static constexpr int M=1<<N,W=M/2,F=M-1;
 U has[M]={}; // All labels with the given subset.
 U canon[M]={};
 uint64_t seen[W+1]={};
 int value[M]={};
 int top[W],bottom[W];
 bool show=false;
 void init(){
 for(int i=0;i<=F;i++)for(int s=0;s<=F;s++){
 if((s&i)==i)has[i]|=(U(1)<<s);
 if(!(i & (s>>1) & ~s))canon[i]|=(U(1)<<s);
 }}
 void dfs(int t,U labels,int a,int b,int ties){
 seen[t]++;
 if(t==W){if(!show){
 for(int j=0;j<W;j++)cerr<<top[j]<<" ";cerr<<"\n";
 for(int j=0;j<W;j++)cerr<<bottom[j]<<" ";cerr<<"\n"; show=true;}
 return;}
 int live=a|b;
 if(t>=W/2){
 int bits=live;
 while(bits){int bit=bits&-bits;bits^=bit;
 if((labels&has[bit])==0)live^=bit;
 }}
 U xx=labels & has[live&~b] & canon[ties];
 while(xx){
 int x=countr_zero(xx); xx&=xx-1;
 int tt=ties&~(x^(x>>1));
 U rest=labels^(U(1)<<x);
 U yy=rest&has[live&~(a&x)]&canon[tt];
 top[t]=x;
 while(yy){int y=countr_zero(yy); yy&=yy-1;
 bottom[t]=y;
 dfs(t+1,rest^(U(1)<<y),x,y,tt&~(y^(y>>1)));
 }}
 }
 void run(){
 init();auto st=chrono::steady_clock::now();
 dfs(0,~U(0)>>(sizeof(U)*8-M),0,0,F>>1);
 double tm=chrono::duration<double>(chrono::steady_clock::now()-st).count();
 cout<<N<<":";
 for(auto v:seen)cout<<" "<<v;
 cout<<" | "<<seen[W]/4<<" | "<<tm<<" s\n"<<flush;
 }
};
int main(int argc,char**argv){Ladder<2>().run(); Ladder<3>().run(); Ladder<4>().run();if(argc>1)Ladder<5>().run();}
