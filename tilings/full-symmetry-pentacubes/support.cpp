// Grow connected unions of complete tile supports in the chamber.
// Used for the one-handed G, with the direct exact-cover test in independent.cpp.
#define main original_main
#include "independent.cpp"
#undef main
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
    if(argc<4)return 1;
    high=5*stoi(argv[1]);low=5*stoi(argv[2]);limit=stoull(argv[3]);
    if(high>465 || low<5 || high<low || low/5%2==0)return 1;
    get_tiles();
    init((high-1)/6);
    active[0]=0;picked[0]=exposed[0]=true;
    candidate(0,0,0,1,1,1);
    for(int n=low/5;5*n<=high;n+=2){
        auto &s=stat[n];
        cerr<<n<<" supported "<<s.seen<<" parity "<<s.boards<<" local "<<s.feasible<<" calls "<<s.visited<<" limited "<<s.unsure<<" solutions "<<s.yes<<endl;
    }
    cerr<<"unions "<<unions<<" choices "<<attempts<<endl;
}
