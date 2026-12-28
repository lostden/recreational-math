// Test all unordered pairs on the numbered board.
#include <algorithm>
#include <array>
#include <bit>
#include <iostream>
#include <fstream>
#include <set>
#include <vector>
using namespace std;
using Mask=unsigned long long;
using Side=array<Mask,3>;
using Lock=array<Side,2>;
Side turn(Side a,bool flip){
    Side b{};
    for(int j=0;j<3;++j)while(a[j]){
        int q=countr_zero(a[j]),x=q%7,y=q/7;
        int t=flip?7*y+6-x:7*x+6-y;
        b[j]|=1ull<<t;
        a[j]&=a[j]-1;
    }
    return b;
}
Lock least(Side a,Side b){
    if(b<a)swap(a,b);
    Lock m={a,b};
    for(int i=0;i<8;++i){
        m=min(m,Lock{min(a,b),max(a,b)});
        a=turn(a,i==3);
        b=turn(b,i==3);
    }
    return m;
}
int main(int argc,char **argv){
    if(argc!=2)return 1;
    ifstream f(argv[1]);
    Side s;
    vector<Side> v;
    while(f>>s[0]>>s[1]>>s[2])v.push_back(s);
    sort(v.begin(),v.end());
    if(v.empty() || adjacent_find(v.begin(),v.end())!=v.end())return 1;
    set<Lock> found;
    long long n=0;
    for(int j=1;j<(int)v.size();++j){
        auto [a,b,c]=v[j];
        for(int i=0;i<j;++i){
            auto [p,q,r]=v[i];
            if((a&(p|q|r))|(b&(p|q))|(c&(p|r)))continue;
            ++n;
            found.insert(least(v[i],v[j]));
        }
    }
    cerr<<v.size()<<" boards, "<<n<<" compatible pairs, "<<found.size()<<" inequivalent."<<endl;
    for(auto& a:found){
        for(auto v:a)for(auto x:v)cout<<x<<' ';
        cout<<'\n';
    }
}
