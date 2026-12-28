// Search for the first odd tiling with a given group of symmetries.
// Manas Agarwal, with OpenAI Codex. C++20.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
using Tile=array<int,5>;
using Matrix=array<int,3>;
struct Root{int distance;Tile v;};
constexpr int B=111,R=B*B*B,C=R/2, ONE=B*B+B+1;
int start_offset[R],members[R],lengths[R],offset;
int *loc=start_offset+C;
unsigned char used_buffer[R],seen_buffer[R],reach_buffer[R*2];
auto used=used_buffer+C,live=seen_buffer+C,reach=reach_buffer+R;
Tile placed[10];
vector<Tile> pieces;
vector<Matrix> G;
string group_name,piece_name;
int goal,maxsize,mult;
int special;
long long nodes,tally,threshold;
bool timed;
bool connected(){
    bool attached[10]={true};
    int stack[10]={0},n=1;
    for(int j=0;j<n;++j){
        for(int k=0;k<goal;++k)if(!attached[k]){
            for(int x:placed[stack[j]]){
                for(int y:placed[k]){
                    int q=abs(x-y);
                    if(q==1 || q==B || q==B*B){attached[k]=true;break;}
                }
                if(attached[k]){stack[n++]=k;break;}
            }
        }
    }
    return n==goal;
}
void fill_orbit(int q){
    if(loc[q]>=0)return;
    int z=(q+C)/(B*B)-B/2,y=(q+C)/B%B-B/2,x=(q+C)%B-B/2;
    int t[7]={-z,-y,-x,0,x,y,z};
    int first=offset;
    for(auto g:G){
        int a=t[g[0]+3]+B*(t[g[1]+3]+B*t[g[2]+3]);
        if(loc[a]!=-1)continue;
        loc[a]=first;
        members[offset++]=a;
    }
    lengths[first]=offset-first;
}
void show(){
    if(special && !connected())return;
    tally++;
    cout<<group_name<<' '<<piece_name<<' '<<goal;
    for(int i=0;i<goal;++i)for(int q:placed[i])cout<<' '<<q;
    cout<<'\n';
}
void branch(const int *need,int n,int left);
inline void put(Tile t,const int *need,int n,int left){
    // The current closure has 5*(goal-left)+n cells. Charge whole
    // new orbits once, even if several of their cells are in t.
    int budget=5*left-n;
    int add[5],k=0;
    for(int q:t){
        if(live[q])continue;
        if(loc[q]<0)fill_orbit(q);
        int u=loc[q],j=0;
        while(j<k && add[j]!=u)++j;
        if(j==k){
            int r=lengths[u];
            if(budget<r)return;
            budget-=r;
            add[k++]=u;
        }
    }
    placed[goal-left]=t;
    if(left==1){
        // t avoids all earlier pieces. A closure of at most 5*goal
        // must therefore have exactly that size and be complete.
        show();
        return;
    }
    for(int q:t)used[q]=1;
    int next[45],m=0;
    for(int i=0;i<n;++i)if(!used[need[i]])next[m++]=need[i];
    for(int i=0;i<k;++i){
        int a=add[i],h=a+lengths[a];
        for(int j=a;j<h;++j){
            int q=members[j];
            live[q]=1;
            if(!used[q])next[m++]=q;
        }
    }
    if(m || special)branch(next,m,left-1);
    for(int i=0;i<k;++i){
        int a=add[i],h=a+lengths[a];
        for(int j=a;j<h;++j)live[members[j]]=0;
    }
    for(int q:t)used[q]=0;
}
void branch(const int *need,int n,int left){
    if(++nodes>threshold){timed=true;return;}
    if(!n){
        // For the two order-six groups without inversion, a closed
        // partial packing need not restrict to a smaller odd example.
        // A connected completion must attach at some boundary cell.
        vector<int> border;
        for(int j=0;j<goal-left;++j)
            for(int q:placed[j])for(int step:{1,-1,B,-B,B*B,-B*B})
                if(!used[q+step])border.push_back(q+step);
        sort(border.begin(),border.end());
        border.erase(unique(border.begin(),border.end()),border.end());
        for(int q:border)for(auto &u:pieces){
            Tile v;
            bool ok=true;
            for(int i=0;i<5;++i)if(used[v[i]=q+u[i]]){ok=false;break;}
            if(ok)put(v,nullptr,0,left);
            if(timed || (!mult && tally))return;
        }
        return;
    }
    int first=0;
    if(n==5 && left==1){
        Tile p;
        copy_n(need,5,p.begin());sort(p.begin(),p.end());
        placed[goal-1]=p;
        for(int i=4;i>=0;--i)p[i]-=p[0];
        if(binary_search(pieces.begin(),pieces.end(),p))show();
        return;
    }
    if(n>left && n>=3 && left<=5){
        unsigned adj[26],sum=0,least=100;
        for(int i=0;i<n;++i){
            unsigned v=0;
            for(int j=0;j<n;++j)v|=unsigned(reach[need[i]-need[j]])<<j;
            adj[i]=v;
            unsigned a=popcount(v);
            if(int(a)+5*left-n<5)return;
            if(a<least){first=i;least=a;}
            sum+=60/min(a,5u);
        }
        if(sum>60u*left)return;
        unsigned alive=((1u<<n)-1)&~adj[first];
        for(int c=1;alive;++c){
            if(c>=left)return;
            int best=100,index=-1;
            for(unsigned v=alive;v;v&=v-1){
                int j=countr_zero(v),d=popcount(alive&adj[j]);
                if(d<best){best=d;index=j;}
            }
            alive&=~adj[index];
        }
    }
    int p=need[first];
    for(const auto& v:pieces){
        int a=p+v[0],b=p+v[1],c=p+v[2],d=p+v[3],e=p+v[4];
        if(used[a]|used[b]|used[c]|used[d]|used[e])continue;
        put({a,b,c,d,e},need,n,left);
        if(timed || (!mult && tally))return;
    }
}
int main(int argc,char**argv){
    if(argc<6)return 1;
    const string wanted_groups=string(",")+argv[1]+",";
    const string wanted_tiles=string(",")+argv[2]+",";
    maxsize=stoi(argv[3]);
    threshold=stoll(argv[4]);
    mult=stoi(argv[5]);
    int lo=argc>6?stoi(argv[6]):1;
    if(lo<1 || !(lo%2) || maxsize>9 || maxsize<lo)return 1;
    ifstream in(argc>7?argv[7]:"groups.txt");
    if(!in)return 1;
    int s,count=0;
    while(in>>group_name>>s){
        G.resize(s);
        for(auto &g:G)for(int &q:g)in>>q;
        bool on=wanted_groups==",*," || wanted_groups.find(","+group_name+",")!=string::npos;
        special=group_name=="FF4"?2:group_name=="CD10"?4:0;
        if(on){
            fill_n(start_offset,R,-1);
            offset=0;
        }
        while(in>>piece_name && piece_name!="END"){
            int a,b;
            if(!(in>>a>>b))return 1;
            vector<Root> roots(a);
            for(auto &t:roots){
                in>>t.distance;
                for(int &q:t.v)in>>q;
                if(special==2){
                    // Keep coordinates close to zero by translating
                    // the anchor along (1,1,1), fixed by FF4.
                    int m=100,h=-100;
                    for(int q:t.v){
                        for(int v:{(q+C)%B-B/2,(q+C)/B%B-B/2,(q+C)/(B*B)-B/2}){
                            m=min(m,v);h=max(h,v);
                        }
                    }
                    for(int &q:t.v)q-=(h+m)/2*ONE;
                }
            }
            pieces.resize(b);
            for(auto &t:pieces)for(int &q:t)in>>q;
            if(!in)return 1;
            if(!on || (wanted_tiles!=",*," && wanted_tiles.find(","+piece_name+",")==string::npos))continue;
            ++count;
            sort(pieces.begin(),pieces.end());
            fill_n(reach_buffer,2*R,0);
            for(auto &t:pieces)for(int q:t)reach[q]=1;
            for(goal=lo;goal<=maxsize;goal+=2){
                nodes=tally=0;timed=false;
                auto begin=Clock::now();
                for(const auto&r:roots){
                    if(special*r.distance>5*goal-1)continue;
                    if(special==2 && goal%3!=0 && r.distance!=0)continue;
                    put(r.v,nullptr,0,goal);
                    if(timed || (!mult && tally))break;
                }
                cout.flush();
                cerr<<group_name<<' '<<piece_name<<' '<<goal<<' '<<(timed?"limit":tally?"hit":"no")<<' '<<tally<<' '<<nodes<<" nodes "<<chrono::duration<double>(Clock::now()-begin).count()<<endl;
                if(tally || timed)break;
            }
        }
        if(piece_name!="END")return 1;
    }
    return count?0:1;
}
