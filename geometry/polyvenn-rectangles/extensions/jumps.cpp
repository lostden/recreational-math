// A balanced-split search for rectangular polyVenn diagrams.
// Manas Agarwal with OpenAI Codex, 2026. MIT license.
// Usage: jumps 15 151 13562 example 480
// Arguments: order, width, seed, output prefix, time limit in seconds.
#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
using V=vector<int>;
using B=vector<unsigned char>;
uint64_t seed;
uint32_t nextword(){seed^=seed<<7;seed^=seed>>9;return uint32_t(seed^(seed>>32));}
int pick(int n){return uint64_t(nextword())*n>>32;}
double real01(){return nextword()*(1.0/4294967296.0);}
Clock::time_point beginTime;
double elapsed(){return chrono::duration<double>(Clock::now()-beginTime).count();}
string out;
int W,H,N,n,S,M;
V label,cells,successor,idx,group,beginG,off;
B black;
int loops,pinch,faces;
struct Link {int x,y;};
Link undo[10];
int used;
int quick[512];
void initQuick(){
    for(int m=0;m<512;m++){
        int c=m>>8,p=0,k=0,f=0;
        for(int i=0;i<8;i+=2){
            int a=m>>i&1,b=m>>((i+2)&7)&1,d=m>>(i+1)&1;
            k+=a;
            f+=a&b&d;
            if((a^d)&&(b^d))p+=(1-c*2)*(d*2-1);
        }
        quick[m]=2*p+(f==k?-1:abs(k-f-1));
    }
}
inline int delta(int z){
    int m=(black[z-S])|(black[z-S+1]<<1)|(black[z+1]<<2)|(black[z+S+1]<<3)
        |(black[z+S]<<4)|(black[z+S-1]<<5)|(black[z-1]<<6)|(black[z-S-1]<<7)|(black[z]<<8);
    return quick[m];
}
// Each cell has four ports in a cyclic order. For each edge of the graph
// of black cell centres, exchange the successors of the two incident ports.
// The resulting cycles follow the boundary of a small thickening of the
// graph. Omit isolated white cells and the tiny faces of complete 2x2s.
// On each level, keep one marked port per block of 16. The next
// level is the reversed cyclic order induced on those marks. Starting
// from disjoint 4-cycles, every induced permutation is the identity.
array<V,10> level;
void clearLevels(){
    int k=int(successor.size());
    for(int i=0;k>32;i++){
        k=(k+15)/16;
        level[i].resize(k);
        iota(level[i].begin(),level[i].end(),0);
    }
}
inline bool marked(int a){
    return ((unsigned(a>>4)*0x9e3779b9u)>>28)==unsigned(a&15);
}
// Exchange the outgoing arcs at x and y. The return value is +1 when
// a cycle splits, -1 when two merge. If one of the two affected arcs
// contains no marked port, no higher level changes. Otherwise the first
// marks along the arcs exchange predecessors. In reversed order this is
// another exchange of successors.
int splice(V& perm,int k,int x,int y){
    int a=perm[x],b=perm[y];
    swap(perm[x],perm[y]);
    if(perm.size()<=32){
        while(a!=x&&a!=y)a=perm[a];
        return a==y?1:-1;
    }
    bool f=marked(a),g=marked(b);
    while(!f||!g){
        if(!f){
            if(a==x)return -1;
            if(a==y)return 1;
            a=perm[a];
            f=marked(a);
        }
        if(!g){
            if(b==y)return -1;
            if(b==x)return 1;
            b=perm[b];
            g=marked(b);
        }
    }
    return splice(level[k],k+1,a>>4,b>>4);
}
inline void linkPorts(int x,int y){
    loops+=splice(successor,0,x,y);
}
inline void join(int z,int d){
    int x=4*z+d,y=4*(z+off[d])+(d^2);
    undo[used++]={x,y};
    linkPorts(x,y);
}
inline int dface(int a,int b,int c){return (a&b&c);}
inline int dpinch(int a,int b,int c){return ((a^c)&(b^c))*(2*c-1);}
inline void toggle(int z){
    int u=black[z-S],r=black[z+1],d=black[z+S],l=black[z-1];
    int ur=black[z-S+1],dr=black[z+S+1],dl=black[z+S-1],ul=black[z-S-1];
    int sign=black[z]?-1:1;
    faces+=sign*(dface(u,r,ur)+dface(r,d,dr)+dface(d,l,dl)+dface(l,u,ul));
    pinch+=sign*(dpinch(u,r,ur)+dpinch(r,d,dr)+dpinch(d,l,dl)+dpinch(l,u,ul));
    if(u)join(z,0);
    if(r)join(z,1);
    if(d)join(z,2);
    if(l)join(z,3);
    black[z]^=1;
}
void init(){
    loops=M;pinch=faces=0;clearLevels();
    for(int z=0;z<M;z++)for(int j=0;j<4;j++)successor[4*z+j]=4*z+(j+1)%4;
    for(int z:cells)if(black[z]){
        if(black[z+1])linkPorts(4*z+1,4*(z+1)+3);
        if(black[z+S])linkPorts(4*z+2,4*(z+S));
    }
    for(int z:cells){
        int a=black[z],b=black[z+1],c=black[z+S],d=black[z+S+1];
        faces+=a&b&c&d;pinch+=(a^b)&(a^c)&(a^d^1);
    }
}
inline int score(){
    return loops-(M-(N+1)/2)-faces-1+2*pinch;
}
void emit(){
    ofstream f(out+".txt");
    for(int z:cells)f<<label[z]<<(z%S==W?'\n':' ');
}
void fillgroups(int b){
    beginG.assign((1<<b)+1,0);
    for(int z:cells)beginG[1+label[z]]++;
    partial_sum(beginG.begin(),beginG.end(),beginG.begin());
    V curs=beginG;group.resize(N);
    for(int z:cells)group[curs[label[z]]++]=z;
}
void chooseFocus(V& focus){
    focus.clear();
    if(pinch>0)for(int z:cells){
        int a=black[z],b=black[z+1],c=black[z+S],d=black[z+S+1];
        if((a^b)&(a^c)&(a^d^1)){
            focus.push_back(z);focus.push_back(z+S);focus.push_back(z+1);focus.push_back(z+S+1);
        }
    }
    B seen(M,1);
    for(int i:cells)seen[i]=0;
    V q;
    for(int i:cells)if(!seen[i]){
        int co=black[i];
        seen[i]=1;q.clear();q.push_back(i);
        bool boundary=false;
        for(int j=0;j<int(q.size());++j){
            int a=q[j],x=a%S;
            if(a<2*S||a>=H*S||x==1||x==W)boundary=true;
            for(int d:off){
                int u=a+d;
                if(seen[u]||co!=black[u])continue;
                seen[u]=1;q.push_back(u);
            }
        }
        if((!co&&!boundary)||(co&&int(q.size())<=N/4)){
            for(int a:q){
                focus.push_back(a);
                for(int d:off){
                    int u=a+d;
                    if(u>=S&&u<(H+1)*S&&u%S>=1&&u%S<=W&&co!=black[u])focus.push_back(u);
                }
            }
        }
    }
}
void localMoves(V& focus){
    if(focus.empty()||int(focus.size())>N/85)return;
    int orig=int(focus.size());
    auto extend=[&](int z){
        for(int d:off){
            int x=z+d;
            if(x>=S&&x<(H+1)*S&&x%S>0&&x%S<=W)focus.push_back(x);
        }
    };
    for(int j=0;j<orig;j++){
        int x=focus[j];
        extend(x);
        int g=label[x],l=beginG[g],r=beginG[g+1];
        for(int i=l;i<min(l+5,r);i++)if(group[i]!=x)extend(group[i]);
    }
    int upto=int(focus.size());
    for(int j=orig;j<upto;j++)extend(focus[j]);
    for(int i=0;i<4*orig;i++)focus.push_back(focus[i%orig]);
}
bool split(int b,int cycles,double deadline){
    fillgroups(b);
    int best=100000000;
    B saved=black;
    V focus;
    vector<double> pr(M);
    for(int cycle=0;cycle<cycles&&elapsed()<deadline;cycle++){
        double T=cycle==0?.28:.15+.19*real01();
        if(cycle%20==0){
            fill(black.begin(),black.end(),0);
            double x0=real01()*W,y0=real01()*H,u=real01()*6.28;
            double a=.1+real01(),c=.1+real01();
            for(int z:cells){
                double x=(z%S-1-x0),y=z/S-1-y0;
                pr[z]=sin(x*a+y*.1+u)+cos(y*c-x*.2-u)+real01()*.22;
            }
            for(int g=0;g<(1<<b);g++){
                int l=beginG[g],r=beginG[g+1],m=(l+r+1)/2;
                nth_element(group.begin()+l,group.begin()+m,group.begin()+r,[&](int i,int j){return pr[i]>pr[j];});
                for(int j=l;j<m;++j)black[group[j]]=1;
            }
        }else{
            black=saved;
            for(int g=0;g<(1<<b);g++)partition(group.begin()+beginG[g],group.begin()+beginG[g+1],[](int z){return black[z];});
        }
        for(int j=0;j<N;j++)idx[group[j]]=j;
        init();int s=score();
        if(s<best){best=s;saved=black;}
        focus.clear();
        for(int sweep=0;sweep<90&&s&&elapsed()<deadline;sweep++){
            chooseFocus(focus);
            int len=focus.size();
            if(s<max(5,N/600))localMoves(focus);
            int steps=focus.empty()?N:min(N/2,max({1000,len*2,s*16}));
            for(int tr=0;tr<steps&&s;tr++){
                int x=(!focus.empty()&&pick(12))?focus[pick(focus.size())]:cells[pick(N)];
                int g=label[x],l=beginG[g],r=beginG[g+1],m=(l+r+1)/2;
                if(m==r)continue;
                int i=idx[x],j=i<m?m+pick(r-m):l+pick(m-l);
                int y=group[j],e=delta(y);
                for(int z=1;e>0&&z<min(6,m-l);z++){
                    int k=i<m?m+pick(r-m):l+pick(m-l);
                    int v=delta(group[k]);
                    if(v<e){e=v;j=k;y=group[j];}
                }
                int cap=s+int(-log(1.0-real01())*T);
                if(e+delta(x)>cap-s+1&&pick(10)>0&&s>20)continue;
                used=0;
                int c0=loops,p0=pinch,f0=faces;
                toggle(x);toggle(y);
                int t=score();
                if(t>cap){
                    while(used){auto [a,c]=undo[--used];linkPorts(a,c);}
                    loops=c0;pinch=p0;faces=f0;black[x]^=1;black[y]^=1;
                    continue;
                }
                swap(group[i],group[j]);idx[y]=i;idx[x]=j;
                s=t;
                if(!s)break;
            }
            if(s<=best){saved=black;best=s;}
            if(sweep%5==0)cerr<<elapsed()<<" bit "<<b<<" round "<<cycle<<" sweep "<<sweep<<" excess "<<s<<" pinch "<<pinch<<" focus "<<focus.size()<<" steps "<<steps<<endl;
            T=max(.131,.962*T);
            if(sweep>=40&&s>0&&s<100&&sweep%10==0)T=.18+real01()*.083;
        }
        if(s==0){
            init();if(score()!=0)abort();
            for(int z:cells)label[z]|=int(black[z])<<b;
            emit();return true;
        }
        cerr<<elapsed()<<" restart "<<cycle<<" bit "<<b<<" best "<<best<<" final "<<s<<endl;
    }
    return false;
}
int main(int argc,char**argv){
    if(argc<6)return 1;
    n=atoi(argv[1]);W=atoi(argv[2]);
    if(n<2||n>25||W<2)return 1;
    N=(1<<n)-1;H=N/W;
    if(N%W||H<2)return 1;
    S=W+2;M=S*(H+2);
    off={-S,1,S,-1};
    initQuick();
    for(int y=1;y<=H;y++)for(int x=1;x<=W;x++)cells.push_back(x+y*S);
    seed=stoull(argv[3])*0x9e3779b97f4a7c15ull;
    out=argv[4];double deadline=stod(argv[5]);
    label.resize(M);black.resize(M);successor.resize(4*M);idx.resize(M);
    beginTime=Clock::now();
    int first=0;
    if(argc>7){
        ifstream f(argv[6]);first=atoi(argv[7]);
        for(int z:cells){if(!(f>>label[z]))return 1;label[z]&=(1<<first)-1;}
    }
    for(int b=first;b<n;b++){
        if(!split(b,120,deadline)){cerr<<"stuck at "<<b<<endl;return 2;}
        cerr<<elapsed()<<" bit "<<b<<" completed"<<endl;
    }
}
