// A lower bound, not an enumeration of every two-row polyVenn.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <unordered_set>
#include <vector>
using namespace std;
using U=uint32_t;
using W=uint64_t;
using Board=array<uint16_t,32>;
struct Hash {
    size_t operator()(const Board &x) const {
        W h=17327;
        for (U v:x) h=(h^v)*1099511628211ULL;
        return h;
    }
};
int united(int p){return (p | (p>>6))&63;}
int single(int p){return (p ^ (p>>6))&63;}
int col(int a,int b){return min(a,b)+64*max(a,b);}
int price(int p,int q){
    U s=single(p)&single(q);
    U m=popcount(s&(p^q));
    return popcount(U(united(p)^united(q)))+2*min(m,popcount(s)-m);
}
bool check(const Board &x){
    W mask=0;
    int p=0,d=0;
    for(U q:x){
        d+=price(p,q);
        mask|=(1ULL<<(q&63))|(1ULL<<(q>>6));
        p=q;
    }
    return mask==~0ULL && d+price(p,0)==12;
}
// Rename the bits in order of their column counts. Discard ties.
bool canon(Board &x){
    array<W,6> sig{};
    for(U p:x){
        U a=united(p),b=(p>>6)&p;
        for(int j=0;j<6;++j) sig[j]=4*sig[j]+((a>>j)&1)+((b>>j)&1);
    }
    U bit[6];
    for(int j=0;j<6;++j){
        int t=0;
        for(int k=0;k<6;++k){
            if(k!=j && sig[k]==sig[j])return false;
            t+=sig[k]<sig[j];
        }
        bit[j]=1u<<t;
    }
    U trans[64]={};
    for(U u=1;u<64;++u)trans[u]=trans[u&(u-1)]|bit[countr_zero(u)];
    for(auto &p:x)p=col(trans[p&63],trans[p>>6]);
    return true;
}
unordered_set<Board,Hash> seen;
vector<const Board*> pending;
array<uint64_t,32> each{};
uint64_t total=0,cap=400000;
void add(Board x){
    if((x[31]&63)!=0 || !canon(x))return;
    auto [it,ok]=seen.insert(x);
    if(!ok)return;
    if(!check(x))abort();
    pending.push_back(&*it);
    int r=0;
    for(int i=1;i<32;++i)r+=!(single(x[i-1])&single(x[i]));
    ++each[r];
    total+=1ULL<<r;
}
int main(int argc,char **argv){
    if(argc>=2)cap=stoull(argv[1]);
    ifstream stream(argc>2?argv[2]:"trees.txt");
    if(!stream)abort();
    int a[64];
    while(stream>>a[0]){
        for(int j=1;j<64;++j)if(!(stream>>a[j]) || a[j]<0 || a[j]>63)abort();
        if(a[0]<0 || a[0]>63)abort();
        Board b;
        for(int i=0;i<32;++i)b[i]=col(a[i],a[i+32]);
        if((b[0]&63)==0)reverse(b.begin(),b.end());
        if(!check(b))abort();
        add(b);
    }
    size_t pos=0;
    for(;pos<pending.size() && pending.size()<cap;++pos){
        Board x=*pending[pos];
        if(pos%10000==0)cerr<<pos<<" explored, "<<pending.size()<<" found, "<<total<<" diagrams"<<endl;
        const auto at=[&](int i){return i<0||i==32?0:(int)x[i];};
        for(int i=0;i<31;++i)for(int j=i+1;j<32;++j){
            int l=at(i-1),p=x[i],q=x[j],r=at(j+1);
            // Reverse an interval of columns.
            if(j<31 && price(l,q)+price(p,r)==price(l,p)+price(q,r)){
                Board y=x;
                reverse(y.begin()+i,y.begin()+j+1);
                add(y);
            }
            // Exchange one word from each of two columns.
            int h=at(i+1),k=at(j-1);
            auto subtotal=[&](int m,int n){
                return price(l,m)+price(n,r)+(i+1==j?price(m,n):price(m,h)+price(k,n));
            };
            int old=subtotal(p,q);
            for(int u:{0,6})for(int v:{0,6}){
                int s=col((p>>(6-u))&63,(q>>v)&63);
                int t=col((q>>(6-v))&63,(p>>u)&63);
                if(subtotal(s,t)!=old)continue;
                Board y=x;
                y[i]=s;y[j]=t;
                add(y);
            }
        }
    }
    cout<<"unordered boards visited "<<pos<<"\n";
    for(int r=0;r<32;++r)if(each[r])cout<<r<<" free joins: "<<each[r]<<" boards\n";
    cout<<seen.size()<<" boards, "<<total<<" diagrams\n";
    if(argc>3){
        ofstream out(argv[3]);
        for(auto x:pending){
            for(int u:{0,6})for(int i=0;i<32;++i)out<<(((*x)[i]>>u)&63)<<(u==6 && i==31?'\n':' ');
        }
    }
}
