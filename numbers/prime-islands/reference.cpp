// Independent full-grid count, no libraries. Manas Agarwal with OpenAI Codex.
// c++ -O3 -std=c++17 reference.cpp -o reference
// ./reference 15 1 39   checks starts 1,3,...,39, all on order 15.
// ./reference 12 1 1 7  skips all multiples of the first seven primes.
// Stores a bit for each odd number and each grid cell. Order 15 needs
// about 260 MiB. Order 16 needs about 1 GiB. Diagonals are excluded.
#include <algorithm>
#include <chrono>
#include <cstdlib>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
using U=uint64_t;
using I=int64_t;
struct Bits{
    vector<U> m;
    Bits(U n):m((n+63)/64){}
    inline bool get(U p)const{return (m[p>>6]>>(p&63))&1;}
    inline void mark(U p){m[p>>6]|=U(1)<<(p&63);}
    inline void clear(U p){m[p>>6]&=~(U(1)<<(p&63));}
};
struct Grid{
    I size,pitch;
    Bits composite,occupied,excluded;
    U limit;int m;
    U index=0,cells=0;
    Grid(int n,U last,int depth):size(I(1)<<n),pitch(size+64),
        composite(U(size)*size*(depth==1?1:5)+last/2+128),occupied((size+2)*pitch),
        excluded(depth==1?0:U(size)*size*5+128),m(depth){
        // Bit i denotes 2i+1. Use 64-bit arithmetic through the last odd label.
        limit=U(size)*size*(m==1?1:5)+last/2+128;
        composite.mark(0);
        for(U p=3;p*p/2<limit;p+=2)if(!composite.get(p/2))
            for(U k=p*p/2;k<limit;k+=p)composite.mark(k);
        int primes[]={2,3,5,7,11,13,17,19};
        for(int j=1;j<m;j++){
            int p=primes[j];
            for(U k=p/2;k<limit;k+=p)excluded.mark(k);
        }
    }
    inline void cell(I address){
        if(m>1){
            while(index<limit&&excluded.get(index))index++;
            if(index>=limit)throw runtime_error("Insufficient label range");
        }
        if(!composite.get(index)){occupied.mark(address);cells++;}
        index++;
    }
    // Trace the curve by recursive changes of basis. x and y are signed
    // memory strides. The last quadrant reverses and interchanges them.
    void draw(I side,I at,I x,I y){
        if(side==2){cell(at);cell(at+y);cell(at+y+x);cell(at+x);return;}
        I h=side/2;
        draw(h,at,y,x);
        draw(h,at+h*y,x,y);
        draw(h,at+h*(x+y),x,y);
        draw(h,at+(side-1)*x+(h-1)*y,-y,-x);
    }
    void run(int n,U f){
        cells=0;index=m==1?f>>1:1;
        draw(size,pitch+1,1,pitch);
        if(m==1&&index!=(f>>1)+U(size)*size)throw runtime_error("Cell count");
        vector<U> counts,stack;
        U seen=0;
        for(U word=0;word<occupied.m.size();word++){
            while(occupied.m[word]){
                U pos=word*64+__builtin_ctzll(occupied.m[word]);
                occupied.clear(pos);
                stack.clear();stack.push_back(pos);
                for(size_t i=0;i<stack.size();i++){
                    U k=stack[i];
                    for(U j:{k-1,k+1,k-pitch,k+pitch})if(occupied.get(j)){
                        occupied.clear(j);stack.push_back(j);
                    }
                }
                size_t len=stack.size();
                if(counts.size()<=len)counts.resize(len+1);
                counts[len]++;seen+=len;
            }
        }
        if(seen!=cells)throw runtime_error("Component total");
        if(m==1)cout<<"REFERENCE "<<n<<" "<<f<<" "<<cells;
        else cout<<"WHEEL "<<n<<" "<<m<<" "<<cells;
        for(size_t i=1;i<counts.size();i++)cout<<" "<<counts[i];
        cout<<endl;
    }
};
int main(int argc,char** argv){
    if(argc!=4&&argc!=5)return 1;
    int m=argc==5?atoi(argv[4]):1;
    int n=atoi(argv[1]);
    U first=strtoull(argv[2],nullptr,10),last=strtoull(argv[3],nullptr,10);
    if(n<1||n>16||!first||!(first&1)||first>last||last>100000001ULL)return 1;
    auto start=chrono::steady_clock::now();
    if(m<1||m>8||(m>1&&(n>13||first!=1||last!=1)))return 1;
    Grid g(n,last,m);
    for(U f=first;f<=last;f+=2){
        g.run(n,f);
        cout<<"Time "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
    }
}
