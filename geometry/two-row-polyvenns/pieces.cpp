// Direct enumeration of unordered families of polyominoes, n <= 4.
// No word-order rule, prefix expansion, or division by a group order.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <set>
#include <vector>
using namespace std;
template<int n>struct Direct{
  static constexpr int N=1<<n, W=N/2, ALL=(1<<N)-1;
  using Family=array<int,n>;
  vector<int> candidates;
  set<Family> classes;
  Family chosen;
  uint64_t total=0;
  // Column-major numbering. Each pair of bits is a vertical edge.
  bool connected(int m) {
    int p=m&-m;
    for(;;){
      int q=m&(p|(p<<2)|(p>>2)|((p&0x5555)<<1)|((p&0xaaaa)>>1));
      if(q==p)return q==m;
      p=q;
    }
  }
  int reflect(int x,int s){
    int y=0;
    for(int i=0;i<N;++i)if(x&(1<<i)){
      int j=((s&1)?i^1:i);
      if(s&2)j^=N-2;
      y|=1<<j;
    }
    return y;
  }
  void visit(int start,int t,array<int,N> cells){
    if(t==n){
      ++total;
      Family smallest=chosen;
      for(int a=1;a<4;++a){
        Family other;
        for(int j=0;j<n;++j)other[j]=reflect(chosen[j],a);
        sort(other.begin(),other.end());
        smallest=min(smallest,other);
      }
      classes.insert(smallest);
      return;
    }
    for(int j=start;j<(int)candidates.size();++j){
      int mask=candidates[j];
      bool ok=true;
      array<int,N> next{};
      for(int i=0;i<(1<<t);++i){
        int x=cells[i]&mask;
        if(popcount((unsigned)x)!=(N>>(t+1))){ok=false;break;}
        next[2*i]=x;next[2*i+1]=cells[i]^x;
      }
      if(!ok)continue;
      chosen[t]=mask;
      visit(j+1,t+1,next);
    }
  }
  void run(){
    for(int mask=1;mask<ALL;++mask)
      if(popcount(unsigned(mask))==W && connected(mask))candidates.push_back(mask);
    visit(0,0,{ALL});
    cout<<n<<" sets; "<<candidates.size()<<" placed pieces; "<<total<<" families; "<<classes.size()<<" orbits\n";
  }
};
int main(){Direct<2>().run();Direct<3>().run();Direct<4>().run();}
