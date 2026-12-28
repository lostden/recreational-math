// Prime Puzzles 1294. Manas Agarwal with OpenAI Codex.
// clang++ -std=c++17 -O3 -march=native make.cpp -o make
// ./make 22359 B 20261228 B22359.msq
// ./make 63027 A 20261228 A63027.msq
// The output is an explicit permutation in the compact MSQ1 format.
// The decoder/validator is a separate program. It does not need this search.
#include "primes.hpp"
#include <array>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <numeric>
#include <random>
#include <string>
#include <tuple>
#include <vector>
using namespace std;
using I=long long;
using D=__int128;
using Clock=chrono::steady_clock;
auto started=Clock::now();
double now(){return chrono::duration<double>(Clock::now()-started).count();}
struct Change{int i,j;char direction;};
struct Option{I gain;int i,j,step;};
struct PairSum{
    // A replacement on a collision can only lose an opportunity, never
    // create a false one. The full signed sum is always compared.
    struct Slot{I value;int stamp;short a,b;};
    Slot table[65536]={};
    int stamp=0;
    Slot& access(I x){return table[(uint64_t(x)*0x9e3779b97f4a7c15ULL)>>48];}
    bool four(const vector<Option>& a,I target,vector<Option>& picked){
        stamp++;
        int n=int(a.size());
        for(int step=1;2*step<=n;step++){
            for(int i=0;i<n;i++){
                int j=i+step;if(j>=n)j-=n;
                I v=a[i].gain+a[j].gain;
                const auto& z=access(target-v);
                if(z.stamp==stamp&&z.value==target-v&&i!=z.a&&i!=z.b&&j!=z.a&&j!=z.b){
                    picked.push_back(a[i]);picked.push_back(a[j]);
                    picked.push_back(a[z.a]);picked.push_back(a[z.b]);return true;
                }
                access(v)={v,stamp,short(i),short(j)};
            }
        }
        return false;
    }
} sums;
struct Maker{
    const int n;
    char type;
    mt19937_64 rng;
    I seed,maximum=0,magic=0;
    vector<int> column,block,offset,inverse,zig;
    vector<int> designation,step,where;
    vector<int> active[3];
    vector<uint64_t> row,col;
    vector<I> least;
    vector<Change> swaps;
    vector<int32_t> deltas[2];
    struct Cell{int i,j;I before=0,after=0;};
    vector<Cell> diagonal[2];
    vector<vector<pair<int,int>>> at;
    vector<I> diagonalSum=vector<I>(2,0);
    int randomInt(int m){return int(rng()%m);}
    int wrap(int u)const{return u>=n?u-n:u<0?u+n:u;}
    void permute(vector<int>& order){
        for(int i=int(order.size())-1;i>0;i--)swap(order[i],order[randomInt(i+1)]);
    }
    Maker(int side,char t,I randomSeed):n(side),type(t),rng(randomSeed),seed(randomSeed),
        column(n),block(n,-1),offset(n),inverse(n),zig(n),designation(n,-1),step(n),where(n),
        row(n),col(n),least(n),at(n){
        for(int i=0;i<n;i++){
            offset[i]=randomInt(n);
            zig[i]=i%2?n-1-i/2:i/2;
        }
    }
    void plan(bool ordinary=true){
        // Disjoint pairs of consecutive cyclic diagonals are reserved
        // separately for vertical, horizontal and diagonal corrections.
        vector<int> used(n,0),pairs(n/2);
        iota(pairs.begin(),pairs.end(),0);permute(pairs);
        for(int group=0;group<3;group++){
            auto reserve=[&](int d){
                int k=2*pairs.back();pairs.pop_back();
                int a;
                for(int t=0;;t++){
                    if(t>10000)throw runtime_error("No free assignment");
                    a=randomInt(n);
                    if(0<=a+d&&a+d<n&&!used[a]&&!used[a+d])break;
                }
                block[k]=a;block[k+1]=a+d;used[a]=used[a+d]=1;
                step[k]=d;
                designation[k]=designation[k+1]=group;
                where[k]=where[k+1]=int(active[group].size());
                active[group].push_back(k);
            };
            int copies=group==2?14:7;
            for(int k=2;k<=n/4&&k<=65536;k*=2)for(int r=0;r<copies;r++){
                reserve(k);reserve(-k);
            }
            int fine=min(n>700000?848:512,n/20)*(group==2?2:1);
            for(int r=0;r<fine;r++)reserve(r%2?1:-1);
        }
        vector<int> unused;
        for(int i=0;i<n;i++)if(!used[i])unused.push_back(i);
        permute(unused);
        for(int k=0;k<n;k++){
            if(block[k]<0){block[k]=unused.back();unused.pop_back();}
            inverse[block[k]]=k;
        }
        // Estimate the size of a block to find a column permutation
        // with sensible diagonal sums. No estimates enter the certificate.
        vector<double> mid(n);
        double target=0,high=0;
        for(int k=0;k<n;k++){
            double r=(block[k]+0.5)*n,u=log(r),v=log(u);
            mid[k]=r*(u+v-1+(v-2)/u-(v*v-6*v+11)/(2*u*u));
            target+=mid[k];high=max(high,mid[k]);
        }
        iota(column.begin(),column.end(),0);permute(column);
        auto pairAt=[&](int d,int i,int j){return mid[wrap((d?n-1-i:i)+j)];};
        double e[2]={-target,-target};
        for(int d=0;d<2;d++)for(int i=0;i<n;i++)e[d]+=pairAt(d,i,column[i]);
        for(int t=0;t<900000;t++){
            double old=e[0]*e[0]+e[1]*e[1];
            if(old<high*high*1e-7)break;
            int i=randomInt(n),j=randomInt(n),a=column[i],b=column[j];
            double f[2];
            for(int d=0;d<2;d++)f[d]=e[d]+pairAt(d,i,b)+pairAt(d,j,a)-pairAt(d,i,a)-pairAt(d,j,b);
            if(f[0]*f[0]+f[1]*f[1]<old){
                swap(column[i],column[j]);e[0]=f[0];e[1]=f[1];
            }
        }
        if(!ordinary)return;
        for(int d=0;d<2;d++)for(int i=0;i<n;i++){
            int j=column[d?n-1-i:i],k=wrap(i+j);
            diagonal[d].push_back({i,j});
            at[k].push_back({d,i});
            if(j<n-1)at[wrap(k+1)].push_back({d+2,i});
        }
        for(int g=0;g<2;g++)deltas[g].resize(size_t(n)*active[g].size());
        printf("Planned %c%d using seed %lld, %zu vertical, %zu horizontal and %zu diagonal blocks. %.2fs\n",
               type,n,seed,active[0].size(),active[1].size(),active[2].size(),now());
    }
    void collect(){
        vector<I> p(n),value(n);int t=0,place=0;
        auto next=[&](I prime){
            p[place++]=prime;if(place<n)return;
            int k=inverse[t++];
            least[k]=p.front();
            if(p.back()-p.front()>numeric_limits<int32_t>::max()/2)throw runtime_error("Block too wide");
            int u=offset[k],j=k;
            for(int i=0;i<n;i++){
                I v=p[zig[u]];value[i]=v;
                row[i]+=v;col[j]+=v;
                if(++u==n)u=0;
                if(--j<0)j=n-1;
            }
            for(auto [which,i]:at[k]){
                Cell& c=diagonal[which%2][i];
                if(which<2){c.before=value[i];diagonalSum[which]+=value[i];}
                else c.after=value[i];
            }
            // Differences are stored relative to the first member of each
            // prime block, so an entire square is never resident in memory.
            int group=designation[k];
            if(group==0||group==1){
                int32_t* diff=deltas[group].data()+size_t(where[k])*n;
                int a=active[group][where[k]];
                int sign=a==k?-1:1;
                int l=group?a:int(k!=a);
                for(int i=0;i<n;i++){
                    diff[i]+=sign*int32_t(value[l]-p[0]);
                    if(group){if(--l<0)l=n-1;}
                    else if(++l==n)l=0;
                }
            }
            if(t%(n/10)==0)printf("Read %lld entries through %lld in %.2fs\n",I(t)*n,p.back(),now());
            maximum=p.back();place=0;
        };
        if(type=='A')next(1);
        first_primes::generate(I(n)*n-(type=='A'),next);
        if(place||t!=n)throw runtime_error("Entry count");
        D all=accumulate(row.begin(),row.end(),D(0));
        if(all%n!=0||all/n>numeric_limits<I>::max())throw runtime_error("Invalid order");
        magic=I(all/n);
        if((magic-n)%2)throw runtime_error("Odd sum");
        printf("Largest prime %lld, magic sum %lld. Diagonal errors %lld and %lld. %.2fs\n",
               maximum,magic,diagonalSum[0]-magic,diagonalSum[1]-magic,now());
    }
    bool protectedCell(int i,int j)const{return j==column[i]||j==column[n-1-i];}
    void fix(vector<Option>& candidates,I goal,char direction,int number){
        if(!goal)return;
        if(goal%2)throw runtime_error("Parity");
        vector<Option> small,large,chosen;
        for(auto& a:candidates)(abs(a.step)==1?small:large).push_back(a);
        I residual=goal;
        // Large differences first, then one exact four-term sum.
        while(residual!=0){
            int best=-1;I error=abs(residual);
            for(int k=0;k<int(large.size());k++){
                I loss=abs(residual-large[k].gain);
                if(loss<error){best=k;error=loss;}
            }
            if(best<0)break;
            residual-=large[best].gain;
            chosen.push_back(large[best]);
            large[best]=large.back();large.pop_back();
        }
        if(residual&&!sums.four(small,residual,chosen)){
            // Try a few more short differences explicitly if needed.
            while(residual&&!small.empty()){
                int best=0;
                for(int k=1;k<int(small.size());k++)
                    if(abs(residual-small[k].gain)<abs(residual-small[best].gain))best=k;
                chosen.push_back(small[best]);residual-=small[best].gain;
                small[best]=small.back();small.pop_back();
                if(!residual||sums.four(small,residual,chosen))break;
            }
        }
        I sum=0;
        for(auto& z:chosen)sum+=z.gain;
        if(sum!=goal){
            printf("No exact exchange for %c %d target %lld remaining %lld choices %zu\n",direction,number,goal,residual,candidates.size());
            throw runtime_error("Try another seed");
        }
        for(auto& z:chosen){
            swaps.push_back({z.i,z.j,direction=='D'?'D':'R'});
            if(direction=='D'){
                row[z.i]+=z.gain;row[z.i+1]-=z.gain;
            }else{
                col[z.j]+=z.gain;col[z.j+1]-=z.gain;
            }
        }
    }
    void balance(){
        vector<Option> opts;
        for(int d=0;d<2;d++){
            opts.clear();
            for(auto [i,j,x,y]:diagonal[d]){
                int k=wrap(i+j);
                if(designation[k]!=2||!step[k])continue;
                if(j==n-1||protectedCell(i,j+1)||column[i]==column[n-1-i])continue;
                opts.push_back({y-x,i,j,step[k]});
            }
            fix(opts,magic-diagonalSum[d],'X',d);
            printf("Diagonal %d balanced, %zu exchanges so far. %.2fs\n",d,swaps.size(),now());
        }
        for(int g=0;g<2;g++){
            auto& totals=g?col:row;I maximumShift=0;
            for(int c=0;c+1<n;c++){
                opts.clear();
                for(int k:active[g]){
                    int i=g?wrap(k-c):c,j=g?c:wrap(k-c);
                    if(protectedCell(i,j)||protectedCell(i+1-g,j+g))continue;
                    I amount=least[k+1]-least[k]+deltas[g][size_t(where[k])*n+c];
                    opts.push_back({amount,i,j,step[k]});
                }
                I need=I(uint64_t(magic)-totals[c]);
                maximumShift=max(maximumShift,abs(need));
                fix(opts,need,g?'R':'D',c);
                if(totals[c]!=magic)throw runtime_error("Unbalanced");
            }
            if(totals.back()!=magic)throw runtime_error("Last line");
            printf("Balanced %s, %zu exchanges, largest shift %lld. %.2fs\n",g?"columns":"rows",swaps.size(),maximumShift,now());
        }
    }
    void write(const char* path){
        FILE *out=fopen(path,"wb");
        if(!out)throw runtime_error("Cannot create output");
        fprintf(out,"MSQ1 %c %d %lld %lld %zu\n",type,n,maximum,magic,swaps.size());
        for(int k=0;k<n;k++)fprintf(out,"%d %d %d\n",block[k],offset[k],column[k]);
        for(auto [i,j,t]:swaps)fprintf(out,"%c %d %d\n",t,i,j);
        if(ferror(out)||fclose(out))throw runtime_error("Write failed");
        printf("Wrote %s in %.2fs\n",path,now());
    }
};
#ifndef MSQ_LIBRARY
int main(int argc,char**argv){
    setbuf(stdout,nullptr);
    if(argc!=5){puts("Usage: make ORDER A_or_B SEED FILE.msq");return 1;}
    int n=atoi(argv[1]);char t=argv[2][0];
    if(n<6000||n>650000||(t!='A'&&t!='B'))return 1;
    try{
        Maker m(n,t,atoll(argv[3]));
        m.plan();m.collect();m.balance();m.write(argv[4]);
    }catch(const exception& e){fprintf(stderr,"%s\n",e.what());return 2;}
}
#endif
