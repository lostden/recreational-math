// All links of a tight point in a putative covering of 16 points by 36
// six-sets. Alternative column-by-column enumeration, C++20.
// Manas Agarwal with OpenAI Codex, 28 December 2026.
// Run ./columns16 > col.log, then python isolate16.py links16.txt col.log
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <cstdio>
using namespace std;

int weight[8192];
int firstBit(int m) { return countr_zero(unsigned(m)); }
template<int words> struct Set {
    uint64_t a[words]={};
    void add(int i) {a[i/64]|=uint64_t(1)<<(i%64);}
    void remove(const Set& b){for(int i=0;i<words;i++)a[i]&=~b.a[i];}
    void filter(const Set& b){for(int i=0;i<words;i++)a[i]&=b.a[i];}
    bool has(int i) const {return a[i/64]>>(i%64)&1;}
    bool any() const {uint64_t m=0;for(auto x:a)m|=x;return m!=0;}
};

constexpr int N=715;  // four-subsets of the thirteen rows
using LightSet=Set<12>;
using HeavySet=Set<128>;
LightSet everyLight,larger[N],narrow[N],triple[N],lightIn[13],prefix[8192];
HeavySet everyHeavy,allow[N][3],heavyIn[13],apart[8192];
int value[N],point[15],rowSize[13],extra[15],highSupport[15];
long long lowCount[15],outCount[15];

void setup(){
    int p=0;
    for(int m=0;m<8192;m++){
        weight[m]=popcount(unsigned(m));
        if(weight[m]==4){everyLight.add(p);value[p++]=m;}
    }
    for(int j=0;j<N;j++){
        int m=value[j];
        for(int k=0;k<N;k++){
            int overlap=weight[m&value[k]];
            if(k>j && overlap)larger[j].add(k);
            if(overlap==1)narrow[j].add(k);
            if(overlap==3)triple[j].add(k);
        }
        for(int t=0;t<8192;t++)if(!(t&m&~(m<<1)))prefix[t].add(j);
        for(int b=m;b;b&=b-1)lightIn[firstBit(b)].add(j);
    }
    for(int m=0;m<8192;m++)if(5<=weight[m] && weight[m]<=9){
        everyHeavy.add(m);
        for(int b=m;b;b&=b-1)heavyIn[firstBit(b)].add(m);
        for(int j=0;j<N;j++){
            int r=weight[m&value[j]];
            for(int e=0;e<=2;e++)if(r>=1 && r+e<=3)allow[j][e].add(m);
        }
        int complement=8191^m;
        for(int s=complement;s;s=(s-1)&complement)apart[m].add(s);
    }
}

// All low columns are fixed. Choose the remaining columns as a nondecreasing
// list of masks. Equal high masks are allowed. Only distinct rows count.
void high(int low,int i,int minMask,int slots,HeavySet candidates){
    int left=15-i;
    HeavySet now=candidates;
    for(int b=0;b<13;b++){
        if(rowSize[b]+left<5)return;
        if(rowSize[b]==5)now.remove(heavyIn[b]);
        if(rowSize[b]+left==5)now.filter(heavyIn[b]);
    }
    if(!now.any())return;
    if(left==1){
        int last=0;
        for(int b=0;b<13;b++)if(rowSize[b]==4)last|=1<<b;
        if(last<minMask || !now.has(last))return;
        highSupport[i]=last;
        for(int t=0;t<low;t++)highSupport[t]=value[point[t]];
        int rows[13]={};
        for(int j=0;j<15;j++)for(int b=highSupport[j];b;b&=b-1)
            rows[firstBit(b)]|=1<<j;
        for(int s=0;s<13;s++)for(int t=0;t<s;t++)if(rows[s]==rows[t])return;
        outCount[low]++;
        for(int j=0;j<15;j++)printf("%d%c",highSupport[j],j==14?'\n':' ');
        return;
    }
    for(int k=minMask/64;k<128;k++)for(auto a=now.a[k];a;a&=a-1){
        int m=64*k+countr_zero(a);
        if(m<minMask || slots-weight[m]<5*(left-1))continue;
        highSupport[i]=m;
        HeavySet next=candidates;
        next.remove(apart[m]);
        for(int j=0;j<low;j++){
            int q=point[j],d=weight[value[q]&m]-1;
            if(d){
                extra[j]+=d;
                next.filter(allow[q][extra[j]]);
            }
        }
        for(int b=m;b;b&=b-1)rowSize[firstBit(b)]++;
        high(low,i+1,m,slots-weight[m],next);
        for(int b=m;b;b&=b-1)rowSize[firstBit(b)]--;
        for(int j=0;j<low;j++)extra[j]-=weight[value[point[j]]&m]-1;
    }
}

// Each low column contains four rows, hence sixteen partners counted
// with multiplicity. It has exactly two repeat occurrences available.
void low(int n,int tied,LightSet future){
    lowCount[n]++;
    if(n>=10){
        HeavySet possible=everyHeavy;
        for(int j=0;j<n;j++)possible.filter(allow[point[j]][extra[j]]);
        if(possible.any())high(n,n,0,65-4*n,possible);
    }
    if(n==14)return;
    // Ties between rows depend on the prefix, so impose the tie condition
    // only on the next column. Do not permanently remove those candidates.
    LightSet now=future;
    now.filter(prefix[tied]);
    for(int k=0;k<12;k++)for(auto a=now.a[k];a;a&=a-1){
        int j=64*k+countr_zero(a),m=value[j];
        int used=-n;
        for(int b=m;b;b&=b-1)used+=rowSize[firstBit(b)];
        if(used>2)continue;
        LightSet next=future;
        next.filter(larger[j]);
        point[n]=j;
        extra[n]=used;
        for(int i=0;i<=n;i++){
            int p=point[i];
            if(i<n)extra[i]+=weight[m&value[p]]-1;
            if(extra[i]==2)next.filter(narrow[p]);
            if(extra[i]==1)next.remove(triple[p]);
        }
        for(int b=m;b;b&=b-1){
            int r=firstBit(b);
            if(++rowSize[r]==5)next.remove(lightIn[r]);
        }
        low(n+1,tied&~(m^(m<<1)),next);
        for(int b=m;b;b&=b-1)rowSize[firstBit(b)]--;
        for(int i=0;i<n;i++)extra[i]-=weight[m&value[point[i]]]-1;
    }
}
int main(){
    setup();
    low(0,8190,everyLight);
    for(int i=10;i<=14;i++)
        fprintf(stderr,"Low points %d prefixes %lld links %lld\n",i,lowCount[i],outCount[i]);
}
