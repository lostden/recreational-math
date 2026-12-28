// Rectangular Partridge packings. Manas Agarwal with OpenAI Codex.
// c++ -O3 -std=c++17 sky.cpp -o sky
// ./sky 7 4 3     tests one size and ratio; ./sky 7 tests all ratios.
// Optional final argument when testing one ratio is a node budget for scouting.
// A capped search does not prove nonexistence.
#include <algorithm>
#include <array>
#include <bitset>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <numeric>
#include <stdexcept>
#include <vector>
using namespace std;
using U=uint64_t;
using Stamp=chrono::steady_clock;
constexpr int D=784;
using Any=bitset<D+1>;
struct Ridge{int x,y;};
struct Placement{int x,y,d,e;};
struct Limit{};
struct Case{
    int n,p,q,T,W,H;
    int weight[9]={},copies[9]={};
    int cut=-1;
    U nodes=0,cap=0;
    Placement tiles[30];
    Any* available;
    vector<Any> store;
    vector<char> ready;
    Case(int n,int p,int q,U limit=0):n(n),p(p),q(q),T(n*(n+1)/2),W(q*T),H(p*T),cap(limit){
        if(n<2||n>7||q<1||q>p||p>T||gcd(p,q)!=1)throw invalid_argument("arguments");
        int v=1;
        for(int k=1;k<=n;k++){copies[k]=k;weight[k]=v;v*=k+1;}
        cut=v-1;
        store.resize(v);available=store.data();ready.resize(v);
        ready[0]=1;available[0].set(0);
    }
    inline const Any& lengths(int code){
        if(!ready[code]){
            int k=1;
            while((code/weight[k])%(k+1)==0)k++;
            const Any& A=lengths(code-weight[k]);
            available[code]=A|(A<<(p*k))|(A<<(q*k));
            ready[code]=1;
        }
        return available[code];
    }
    bool fill(int depth,int code,const Ridge* a,int size){
        if(!code)return true;
        ++nodes;
        if(cap&&nodes>cap)throw Limit{};
        const Any& valid=lengths(code);
        int pos=-1,best=1000000;
        for(int j=0;j<size;j++){
            int h=H-a[j].y;
            if(!valid[h])return false;
            if((j==0||a[j-1].y>a[j].y)&&a[j+1].y>a[j].y){
                int w=a[j+1].x-a[j].x;
                if(!valid[w])return false;
                int value=w*40+h;
                if(value<best){best=value;pos=j;}
            }
        }
        if(pos<0)throw runtime_error("No gap");
        const int x=a[pos].x,y=a[pos].y,w=a[pos+1].x-x,h=H-y;
        for(int k=n;k;k--)if(copies[k]){
            int next=code-weight[k];
            for(int flip=0;flip<1+(p!=q);flip++){
                int dx=(flip?p:q)*k,dy=(flip?q:p)*k;
                if(dx>w||dy>h)continue;
                const auto& allow=lengths(next);
                if(!allow[w-dx]||!allow[h-dy])continue;
                // A new horizontal line at the upper side of the piece:
                // test the two remaining spans at every neighboring level
                // crossed by this piece.
                bool legal=true;
                int level=y;
                for(int j=pos-1;j>=0&&a[j].y<y+dy;j--){
                    level=max(level,a[j].y);
                    if((!j||a[j-1].y>level)&&!allow[x-a[j].x]){legal=false;break;}
                }
                if(!legal)continue;
                level=y;
                for(int j=pos+1;j<size&&a[j].y<y+dy;j++){
                    level=max(level,a[j].y);
                    if(a[j+1].y>level&&!allow[a[j+1].x-x-dx]){legal=false;break;}
                }
                if(!legal)continue;
                Ridge b[32];int count=0;
                for(int j=0;j<pos;j++)b[count++]=a[j];
                if(!count||b[count-1].y!=y+dy)b[count++]={x,y+dy};
                if(dx<w)b[count++]={x+dx,y};
                for(int j=pos+1;j<size;j++)if(b[count-1].y!=a[j].y)b[count++]=a[j];
                b[count]={W,H+1};
                copies[k]--;
                tiles[depth]={x,y,k,flip};
                if(fill(depth+1,next,b,count))return true;
                copies[k]++;
            }
        }
        return false;
    }
    void report(){
        auto start=Stamp::now();
        Ridge first[]={{0,0},{W,H+1}};
        int found=0;
        try{found=fill(0,cut,first,1);}
        catch(Limit&){found=2;}
        printf("%s %d %d %d %llu %.4f\n",found==2?"LIMIT":found?"YES":"NO",n,p,q,(unsigned long long)nodes,chrono::duration<double>(Stamp::now()-start).count());
        if(found==1){
            printf("BOARD %d %d %d",n,p,q);
            for(int i=0;i<T;i++){
                auto [x,y,k,r]=tiles[i];
                printf(" %d,%d,%d,%d",x,y,k,r);
            }
            puts("");
        }
    }
};
int main(int argc,char**argv){
    setbuf(stdout,nullptr);
    if(argc<2)return 1;
    int n=atoi(argv[1]),m=n*(n+1)/2;
    if(argc>3){
        Case(n,atoi(argv[2]),atoi(argv[3]),argc>4?strtoull(argv[4],nullptr,10):0).report();
    }else for(int p=1;p<=m;p++)for(int q=1;q<=p;q++)if(gcd(p,q)==1){
        Case(n,p,q,argc==3?strtoull(argv[2],nullptr,10):0).report();
    }
}
