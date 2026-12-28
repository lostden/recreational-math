// Small point-symmetric packings. Manas Agarwal with OpenAI Codex.
// Coordinates packed x + 81 y + 81^2 z. Radius at most 4*9 = 36.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Tile=array<int,5>;
constexpr int R=81*81*81;
unsigned char grid[R],deltas[R*2];
unsigned char *used=grid+R/2, *nearby=deltas+R;
Tile placed[10];
vector<Tile> tiles,roots;
string name;
int limit;
long long nodes[10],hits;
void record(){
    hits++;
    cout<<name<<' '<<limit;
    for(int i=0;i<limit;i++)for(int x:placed[i])cout<<' '<<x;
    cout<<'\n';
}
// need contains precisely the missing opposites of occupied cubes.
// All missing cubes must be covered by the r remaining pieces.
void visit(int *need,int n,int r){
    ++nodes[r];
    if(!n){
        if(!r)record();
        return;
    }
    if(n>5*r || !r)return;
    int first=0,b=(5*r-n)/2;
    if(r==1 && n==5){
        Tile a;
        copy_n(need,5,a.begin());sort(a.begin(),a.end());
        placed[limit-1]=a;
        for(int i=4;i>=0;--i)a[i]-=a[0];
        if(binary_search(tiles.begin(),tiles.end(),a))record();
        return;
    }
    if(r<=4 && n>r){
        // Vertices joined when they could be in one piece.
        // Partition into at most r cliques of size at most five.
        // Take an independent set by deleting closed neighborhoods.
        unsigned g[26],alive=(1u<<n)-1;
        for(int i=0;i<n;++i){
            unsigned a=0;
            for(int j=0;j<n;++j)a|=unsigned(nearby[need[i]-need[j]])<<j;
            g[i]=a;
            // At most b new opposite pairs for the entire extension.
            // A tile through need[i] can contain a self-pair only if
            // the opposite of one of its cells is within reach.
            if(b<=3&&popcount(a)<5-b){
                int p=need[i];
                if(!nearby[2*p] && popcount(a)<3-b)return;
                if(abs(p)>4*81*81 && popcount(a)<5-b)return;
            }
        }
        int sum=0,least=n+1;
        for(int i=0;i<n;++i){
            int d=popcount(g[i]);
            sum+=60/min(d,5);
            if(d<least)least=d,first=i;
        }
        if(sum>60*r)return;
        alive&=~g[first];
        for(int t=1;alive;t++){
            if(t>=r)return;
            int low=n+1,choice=0;
            for(unsigned s=alive;s;s&=s-1){
                int j=countr_zero(s),v=popcount(g[j]&alive);
                if(v<low){choice=j;low=v;if(v==1)break;}
            }
            alive&=~g[choice];
        }
    }
    int p=need[first],out[46];
    for(auto& offsets:tiles){
        int a=p+offsets[0],c=p+offsets[1],d=p+offsets[2],e=p+offsets[3],f=p+offsets[4];
        if(used[a]|used[c]|used[d]|used[e]|used[f])continue;
        Tile v={a,c,d,e,f};
        int touch=used[-a]+used[-c]+used[-d]+used[-e]+used[-f];
        if(touch+b<5){
            if(touch+b<3 || a+f>f-a || a+f<a-f)continue;
            int pairs=0;
            for(int i=0;i<5;++i)for(int j=i+1;j<5;++j)pairs+=v[i]==-v[j];
            if(touch+pairs+b<5)continue;
        }
        placed[limit-r]=v;
        for(int x:v)used[x]=1;
        int k=0;
        for(int i=0;i<n;++i)if(!used[need[i]])out[k++]=need[i];
        for(int x:v)if(!used[-x])out[k++]=-x;
        visit(out,k,r-1);
        for(int x:v)used[x]=0;
    }
}
int main(int argc,char**argv){
    if(argc<2)return 1;
    int cap=stoi(argv[1]);if(cap<1||cap>9)return 1;
    // In + mode enumerate at the specified size only. Smaller
    // closed cores are handled by a separate two-tile extension.
    bool extra=argc>2 && string(argv[2])=="+";
    ifstream in("tiles.dat");
    int A,B;int count=0;
    while(in>>name>>A>>B){
        roots.resize(A);tiles.resize(B);
        for(auto& a:roots)for(int& x:a)in>>x;
        for(auto& a:tiles)for(int& x:a)in>>x;
        if(!in)return 1;
        if(argc>2 && find(argv+2,argv+argc,name)==argv+argc)continue;
        count++;
        sort(tiles.begin(),tiles.end());
        fill_n(deltas,R*2,0);
        for(auto& a:tiles)for(int x:a)nearby[x]=1;
        for(limit=extra?cap:1;limit<=cap;limit+=2){
            auto t=chrono::steady_clock::now();
            hits=0;fill_n(nodes,10,0);
            for(auto &a:roots){
                placed[0]=a;
                for(int x:a)used[x]=1;
                int D[5],k=0;
                for(int x:a)if(!used[-x])D[k++]=-x;
                visit(D,k,limit-1);
                for(int x:a)used[x]=0;
            }
            cout.flush();cerr<<name<<' '<<limit<<" hits "<<hits<<" counts";
            for(int i=limit;i--;)cerr<<' '<<nodes[i];
            cerr<<" time "<<chrono::duration<double>(chrono::steady_clock::now()-t).count()<<endl;
            if(hits)break;
        }
    }
    return count==0;
}
