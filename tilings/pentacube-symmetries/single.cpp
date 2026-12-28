// Independent twofold search. Positions x+101*y+101^2*z.
// Anchor the first fixed cell of the final solid. No normalizer reduction.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
constexpr int B=101,R=B*B*B,C=R/2;
using Tile=array<int,5>;
bool flags[R],rel[2*R];
int invol[R];
auto has=flags+C;
auto nearp=rel+R;
auto inv=invol+C;
int w[50],goal;
string name,kind;
vector<Tile> moves;
long long calls,cnt;
bool first;
void output(){
    ++cnt;
    cout<<kind<<' '<<name<<' '<<goal;
    for(int i=0;i<5*goal;++i)cout<<' '<<w[i];
    cout<<'\n';
}
void solve(int k){
    ++calls;
    int d[45],n=0,free=goal*5-k;
    for(int i=0;i<k;++i){
        int p=inv[w[i]];
        if(!has[p]){
            if(n==free)return;
            d[n++]=p;
        }
    }
    if(n==0){
        if(!free)output();
        return;
    }
    int x=*max_element(d,d+n);
    if(n==5 && free==5){
        Tile u;
        sort(d,d+n);
        for(int i=0;i<5;++i){u[i]=d[i]-x;w[k+i]=d[i];}
        if(binary_search(moves.begin(),moves.end(),u))output();
        return;
    }
    if(n*5>free && free<=20){
        int selected[5]={x},c=1;
        for(int i=0;i<n;++i){
            int j=0;
            while(j<c && !nearp[d[i]-selected[j]])++j;
            if(j==c){
                if(5*c>=free)return;
                selected[c++]=d[i];
            }
        }
    }
    for(const auto &u:moves){
        int a=u[0]+x,b=u[1]+x,c=u[2]+x,e=u[3]+x,f=u[4]+x;
        if(has[a] || has[b] || has[c] || has[e] || has[f])continue;
        if((a<0 && inv[a]==a) || (b<0 && inv[b]==b) || (c<0 && inv[c]==c) ||
           (e<0 && inv[e]==e) || (f<0 && inv[f]==f))continue;
        if(free-n<=8){
            int touch=has[inv[a]]+has[inv[b]]+has[inv[c]]+has[inv[e]]+has[inv[f]];
            if(5-touch>free-n)continue;
        }
        has[a]=has[b]=has[c]=has[e]=has[f]=true;
        w[k]=a;w[k+1]=b;w[k+2]=c;w[k+3]=e;w[k+4]=f;
        if(n+10<=free)solve(k+5);
        else{
            int added=5-has[inv[a]]-has[inv[b]]-has[inv[c]]-has[inv[e]]-has[inv[f]];
            if(n+2*added<=free)solve(k+5);
        }
        has[a]=has[b]=has[c]=has[e]=has[f]=false;
        if(cnt && first)return;
    }
}
int main(int argc,char **argv){
    if(argc<5)return 1;
    kind=argv[1];
    int m=stoi(argv[2]);
    first=stoi(argv[3]);
    if(m<1 || m>9)return 1;
    for(int p=-C;p<=C;++p){
        int i=(p+C)%B-50,j=(p+C)/B%B-50,k=(p+C)/(B*B)-50;
        switch(kind[0]){
            case 'E':inv[p]=i+B*j-B*B*k;break;
            case 'F':inv[p]=j+B*i+B*B*k;break;
            case 'B':inv[p]=-i-B*j+B*B*k;break;
            case 'C':inv[p]=j+B*i-B*B*k;break;
            case 'K':inv[p]=-p;break;
            default:abort();
        }
    }
    ifstream f("second.dat");
    if(!f)return 1;
    int a,b;
    while(f>>name>>a>>b){
        Tile skip;
        for(int i=0;i<a;i++)for(int &q:skip)f>>q;
        moves.resize(b);
        for(auto& u:moves)for(int &q:u)f>>q;
        if(!f)return 1;
        if(string(argv[4])!="*" && find(argv+4,argv+argc,name)==argv+argc)continue;
        sort(moves.begin(),moves.end());
        fill_n(rel,2*R,false);
        for(auto& t:moves)for(int x:t)nearp[x]=1;
        for(goal=1;goal<=m;goal+=2){
            cnt=calls=0;
            auto time0=chrono::steady_clock::now();
            for(const auto &u:moves){
                if(any_of(u.begin(),u.end(),[](int p){return p<0 && p==inv[p];}))continue;
                copy(u.begin(),u.end(),w);
                for(int a:u)has[a]=true;
                solve(5);
                for(int a:u)has[a]=false;
                if(first && cnt)break;
            }
            cout.flush();
            cerr<<kind<<' '<<name<<' '<<goal<<' '<<cnt<<' '<<calls<<" nodes "<<chrono::duration<double>(chrono::steady_clock::now()-time0).count()<<endl;
            if(cnt)break;
        }
    }
}
