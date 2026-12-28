// Exhaustive full-symmetry oddities by growing unions of placement supports.
// Manas Agarwal with OpenAI Codex, 2026. MIT license.
// Usage: ./allshapes <greatest odd order> <least odd order> <search node limit> <key>
// Read pentacubes.txt in the current directory. A cutoff is NOT an exclusion.
// Each "unfinished" line must be checked separately with the SAT verifier.
#include <fstream>
#include <numeric>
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
string key;
int axisMax=0,axisGCD=0,checker=0,shadeMax=0;
int parnum(Pt p){return (abs(p[0])%2)*4+(abs(p[1])%2)*2+(abs(p[2])%2);}
void get_tiles(){
    ifstream input("pentacubes.txt");
    string item;int f=0;
    while(input>>item>>f){
        for(auto &p:model)for(auto &u:p)if(!(input>>u))abort();
        if(item==key)break;
    }
    if(item!=key || (f!=24 && f!=48))abort();
    int shades[8]={};
    for(auto p:model){
        checker+=parity(p);
        ++shades[parnum(p)];
    }
    checker=abs(checker);
    shadeMax=*max_element(shades,shades+8);
    for(int i=0;i<3;++i){
        int d=0;
        for(auto p:model)d+=(p[i]%2?-1:1);
        axisGCD=gcd(axisGCD,abs(d));axisMax=max(axisMax,abs(d));
    }
    set<Piece> done;
    vector<Piece> todo{model};
    if(f==48){
        auto ref=model;
        for(auto &p:ref)p[0]=-p[0];
        todo.push_back(ref);
    }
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
    if(tiles.size()>48 || relative.size()!=5*tiles.size())abort();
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
int nrows,counts[512],choices[512][240],rootlist[5],nr;
bool used[512];
Row tile[24000],answer[100];
array<U,5> bits[24000];
U flag[512][4];
struct Move{int q,h;U mask;};
Move removed[120000];
int top;
int attach(int r){
    int base=top;
    for(int i:tile[r])used[i]=true;
    for(int i:tile[r]){
        for(int block=0;block<4;++block)while(flag[i][block]){
            int t=choices[i][64*block+countr_zero(flag[i][block])];
            for(int h=0;h<5;++h){
                int q=tile[t][h];
                U bit=bits[t][h],b=1ULL<<(bit%64);int segment=int(bit/64);
                removed[top++]={q,segment,b};flag[q][segment]^=b;
            }
        }
    }
    return base;
}
void undoRow(int r,int base){
    while(top>base){Move m=removed[--top];flag[m.q][m.h]|=m.mask;}
    for(int i:tile[r])used[i]=false;
}
U calls,limit;
bool stopped;
bool search(int depth,int left){
    if(++calls>limit){stopped=true;return false;}
    if(!left)return true;
    int sel=-1,best=241;
    for(int j=1;j<=vol;++j)if(!used[j]){
        int c=0;for(U a:flag[j])c+=popcount(a);if(!c)return false;
        if(c<best){sel=j;best=c;}
    }
    for(int block=0;block<4;++block)for(U u=flag[sel][block];u;u&=u-1){
        int r=choices[sel][block*64+countr_zero(u)];
        int m=attach(r);
        bool ok=search(depth+1,left-1);
        undoRow(r,m);
        if(ok){answer[depth]=tile[r];return true;}
        if(stopped)return false;
    }
    return false;
}
void insert(Row p,bool root){
    if(nrows>=24000)abort();
    if(root)rootlist[nr++]=nrows;
    int h=0;
    for(int u:p){
        if(counts[u]>=240)abort();
        bits[nrows][h++]=counts[u];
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
        for(int h=0;h<4;++h){
            int left=clamp(counts[i]-64*h,0,64);
            flag[i][h]=left==64?~0ULL:(1ULL<<left)-1;
        }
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
    if(abs(color)>n*checker || color%checker)return;
    ++z.boards;
    for(int i=count;i--;)if(!possible(active[i]))return;
    ++z.feasible;
    vol=0;
    for(int j=0;j<count;++j)for(int p:ptr[active[j]]->orbit){
        pos[++vol]=p;at[p]=vol;
    }
    if(vol!=size || pos[1])abort();
    bool valid=true;
    int shades[8]={},diff=0;
    for(int j=0;j<count;++j){
        int p=active[j];
        int odd=(p%D)%2+(p/D%D)%2+(p/D/D)%2;
        if(odd==0)shades[0]+=w[p];
        if(odd==1)for(int t:{1,2,4})shades[t]+=w[p]/3;
        if(odd==2)for(int t:{3,5,6})shades[t]+=w[p]/3;
        if(odd==3)shades[7]+=w[p];
    }
    for(int j=0;j<8;++j){
        if(shades[j]>n*shadeMax)valid=false;
        diff+=(j&1?-1:1)*shades[j];
    }
    if(diff%axisGCD || abs(diff)>n*axisMax)valid=false;
    calls=0;stopped=false;
    if(valid && solve()){
        ++z.yes;
        cout<<key<<' '<<n;
        for(int j=0;j<n;++j)for(int q:answer[j])cout<<' '<<pos[q];
        cout<<endl;
    }
    if(stopped){
        ++z.unsure;
        cerr<<"unfinished "<<key<<" "<<n;
        for(int j=0;j<count;++j)cerr<<' '<<active[j]/D/D<<','<<active[j]/D%D<<','<<active[j]%D;
        cerr<<endl;
    }
    z.visited+=calls;
    for(int j=1;j<=vol;++j)at[pos[j]]=0;
}
using Choice=array<int,4>;
bool excluded[N];
vector<Choice>* avail[N];
bool coveredBy(Choice a,Choice b){
    // Is a a subset of b? 0 is always occupied.
    for(int x:a)if(x && find(b.begin(),b.end(),x)==b.end())return false;
    return true;
}
int amount(Choice a){int c=0;for(auto q:a)if(q)c+=w[q];return c;}
void setup(int q){
    auto &s=prepare(q);
    vector<Choice> a;
    for(auto t:s.tests){
        auto z=unique(t.begin(),t.end());
        fill(z,t.end(),0);
        sort(t.begin(),t.end());
        if(any_of(t.begin(),t.end(),[](int x){return !w[x];}))continue;
        a.push_back(t);
    }
    sort(a.begin(),a.end(),[](auto x,auto y){return amount(x)<amount(y);});
    auto &v=*(avail[q]=new vector<Choice>());
    for(auto t:a){
        bool ok=true;
        for(auto &b:v)if(coveredBy(b,t)){ok=false;break;}
        if(ok)v.push_back(t);
    }
}
// Earlier possible supports are forbidden when choosing a later one.
// A linked list indexes the clauses on each of their missing orbits.
int links[N],last=0;
struct Link{int prev;int var;Choice req;};
Link ban[30000];
bool conflict(int q){
    for(int i=links[q];i;i=ban[i].prev){
        const auto &a=ban[i].req;
        if(picked[a[0]] && picked[a[1]] && picked[a[2]] && picked[a[3]])return true;
    }
    return false;
}
void forbid(Choice a){
    for(int x:a)if(!picked[x]){
        if(last>=29999)abort();
        ban[++last]={links[x],x,a};links[x]=last;
    }
}
uint64_t attempts,unions;
void candidate(int q,int cur,int end,int ct,int size,int color);
void grow(int cur,int end,int ct,int size,int color){
    if(++unions%10000000==0)cerr<<"unions "<<unions<<" choices "<<attempts<<endl;
    if(size>=low && size%5==0)inspect(size,ct,color);
    if(size+6>high)return;
    for(int i=cur;i<end;++i){
        int p=queueQ[i];
        if(picked[p] || size+w[p]>high)continue;
        picked[p]=true;
        if(!conflict(p)){
            active[ct]=p;
            candidate(p,i+1,end,ct+1,size+w[p],color+delta[p]);
        }
        picked[p]=false;
        excluded[p]=true;
    }
    for(int i=cur;i<end;++i)excluded[queueQ[i]]=false;
}
void candidate(int q,int cur,int end,int ct,int size,int color){
    ++attempts;
    if(!avail[q])setup(q);
    int old=last;
    for(const auto &a:*avail[q]){
        if(excluded[a[0]]|excluded[a[1]]|excluded[a[2]]|excluded[a[3]])continue;
        int k=ct,v=size,d=color;
        bool invalid=false;
        for(int p:a)if(!picked[p]){
            v+=w[p];
            if(v>high){invalid=true;break;}
            active[k++]=p;picked[p]=1;
            if(conflict(p)){invalid=true;break;}
            d+=delta[p];
        }
        if(!invalid){
            int tail=end;
            for(int i=ct-1;i<k;++i){
                int t=active[i];
                for(int z=0;z<deg[t];++z){
                    int y=neigh[t][z];
                    if(!picked[y] && !exposed[y] && v+w[y]<=high){
                        queueQ[tail++]=y;exposed[y]=true;
                    }
                }
            }
            grow(cur,tail,k,v,d);
            while(tail>end)exposed[queueQ[--tail]]=false;
        }
        for(int j=ct;j<k;++j)picked[active[j]]=false;
        if(k==ct && !invalid)break;
        if(!invalid)forbid(a);
    }
    while(last>old){
        auto &m=ban[last--];links[m.var]=m.prev;
    }
}
int main(int argc,char**argv){
    if(argc<5)return 1;
    key=argv[4];
    high=5*stoi(argv[1]);low=5*stoi(argv[2]);limit=stoull(argv[3]);
    if(high>465 || low<5 || high<low || low/5%2==0)return 1;
    get_tiles();
    init((high-1)/6);
    active[0]=0;picked[0]=exposed[0]=true;
    candidate(0,0,0,1,1,1);
    for(int n=low/5;5*n<=high;n+=2){
        auto &s=stat[n];
        cerr<<key<<" "<<n<<" supported "<<s.seen<<" parity "<<s.boards<<" local "<<s.feasible<<" calls "<<s.visited<<" limited "<<s.unsure<<" solutions "<<s.yes<<endl;
    }
    cerr<<"unions "<<unions<<" choices "<<attempts<<endl;
}
