// Independent necessary test for the Danielsson part of Prime Puzzles 72.
// Each of the nine classes modulo 3 supplies two orthogonal partitions
// into triples with sum S/27. Arrange those triples as rows and columns.
// c++ -std=c++17 -O3 checkpan.cpp -o checkpan
// ./checkpan 1000000000000
// Manas Agarwal with OpenAI Codex.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstring>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>
using namespace std;
using I=int64_t;
using Pair=pair<int,int>;
using Grid=array<I,81>;
struct Screen{
    I count=0,multiple=0,signs=0,twice=0,passed=0;
    Grid terms{};
    I sum=0,diff=0,balance=0;
    int start=0;
    bool support(const I *first,I d){
        int span=int((first[80]-first[0])/2);
        if(span>200000)throw runtime_error("Large span");
        int goal=int((d-3*first[0])/2);
        int v[81];
        vector<int> ix(span+1,-1);
        for(int i=0;i<81;i++){
            v[i]=int((first[i]-first[0])/2);ix[v[i]]=i;
        }
        vector<Pair> T[81];
        for(int a=0;a<79;a++)for(int b=a+1;b<80;b++){
            int r=goal-v[a]-v[b];
            if(r<=v[b])break;
            if(r>span||ix[r]<0)continue;
            int c=ix[r];T[a].push_back({b,c});T[b].push_back({a,c});T[c].push_back({a,b});
        }
        int order[81];
        for(int i=0;i<81;i++){
            if(T[i].size()<2)return false;
            order[i]=i;
        }
        twice++;
        sort(order,order+81,[&](int a,int b){return T[a].size()<T[b].size();});
        bool seen[81]={};
        for(int p:order)if(!seen[p]){
            // p x y    x,y are the partners of p in its horizontal triple.
            // w a b    w,z are the partners of p in its vertical triple.
            // z c f    Only the single free variable a remains.
            for(int u=0;u<int(T[p].size())&&!seen[p];u++)for(int t=0;t<u&&!seen[p];t++){
                auto [x,y]=T[p][u];auto [w,z]=T[p][t];
                for(auto [i,j]:T[w])for(int a:{i,j}){
                    int b=i+j-a;
                    int cv=goal-v[x]-v[a],fv=goal-v[y]-v[b];
                    if(cv<0||fv<0||cv>span||fv>span)continue;
                    int c=ix[cv],f=ix[fv];
                    if(c<0||f<0||v[z]+v[c]+v[f]!=goal)continue;
                    int ids[]={p,x,y,w,z,a,b,c,f};
                    sort(ids,ids+9);
                    if(adjacent_find(ids,ids+9)==ids+9)for(int q:ids)seen[q]=true;
                }
            }
            if(!seen[p])return false;
        }
        return true;
    }
    void push(I n){
        // Accumulate residue 1 as +1 and residue 2 as -1.
        auto sgn=[](I k){return k%3==1?1:k%3==2?-1:0;};
        I old=terms[start];
        terms[start]=n;
        if(++start==81)start=0;
        sum+=n-old;diff+=sgn(n)-sgn(old);balance+=sgn(n)*n-sgn(old)*old;
        count++;
        if(count<=82){
            if(count>=81&&sum%9==0)throw runtime_error("First two windows");
            return;
        }
        if(sum%27)return;
        multiple++;
        I d=sum/27;
        if(d%3==0){
            if(diff%9||81*balance!=diff*sum)return;
        }else if(diff!=(d%3==1?27:-27))return;
        signs++;
        Grid v=terms;
        rotate(v.begin(),v.begin()+start,v.end());
        if(support(v.data(),d)){
            passed++;
            cout<<"Survivor "<<v[0]<<" "<<v[80]<<endl;
        }
    }
};
// Standalone odd-only segmented sieve. Each unmarked odd is sent to the
// sliding window, including windows straddling two successive segments.
int main(int argc,char**argv){
    if(argc!=2)return 1;
    I last=stoll(argv[1]);
    if(last<500||last>10000000000000LL)return 1;
    auto t=chrono::steady_clock::now();
    int n=2;
    while(I(n)*n<=last)n++;
    vector<char> mark(n+1);
    vector<int> primes;
    vector<I> next;
    for(int p=3;p<=n;p+=2)if(!mark[p]){
        primes.push_back(p);next.push_back(I(p)*p);
        if(p<=n/p)for(int j=p*p;j<=n;j+=2*p)mark[j]=1;
    }
    Screen s;s.push(2);
    constexpr int block=1<<19;
    vector<unsigned char> used(block);
    I shown=1000000000LL;
    for(I a=3;a<=last;a+=2*block){
        I b=min(a+2*block,last+1);
        int len=int((b-a+1)/2);
        memset(used.data(),0,len);
        for(int k=0;k<int(primes.size());k++){
            if(I(primes[k])*primes[k]>=b)break;
            int p=primes[k];
            int at=int((next[k]-a)/2);
            for(;at<len;at+=p)used[at]=1;
            next[k]=a+2*at;
        }
        for(int i=0;i<len;i++)if(!used[i])s.push(a+2*i);
        if(b>=shown||b>last){
            printf("Through %lld count %lld multiple %lld residue %lld twice %lld survivors %lld seconds %.3f\n",
                (long long)b-1,(long long)s.count,(long long)s.multiple,(long long)s.signs,
                (long long)s.twice,(long long)s.passed,chrono::duration<double>(chrono::steady_clock::now()-t).count());
            fflush(stdout);
            shown+=10000000000LL;
        }
    }
}
