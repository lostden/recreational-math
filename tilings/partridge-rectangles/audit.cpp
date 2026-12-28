// A second enumeration for the Partridge problem.
// Manas Agarwal with OpenAI Codex.
// Each part of the profile records a width and the height still empty.
// Fill a right corner. Horizontal gaps are tested at all distinct heights.
// Use: c++ -std=c++17 -O3 audit.cpp -o audit && ./audit 7
#include <array>
#include <bitset>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>
#include <algorithm>
using namespace std;
using Clock=chrono::steady_clock;
struct Span {int width,free;};
struct Move {int x,y,k,turn;};
constexpr int lim=784;
struct Check {
    using Possible=bitset<lim+1>;
    int count[9]{},unit[9]{};
    int n,p,q,N,width,height,total;
    vector<Possible> sum;
    vector<unsigned char> built;
    uint64_t states=0;
    Move path[36]{};
    Check(int n,int p,int q):n(n),p(p),q(q),N(n*(n+1)/2),width(q*N),height(p*N),total(1){
        for(int j=n;j>0;--j){
            count[j]=j;unit[j]=total;total*=j+1;
        }
        sum.resize(total);
        built.resize(total);
    }
    const Possible& get(int id){
        if(!built[id]){
            built[id]=1;
            auto& a=sum[id];
            a.set(0);
            for(int k=n;k>=1;--k){
                int left=id%(k+1);
                id/=(k+1);
                for(int j=0;j<left;++j)a|=(a<<(p*k))|(a<<(q*k));
            }
            return a;
        }
        return sum[id];
    }
    bool place(const Span* f,int r,int id,int used){
        ++states;
        if(id==0)return true;
        const auto& ok=get(id);
        int best=100000000,v=-1;
        // A horizontal component at any level is an interval. Pop it
        // exactly when its height becomes larger than both adjacent heights.
        int high[40],start[40],s=0;
        int x=0,at=0;
        for(int j=0;j<=r;j++){
            int h=j==r?0:f[j].free;
            if(!ok[h])return false;
            int lo=x;
            while(s && high[s-1]>h){
                lo=start[--s];
                if(!ok[x-lo])return false;
            }
            if(h && (!s || high[s-1]<h)){high[s]=h;start[s++]=lo;}
            if(j==r)break;
            int w=f[j].width;
            x+=w;
            if(h>(j==0?0:f[j-1].free) && h>(j+1==r?0:f[j+1].free)){
                int score=w*24+h;
                if(score<=best){v=j;best=score;at=x;}
            }
        }
        if(v==-1)throw logic_error("profile with no corner");
        int gap=f[v].width,tall=f[v].free;
        for(int turn=p!=q;turn>=0;--turn){
            int dx=turn?p:q,dy=turn?q:p;
            for(int k=min({n,gap/dx,tall/dy});k>=1;--k)if(count[k]){
                int rem=id-unit[k];
                int w=dx*k,h=dy*k;
                const auto& rest=get(rem);
                if(!rest[gap-w] || !rest[tall-h])continue;
                Span next[40];int t=0;
                auto append=[&](Span a){
                    if(!a.width)return;
                    if(t && next[t-1].free==a.free)next[t-1].width+=a.width;
                    else next[t++]=a;
                };
                for(int j=0;j<r;++j){
                    if(j!=v)append(f[j]);
                    else {
                        append({gap-w,tall});
                        append({w,tall-h});
                    }
                }
                --count[k];
                path[used]={at-w,height-tall,k,turn};
                if(place(next,t,rem,used+1))return true;
                ++count[k];
            }
        }
        return false;
    }
    void run(){
        auto ts=Clock::now();
        Span a={width,height};
        bool ok=place(&a,1,total-1,0);
        cout<<(ok?"YES":"NO")<<' '<<n<<' '<<p<<' '<<q<<' '<<states<<' '<<chrono::duration<double>(Clock::now()-ts).count()<<endl;
        if(ok){
            cout<<"BOARD "<<n<<' '<<p<<' '<<q;
            for(int i=0;i<N;i++){
                auto m=path[i];
                cout<<' '<<m.x<<','<<m.y<<','<<m.k<<','<<m.turn;
            }
            cout<<endl;
        }
    }
};
int main(int argc,char** argv){
    int n=argc>1?atoi(argv[1]):7;
    if(n==8){Check(8,1,1).run();return 0;}
    if(n<2||n>7)return 1;
    for(int p=1;p<=n*(n+1)/2;++p)for(int q=1;q<=p;++q)
        if(gcd(p,q)==1)Check(n,p,q).run();
}
