// Independent enumeration by breadth-first exposure of chamber cells.
// The only input tile is the chiral G, defined by four directed steps.
#include <array>
#include <algorithm>
#include <bit>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <vector>
using namespace std;
using U=uint64_t;
using Pt=array<int,3>;
using Piece=array<Pt,5>;
constexpr int D=86,N=D*D*D,B=177;
int lattice[B*B*B];
int *at=lattice+B*B*B/2;
int flat(Pt p){return p[0]+B*(p[1]+B*p[2]);}
int id(Pt p){
    for(int &x:p)x=abs(x);
    sort(p.begin(),p.end());
    return p[2]*D*D+p[1]*D+p[0];
}
int parity(Pt p){return (p[0]+p[1]+p[2])%2==0?1:-1;}
Pt plusPoint(Pt a,Pt b){return {a[0]+b[0],a[1]+b[1],a[2]+b[2]};}
Pt minusPoint(Pt a,Pt b){return {a[0]-b[0],a[1]-b[1],a[2]-b[2]};}
vector<Piece> tiles,relative;
Piece model{};
void get_tiles(){
    model={{{0,0,0},{1,0,0},{1,1,0},{1,1,1},{2,1,1}}};
    set<Piece> done;
    vector<Piece> todo{model};
    while(!todo.empty()){
        auto t=todo.back();todo.pop_back();
        if(!done.insert(t).second)continue;
        Piece a=t,b=t;
        for(auto &p:a)p={p[1],-p[0],p[2]};
        for(auto &p:b)p={p[0],p[2],-p[1]};
        todo.push_back(a);todo.push_back(b);
    }
    set<Piece> s,r;
    for(auto p:done){
        sort(p.begin(),p.end());
        for(auto v:p){
            Piece t;
            for(int j=0;j<5;++j)t[j]=minusPoint(p[j],v);
            r.insert(t);
            if(v==p.front())s.insert(t);
        }
    }
    tiles.assign(s.begin(),s.end());
    relative.assign(r.begin(),r.end());
    if(tiles.size()!=12 || relative.size()!=60)abort();
}
int w[N],delta[N],deg[N],neigh[N][6],queueQ[600],active[100];
bool picked[N],exposed[N];
using Reqs=array<int,4>;
struct Support{
    vector<Reqs> tests;
    vector<int> orbit;
};
map<int,Support> bank;
Support* ptr[N];
Support &prepare(int q){
    if(ptr[q])return *ptr[q];
    auto &s=bank[q];ptr[q]=&s;
    Pt a={q%D,q/D%D,q/D/D};
    set<Reqs> tests;
    for(const auto&t:relative){
        Reqs v{};
        int k=0;
        for(auto p:t){
            int u=id(plusPoint(a,p));
            if(u!=q)v[k++]=u;
        }
        sort(v.begin(),v.end());
        tests.insert(v);
    }
    s.tests.assign(tests.begin(),tests.end());
    set<int> orbit;
    do{
        for(int r:{-1,1})for(int t:{-1,1})for(int u:{-1,1})
            orbit.insert(flat({r*a[0],t*a[1],u*a[2]}));
    }while(next_permutation(a.begin(),a.end()));
    s.orbit.assign(orbit.begin(),orbit.end());
    if(int(s.orbit.size())!=w[q])abort();
    return s;
}
bool possible(int q){
    auto &s=ptr[q]?*ptr[q]:prepare(q);
    for(const auto &a:s.tests)
        if(picked[a[0]] & picked[a[1]] & picked[a[2]] & picked[a[3]])return true;
    return false;
}
void init(int r){
    for(int z=0;z<=r;++z)for(int y=0;y<=z;++y)for(int x=0;x<=y;++x){
        Pt p={x,y,z};
        int q=id(p);
        int mul=48;
        if(!x)mul/=2;
        if(!y)mul/=2;
        if(!z)mul/=2;
        if(x==z)mul/=6;
        else if(x==y || y==z)mul/=2;
        w[q]=mul;delta[q]=parity(p)*mul;
        for(int k=0;k<3;++k)for(int j:{-1,1}){
            auto u=p;
            u[k]+=j;
            int v=id(u);
            if(v/D/D>r)continue;
            if(find(neigh[q],neigh[q]+deg[q],v)==neigh[q]+deg[q])neigh[q][deg[q]++]=v;
        }
    }
}
int pos[512],vol;
using Row=array<int,5>;
int nrows,counts[512],choices[512][60],rootlist[5],nr;
bool used[512];
Row tile[6000],answer[100];
array<U,5> bits[6000];
U flag[512];
struct Move{int q;U mask;};
Move removed[31000];
int top;
int attach(int r){
    int base=top;
    for(int i:tile[r])used[i]=true;
    for(int i:tile[r]){
        while(flag[i]){
            int t=choices[i][countr_zero(flag[i])];
            for(int h=0;h<5;++h){
                int q=tile[t][h];
                U b=bits[t][h];
                removed[top++]={q,b};flag[q]^=b;
            }
        }
    }
    return base;
}
void undoRow(int r,int base){
    while(top>base){Move m=removed[--top];flag[m.q]|=m.mask;}
    for(int i:tile[r])used[i]=false;
}
U calls,limit;
bool stopped;
bool search(int depth,int left){
    if(++calls>limit){stopped=true;return false;}
    if(!left)return true;
    int sel=-1,best=61;
    for(int j=1;j<=vol;++j)if(!used[j]){
        int c=popcount(flag[j]);if(!c)return false;
        if(c<best){sel=j;best=c;}
    }
    for(U u=flag[sel];u;u&=u-1){
        int r=choices[sel][countr_zero(u)];
        int m=attach(r);
        bool ok=search(depth+1,left-1);
        undoRow(r,m);
        if(ok){answer[depth]=tile[r];return true;}
        if(stopped)return false;
    }
    return false;
}
void insert(Row p,bool root){
    if(root)rootlist[nr++]=nrows;
    int h=0;
    for(int u:p){
        if(counts[u]>=60)abort();
        bits[nrows][h++]=1ULL<<counts[u];
        choices[u][counts[u]++]=nrows;
    }
    tile[nrows++]=p;
}
bool solve(){
    nrows=nr=0;calls=0;stopped=false;
    fill(counts+1,counts+vol+1,0);
    for(auto q:model){
        Row p;bool ok=true;
        for(int j=0;j<5;++j)if(!(p[j]=at[flat(minusPoint(model[j],q))])){ok=false;break;}
        if(ok)insert(p,true);
    }
    if(!nr)return false;
    for(int k=2;k<=vol;++k){
        int a=pos[k];
        for(auto &v:tiles){
            Row p;
            bool ok=true;
            for(int j=0;j<5;++j)if((p[j]=at[a+flat(v[j])])<2){ok=false;break;}
            if(ok)insert(p,false);
        }
    }
    for(int i=1;i<=vol;++i){
        if(!counts[i])return false;
        flag[i]=(1ULL<<counts[i])-1;
    }
    for(int j=0;j<nr;++j){
        int r=rootlist[j];int m=attach(r);
        bool ok=search(1,vol/5-1);
        undoRow(r,m);
        if(ok){answer[0]=tile[r];return true;}
        if(stopped)return false;
    }
    return false;
}
struct Stats{U seen=0,boards=0,feasible=0,visited=0,unsure=0,yes=0;};
Stats stat[100];
U tested=0,allnodes=0;
int high,low;
void inspect(int size,int count,int color){
    int n=size/5;
    auto &z=stat[n];
    ++z.seen;
    if(abs(color)>n)return;
    ++z.boards;
    for(int i=count;i--;)if(!possible(active[i]))return;
    ++z.feasible;
    vol=0;
    for(int j=0;j<count;++j)for(int p:ptr[active[j]]->orbit){
        pos[++vol]=p;at[p]=vol;
    }
    if(vol!=size || pos[1])abort();
    if(solve()){
        ++z.yes;
        cout<<n;
        for(int j=0;j<n;++j)for(int q:answer[j])cout<<' '<<pos[q];
        cout<<endl;
    }
    if(stopped){
        ++z.unsure;
        cerr<<"incomplete "<<n;
        for(int j=0;j<count;++j)cerr<<' '<<active[j];
        cerr<<endl;
    }
    z.visited+=calls;
    for(int j=1;j<=vol;++j)at[pos[j]]=0;
}
// Breadth-first discovery. Each orbit is offered only the first time
// any of its neighbours is accepted. Decisions made earlier stay fixed.
void generate(int pos0,int end,int count,int size,int color){
    if(++allnodes%50000000==0)cerr<<"prefixes "<<allnodes<<endl;
    if(size>=low && size%5==0)inspect(size,count,color);
    if(size+6>high)return;
    for(int i=pos0;i<end;++i){
        int q=queueQ[i],now=size+w[q];
        if(now>high)continue;
        int top0=end;
        active[count]=q;picked[q]=true;
        for(int j=0;j<deg[q];++j){
            int p=neigh[q][j];
            if(!exposed[p] && w[p]+now<=high){
                exposed[p]=true;queueQ[top0++]=p;
            }
        }
        generate(i+1,top0,count+1,now,color+delta[q]);
        while(top0>end)exposed[queueQ[--top0]]=false;
        picked[q]=false;
    }
}
int main(int argc,char **argv){
    if(argc<4)return 1;
    high=5*stoi(argv[1]);low=5*stoi(argv[2]);limit=stoull(argv[3]);
    if(high>465 || low<5)return 1;
    get_tiles();
    init((high-1)/6);
    active[0]=0;picked[0]=exposed[0]=true;
    queueQ[0]=id({0,0,1});exposed[queueQ[0]]=true;
    generate(0,1,1,1,1);
    for(int n=low/5;5*n<=high;n+=2){
        auto &s=stat[n];
        cerr<<n<<" solids "<<s.seen<<" parity "<<s.boards<<" local "<<s.feasible<<" calls "<<s.visited<<" limited "<<s.unsure<<" solutions "<<s.yes<<endl;
    }
}
