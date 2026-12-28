// Four-base palindrome search. Manas Agarwal with OpenAI Codex.
// Part A, for the six sets of pairwise coprime bases among 2,...,10.
// Compile with a recent Clang: clang++ -std=c++20 -O3 sweep.cpp -o sweep
// ./sweep 50 checks all 11 <= n < 10^50 in these six cases.
// Optional arguments select a part, numbered from 0, and the number of parts.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <string>
using namespace std;
using U = unsigned long long;
using W = unsigned _BitInt(192);
using Q = array<int,4>;
auto zero = chrono::steady_clock::now();
double clock1(){return chrono::duration<double>(chrono::steady_clock::now()-zero).count();}
string dec(W n){
    string s;
    do{s.push_back(char('0'+int(n%10)));n/=10;}while(n);
    reverse(s.begin(),s.end());return s;
}
bool pal(W n,int b){
    W r=0;
    for(W q=n;q;q/=b)r=r*b+q%b;
    return n==r;
}
W power(int b,int d){W p=1;while(d-->0)p*=b;return p;}
U reversed(U u,int b,int digits){
    U v=0;
    for(int j=0;j<digits;j++){v=b*v+u%b;u/=b;}
    return v;
}
U inverse(U a,U m){
    // Successive Euclidean divisions. Intermediate products fit in 128 bits.
    __int128 r=m,s=a,x=0,y=1;
    while(s){
        __int128 t=r/s;
        r-=s*t;swap(r,s);x-=y*t;swap(x,y);
    }
    if(r!=1)abort();
    return U(x<0?x+m:x);
}
struct Prefix{
    int b,k;
    U digit[64],mod;
    W width,until,delta[64];
    // Increments of a reversed prefix are constant for each carry length.
    inline W next(){
        int i=0;
        while(++digit[i]==U(b)){digit[i]=0;++i;}
        return delta[i];
    }
};
struct Sweep{
    Q qs;
    U blocks=0,tried=0,passed=0,found=0;
    int code[1<<16];
    void test(W v){
        passed++;
        for(int b:qs)if(!pal(v,b))return;
        printf("found %s in %d %d %d %d\n",dec(v).c_str(),qs[0],qs[1],qs[2],qs[3]);
        found++;
    }
    static W plusmod(W x,W y,W m){
        auto r=x+y;return r>=m?r-m:r;
    }
    void interval(W A,W B,Q digits){
        // The first base is a power of two. Choose prefix lengths by
        // successively cutting the widest prefix interval. Stop when
        // one residue class leaves only a few possible values.
        Prefix u[4]={};
        W M=1;
        for(int i=0;i<4;i++){
            u[i].b=qs[i];u[i].mod=1;
            u[i].width=power(qs[i],digits[i]);
        }
        for(;;){
            int c=0;
            for(int j=1;j<4;j++)
                if(u[j].width>u[c].width)c=j;
            if(M*2>=u[c].width)break;
            int b=qs[c];
            if(u[c].k*2+1>digits[c])break;
            u[c].k++;u[c].mod*=b;M*=b;
            u[c].width/=b;
        }
        W h=u[0].width,base=A-A%h;
        // r is the residue of n-base modulo M, obtained by combining
        // the reversed prefixes with the Chinese remainder theorem.
        W r=(M-base%M)%M;
        for(int k=0;k<4;k++){
            auto& p=u[k];
            p.until=((A/p.width)+1)*p.width-base;
            if(p.mod==1)continue;
            W z=M/p.mod;
            U inv=inverse(U(z%p.mod),p.mod);
            U v=U(A/p.width);
            for(int j=0;j<p.k;j++){p.digit[j]=v%p.b;v/=p.b;}
            if(v)abort();
            auto term=[&](U val){return W(((unsigned __int128)val*inv)%p.mod)*z;};
            r=plusmod(r,term(reversed(U(A/p.width),p.b,p.k)),M);
            // Adding one to the prefix clears j trailing digits of b-1
            // and increments the next digit. The first group's origin
            // advances by h at the same time.
            U t=p.mod;
            for(int j=0;j<p.k;j++){
                p.delta[j]=term((t+t/p.b)%p.mod);
                if(k==0)p.delta[j]=(p.delta[j]+M-h%M)%M;
                t/=p.b;
            }
        }
        int bits=qs[0]==2?1:qs[0]==4?2:3;
        int places=min(16/bits,(digits[0]-2*u[0].k)/2);
        if(places<0)abort();
        int mask=(1<<(places*bits))-1;
        int high=max(0,bits*(digits[0]-u[0].k-places));
        int low=u[0].k*bits;
        for(int i=0;i<=mask;i++)code[i]=int(reversed(i,qs[0],places));
        W left=A-base,finish=B-base;
        for(;;){
            int at=u[0].until<=u[1].until?0:1;
            if(u[2].until<u[at].until)at=2;
            if(u[3].until<u[at].until)at=3;
            W right=min(finish,u[at].until);
            if(right>left){
                blocks++;
                // Within a constant-prefix interval, all possible values
                // of n-base are congruent to r. Check the next pairs of
                // digits in the power-of-two base before full reversal.
                W v=r;
                if(v<left){
                    v+=M;
                    if(v<left)v+=((left-v+M-1)/M)*M;
                }
                for(;v<right;v+=M){
                    tried++;
                    if(code[int(v>>low)&mask]==(int(v>>high)&mask))test(base+v);
                }
            }
            if(right==finish)break;
            if(at==0){
                base+=h;finish-=h;
                for(auto& t:u)t.until-=h;
                right=0;
            }
            r=plusmod(r,u[at].next(),M);
            u[at].until+=u[at].width;
            left=right;
        }
    }
    void run(W limit){
        for(W A=11;A<limit;){
            W B=limit;int multiple=1;Q d{};
            for(int i=0;i<4;i++){
                int b=qs[i];W p=1;
                while(p<=A){p*=b;d[i]++;}
                B=min(B,p);
                if(d[i]%2==0)multiple=lcm(multiple,b+1);
            }
            // A palindrome of even length in base b is divisible by b+1.
            // No positive palindrome in base c is divisible by c.
            bool ok=true;
            for(int b:qs)if(multiple%b==0)ok=false;
            if(ok)interval(A,B,d);
            A=B;
        }
    }
};
int main(int argc,char**argv){
    setbuf(stdout,nullptr);
    int k=argc>1?atoi(argv[1]):20,first=argc>2?atoi(argv[2]):0,parts=argc>3?atoi(argv[3]):1;
    if(k<2||k>53||first<0||first>=parts)return 1;
    W N=power(10,k);int idx=0,len=0;
    printf("n from 11 up to but excluding 10^%d. Part %d of %d\n",k,first,parts);
    for(int b:{2,4,8})for(int c:{3,9}){
        if(idx++%parts!=first)continue;
        Sweep f;f.qs={b,c,5,7};
        f.run(N);len++;
        printf("bases %d %d 5 7 intervals %llu candidates %llu tests %llu hits %llu seconds %.3f\n",b,c,f.blocks,f.tried,f.passed,f.found,clock1());
    }
    printf("done %d sets\n",len);
}
