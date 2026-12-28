// Four-base palindromes. Manas Agarwal with OpenAI Codex.
// Part B handles all sets of four bases except the six pairwise coprime ones.
// clang++ -std=c++20 -O3 branch.cpp -o branch
// ./branch 50 checks 11 <= n < 10^50. Pass two further integers to run
// a single part, e.g. ./branch 37 0 3 for part 0 of 3.
// A final mode flag 1 checks all 126 sets, and 2 checks just the six
// pairwise coprime sets for cross-checking sweep.cpp.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using U = unsigned long long;
using W = unsigned _BitInt(192);
using D = unsigned _BitInt(384);
using Q = array<int,4>;
using Lows = array<U,4>;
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
struct Step{
    W high,low,old,mod;
    W offset[10];
    Lows rem[10];
    int base,slot,add[10][10];
};
struct Branch{
    Q qs;
    U nodes=0,tried=0,full=0,found=0;
    W begin[4],mod,recip;
    Lows powers;
    vector<Step> steps;
    int binary,first,last,mask;
    void test(W v){
        tried++;
        if(binary){
            int t=(int(v>>first)&mask),r=0;
            for(int a=mask;a;a>>=binary){
                r=(r<<binary)|(t&((1<<binary)-1));
                t>>=binary;
            }
            if(r!=(int(v>>last)&mask))return;
        }
        full++;
        for(int b:qs)if(!pal(v,b))return;
        printf("found %s in %d %d %d %d\n",dec(v).c_str(),qs[0],qs[1],qs[2],qs[3]);
        found++;
    }
    void visit(int k,W A,W B,W r,const Lows &res){
        nodes++;
        if(k==int(steps.size())){
            // floor((2^192 - 1)/mod) is a lower reciprocal. Multiplying
            // A by it and taking the high half gives floor(A/mod) or
            // one less. The two increments reach the first n >= A.
            W n=W((D(A)*recip)>>192)*mod+r;
            if(n<A)n+=mod;
            if(n<A)n+=mod;
            for(;n<B;n+=mod)test(n);
            return;
        }
        const auto& s=steps[k];
        int x=s.slot;
        int z=powers[x]?int((res[x]/U(s.low))%s.base):int((r/s.low)%s.base);
        W prefix=begin[x],left=prefix;
        for(int j=0;j<s.base&&left<B;++j,left+=s.high){
            W end=left+s.high;
            if(end<=A)continue;
            int t=s.add[z][j];
            if(t<0)continue;
            Lows next;
            for(int i=0;i<4;i++){
                U v=res[i]+s.rem[t][i];
                next[i]=v>=powers[i]?v-powers[i]:v;
            }
            begin[x]=left;
            visit(k+1,max(A,left),min(B,end),r+s.offset[t],next);
        }
        begin[x]=prefix;
    }
    void run(W N){
        for(W A=11;A<N;){
            Q lengths{},fixed{};
            W B=N;
            int E=1;
            vector<Step> events;
            for(int x=0;x<4;x++){
                int b=qs[x];W p=1;
                lengths[x]=1;
                while(p*b<=A){p*=b;lengths[x]++;}
                B=min(B,p*b);
                if(lengths[x]%2==0)E=lcm(E,b+1);
                for(W q=1;p>q;p/=b,q*=b){
                    Step s{};s.high=p;s.low=q;s.base=b;s.slot=x;events.push_back(s);
                }
                begin[x]=0;
            }
            // Even digit length in base b forces divisibility by b+1.
            // This rules out the interval if a required base divides E.
            bool skip=false;
            for(int b:qs)if(E%b==0)skip=true;
            if(skip){A=B;continue;}
            sort(events.begin(),events.end(),[](const auto& s,const auto& t){
                return s.high>t.high||(s.high==t.high&&s.base<t.base);
            });
            steps.clear();
            powers={1,1,1,1};
            mod=E;
            for(auto s:events){
                if(mod>=B-A)break;
                if(mod%s.low)abort();
                int b=s.base,f=1;
                // Splitting the residue modulo lcm(mod, b*low) accounts
                // for every possible value of the next low digit, once.
                while((mod*f)%(s.low*b))f++;
                if(f>b)abort();
                int stride=int((mod/s.low)%b);
                s.old=mod;s.mod=mod*f;
                for(int z=0;z<b;z++){
                    for(int j=0;j<b;j++)s.add[z][j]=-1;
                    for(int t=0;t<f;t++){
                        int j=(z+stride*t)%b;
                        if(s.add[z][j]!=-1)abort();
                        s.add[z][j]=t;
                    }
                }
                mod=s.mod;steps.push_back(s);
                fixed[s.slot]++;
                powers[s.slot]=(s.low*b>=(W(1)<<63))?0:U(s.low*b);
                if(mod>=s.high)break;
            }
            for(auto& s:steps){
                for(int t=0;t<int(s.mod/s.old);t++){
                    s.offset[t]=s.old*t;
                    for(int i=0;i<4;i++)s.rem[t][i]=powers[i]?U(s.offset[t]%powers[i]):0;
                }
            }
            // In bases 2, 4 or 8, test the next few pairs before doing
            // a full digit reversal. This filter is redundant.
            binary=0;mask=0;
            for(int i=0;i<4;i++){
                int b=qs[i];
                if(b!=2&&b!=4&&b!=8)continue;
                int t=b==2?1:b==4?2:3;
                int d=min(15/t,(lengths[i]-2*fixed[i])/2);
                if(d>0){
                    binary=t;first=t*fixed[i];last=t*(lengths[i]-fixed[i]-d);
                    mask=(1<<(t*d))-1;break;
                }
            }
            recip=~W(0)/mod;
            visit(0,A,B,0,Lows{});
            A=B;
        }
    }
};
int main(int argc,char**argv){
    setbuf(stdout,nullptr);
    int k=argc>1?atoi(argv[1]):20,first=argc>2?atoi(argv[2]):0,parts=argc>3?atoi(argv[3]):1;
    int mode=argc>4?atoi(argv[4]):0;
    if(k<2||k>53||first<0||first>=parts||mode<0||mode>2)return 1;
    W N=1;for(int i=0;i<k;i++)N*=10;
    printf("n from 11 up to but excluding 10^%d. Part %d of %d. Mode %d\n",k,first,parts,mode);
    int index=0,count=0;
    for(int a=2;a<8;a++)for(int b=a+1;b<=8;b++)for(int c=b+1;c<=9;c++)for(int d=c+1;d<=10;d++){
        bool coprime=a*b*c*d==lcm(lcm(a,b),lcm(c,d));
        if(mode==0&&coprime)continue;
        if(mode==2&&!coprime)continue;
        if(index++%parts!=first)continue;
        Branch f;f.qs={a,b,c,d};
        f.run(N);count++;
        printf("bases %d %d %d %d nodes %llu candidates %llu tests %llu hits %llu seconds %.3f\n",a,b,c,d,f.nodes,f.tried,f.full,f.found,clock1());
    }
    printf("done %d sets\n",count);
}
