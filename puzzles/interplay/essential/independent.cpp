// Direct patterns and all numbered boards. No quotient in this program.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <iostream>
#include <vector>
using namespace std;
using M=unsigned long long;
struct Row {int pts,hollows,pegs,x;};
struct Bound {unsigned char any,p,h;};
vector<Row> options[128];
Bound costs[8][16384];
M S,P,H;
int block[7],suffix[8];
int nr[7]={3,2,4,1,5,0,6};
long long count_,calls,solids;
using Line=array<int,7>;
int val(int word,int j){return word>>(2*j)&3;}
bool allows(int word,int n){
    // A peg needs bit 0 clear. A cylinder needs bit 1 clear.
    for(int i=0;i<=n-5;++i){
        for(auto t:{"11211","12121","12221"}){
            bool possible=true;
            for(int j=0;j<5;++j)
                if(val(word,i+j)&(t[j]-'0')){possible=false;break;}
            if(possible)return true;
        }
    }
    return false;
}
void prepare(){
    for(auto& layer:costs)fill_n(layer,16384,Bound{88,88,88});
    for(int x=0;x<16384;++x){
        if(allows(x,7))continue;
        int p=0,h=0,s=0;
        for(int j=0;j<7;j++){
            switch(val(x,j)){
                case 1:p|=1<<j;break;
                case 2:h|=1<<j;break;
                case 3:s|=1<<j;break;
            }
        }
        unsigned char a=popcount((unsigned)p),b=popcount((unsigned)h);
        options[s].push_back({a+b,h,p,x});
        int y=x;
        for(int i=7;i>=0;--i){
            Bound& z=costs[i][y];
            z.any=min<int>(z.any,a+b);z.h=min(z.h,b);z.p=min(z.p,a);
            if(i && val(y,nr[i-1])!=3)y&=~(3<<(2*nr[i-1]));
        }
    }
    for(auto& v:options)sort(v.begin(),v.end(),[](auto a,auto b){return a.pts<b.pts;});
}
int grid[7];
bool diagonal(int dep){
    // With the middle 5 rows known, the 6 central diagonal
    // segments are complete, and so on with rows 0 and 6.
    int y=dep==5?1:dep==6?0:2;
    for(int x=0;x<3;++x)for(int d:{1,-1}){
        int L=0;
        for(int j=0;j<5;++j)L|=val(grid[y+j],d==1?x+j:6-x-j)<<(2*j);
        if(allows(L,5))return false;
    }
    return true;
}
void extend(int dep,int p,int h,const Line& cols){
    ++calls;
    if(dep==7){
        ++count_;
        cout<<S<<' '<<P<<' '<<H<<'\n';
        return;
    }
    int i=nr[dep];
    Line next;
    for(auto& v:options[block[i]]){
        if(p+h+v.pts+suffix[dep+1]>14)break;
        int a=p+popcount((unsigned)v.pegs);
        int b=h+popcount((unsigned)v.hollows);
        if(a>10||b>4)continue;
        int A=0,B=0,T=0,j;
        for(j=0;j<7;++j){
            next[j]=cols[j]|(val(v.x,j)<<(2*i));
            auto u=costs[dep+1][next[j]];
            T+=u.any;A+=u.p;B+=u.h;
            if(T>14||A>10||B>4)break;
        }
        if(j!=7)continue;
        grid[i]=v.x;
        if(dep>=4&&!diagonal(dep+1))continue;
        P|=M(v.pegs)<<(7*i);H|=M(v.hollows)<<(7*i);
        extend(dep+1,a,b,next);
        P^=M(v.pegs)<<(7*i);H^=M(v.hollows)<<(7*i);
    }
}
void all(int i,int k,M s){
    if(k>0){
        for(int q=i;q+k<=49;q++)all(q+1,k-1,s|(1ull<<q));
        return;
    }
    ++solids;
    S=s;
    int low=0,pp=0,hh=0;
    Line c{};
    for(int i=6;i>=0;--i){
        int y=nr[i];
        block[y]=int(s>>(7*y))&127;
        suffix[i]=suffix[i+1]+options[block[y]].front().pts;
        if(suffix[i]>14)return;
        for(int j=0;j<7;++j)if(block[y]>>j&1)c[j]|=3<<(2*y);
    }
    for(int j=0;j<7;j++){
        low+=costs[0][c[j]].any;
        pp+=costs[0][c[j]].p;
        hh+=costs[0][c[j]].h;
    }
    if(low<=14 && pp<=10 && hh<=4)extend(0,0,0,c);
}
int main(){
    prepare();auto begin=chrono::steady_clock::now();
    for(int t=0;t<=4;t++){
        all(0,t,0);
        cout.flush();cerr<<t<<' '<<solids<<' '<<count_<<' '<<calls<<' '<<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<endl;
    }
}
