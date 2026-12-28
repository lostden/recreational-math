// Necessary tests for a pandiagonal square of 81 consecutive primes with
// every 3 by 3 subsquare having the same sum. Manas Agarwal with OpenAI Codex.
#include <primesieve.hpp>
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdio>
#include <cstdint>
#include <vector>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
using namespace std;
using U=uint64_t;
using Grid=array<U,81>;
bool cover(const Grid& v,U target){
    const int w=int(v[80]-v[0]);
    vector<int> id(w+1,-1);
    int p[81];
    for(int i=0;i<81;i++){p[i]=int(v[i]-v[0]);id[p[i]]=i;}
    bool seen[81]={};
    int hits=0;
    for(int i=0;i<=72;i++){
        if(hits==81)return true;
        int m=p[i];
        if(3*v[i]>=target)return false;
        int goal=int(target-3*v[i]);
        for(int j=i+1;j<=78;j++){
            int a=p[j]-m;
            if(4*a>=goal)break;
            for(int l=j+1;l<=79;l++){
                int b=p[l]-m;
                if(3*a+b>=goal)break;
                for(int t=j+1;t<=79;t++){
                    int c=p[t]-m,d=goal-a-b-c;
                    if(d<=c||m+b+c>w)break;
                    if(m+b+d>w||b==c||a+c==b||a+d==b||
                       d==b||d-c==a||d-c==b||d-c==b-a)continue;
                    int loc[]={m,m+a,m+b,m+c,m+c+a,m+c+b,m+d,m+d+a,m+d+b};
                    bool ok=true;
                    for(int x:loc)if(id[x]<0){ok=false;break;}
                    if(ok){
                        for(int x:loc)if(!seen[id[x]]){seen[id[x]]=true;hits++;}
                    }
                }
            }
        }
        if(!seen[i])return false;
    }
    return hits==81;
}
int main(int argc,char**argv){
    if(argc!=2)return 1;
    U limit=strtoull(argv[1],nullptr,10);
    if(limit<500||limit>10000000000000ULL)return 1;
    setbuf(stdout,nullptr);
    U count=0,passed=0,rare=0,survive=0;
    Grid ring={};
    int k=0,plus=0;
    U sum=0,sub=0;
    auto start=chrono::steady_clock::now();
    primesieve::iterator it(2,limit);
    U next=10000000;
    for(;;){
        U p=it.next_prime();
        if(p>limit||p>next){
            cout<<"Through "<<min(limit,next)<<" primes "<<count<<" windows "<<count-80<<" pass27 "<<passed<<" residue "<<rare<<" survive "<<survive<<" time "
                <<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
            if(p>limit)break;
            next*=10;
        }
        U old=ring[k];
        sum+=p-old;ring[k]=p;if(++k==81)k=0;
        if(p%3==1){plus++;sub+=p;}
        if(old%3==1){plus--;sub-=old;}
        count++;
        if(count<81)continue;
        if(count<=82){
            if(sum%9==0)throw runtime_error("Small prime exception");
            continue;
        }
        if(sum%27)continue;
        passed++;
        int r=(sum/27)%3;
        if(r==0){
            if(plus%9||sub*81!=sum*plus)continue;
        }else if(plus!=(r==1?54:27))continue;
        rare++;
        if(p-ring[k]>1000000)throw runtime_error("Span");
        Grid v;
        for(int j=0;j<81;j++)v[j]=ring[(k+j)%81];
        if(cover(v,sum/27)){
            survive++;
            cout<<"Candidate "<<v[0]<<" "<<p<<" sum "<<sum<<endl;
        }
    }
}
