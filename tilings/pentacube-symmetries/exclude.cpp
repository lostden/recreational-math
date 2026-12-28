// Separate lower-bound check. Uses all distinct placements through the
// anchor from second.dat, without the normalizer reduction. C++20.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <vector>
using namespace std;
using Mat=array<int,3>;
using Tile=array<int,5>;
using Bits=uint64_t;
constexpr int B=119, b2=B*B, R=b2*B,C=R/2;
int pack(int a,int b,int c){return (c*B+b)*B+a;}
int convert(int p){
    p+=101*101*101/2;
    return pack(p%101-50,p/101%101-50,p/10201-50);
}
map<string,vector<Tile>> moves;
vector<Mat> group;
vector<Tile> rows;
// A point indexes a common list of all coordinates in its orbit.
int base[R],len[R],all[R],total;
int *linkOf=base+C;
bool fillArray[R],active[R],compat[2*R];
bool *used=fillArray+C,*nearby=compat+R;
int requiredSet[45];
int place[45];
bool irregular;
unsigned long long nodes;
int classify(int v){
    int i=total;
    int x=(v+C)%B-B/2,y=(v+C)/B%B-B/2,z=(v+C)/b2-B/2;
    int q[7]={-z,-y,-x,0,x,y,z};
    for(auto m:group){
        int p=pack(q[m[0]+3],q[m[1]+3],q[m[2]+3]);
        if(linkOf[p]==-1){
            linkOf[p]=i;all[total++]=p;
        }
    }
    len[i]=total-i;
    return i;
}
bool connected(int n){
    int a[45],sz=1;
    a[0]=place[0];
    auto old=used[place[0]];
    if(!old)abort();
    used[place[0]]=false;
    for(int j=0;j<sz;++j) for(int d:{1,-1,B,-B,b2,-b2}){
        int u=a[j]+d;
        if(used[u]){used[u]=false;a[sz++]=u;}
    }
    for(int j=0;j<sz;++j)used[a[j]]=true;
    return sz==n;
}
bool branch(int k,int size,int hi);
bool add(Tile t,int k,int size,int hi){
    int u[5],number=0,j=size;
    for(int v:t){
        int i=linkOf[v];
        if(i==-1)i=classify(v);
        if(!active[i]){
            if(j+len[i]>hi){
                while(number)active[u[--number]]=false;
                return false;
            }
            active[i]=true;u[number++]=i;
            j+=len[i];
        }
    }
    int pos=size;
    for(int a=0;a<number;++a){
        for(int z=u[a];z<u[a]+len[u[a]];++z)requiredSet[pos++]=all[z];
    }
    int h=k;
    for(int v:t){place[h++]=v;used[v]=true;}
    bool hit=branch(k+5,j,hi);
    for(int v:t)used[v]=false;
    while(number)active[u[--number]]=false;
    return hit;
}
bool nextPoint(int p,int k,int size,int hi){
    for(const auto &v:rows){
        Tile t;
        bool ok=true;
        for(int i=4;i>=0;--i)if(used[t[i]=p+v[i]]){ok=false;break;}
        if(ok && add(t,k,size,hi))return true;
    }
    return false;
}
bool branch(int k,int size,int hi){
    ++nodes;
    if(k==size){
        if((k&1) && connected(k))return true;
        if(!irregular || k==hi)return false;
        // If there are no more forced cubes, try each adjacent site.
        for(int i=0;i<k;++i)for(int d:{1,-1,B,-B,b2,-b2}){
            int q=place[i]+d;
            if(!used[q] && nextPoint(q,k,size,hi))return true;
        }
        return false;
    }
    if(k>=hi)return false;
    int d[45],n=0,h=(hi-k)/5;
    for(int j=size-1;j>=0;--j)if(!used[requiredSet[j]])d[n++]=requiredSet[j];
    // Choose a forced cell of least degree in the graph of possible
    // pairs. Each remaining tile can cover only one independent vertex.
    if(n<=h || n<3)return nextPoint(d[0],k,size,hi);
    Bits adj[45]={};
    for(int j=0;j<n;++j){
        adj[j]|=Bits(1)<<j;
        for(int i=0;i<j;++i)if(nearby[d[i]-d[j]]){
            adj[i]|=Bits(1)<<j;
            adj[j]|=Bits(1)<<i;
        }
    }
    int sum=0;
    for(int j=0;j<n;++j){
        int a=min(5,popcount(adj[j]));
        if(a<5-hi+size)return false;
        sum+=60/a;
    }
    if(sum>60*h)return false;
    Bits bit=(Bits(1)<<n)-1;
    int sel=-1,num=0;
    while(bit){
        if(++num>h)return false;
        int best=100,f=-1;
        for(Bits z=bit;z;z&=z-1){
            int i=countr_zero(z),a=popcount(adj[i]&bit);
            if(a<best){best=a;f=i;}
        }
        bit&=~adj[f];
        if(sel<0)sel=f;
    }
    return nextPoint(d[sel],k,size,hi);
}
bool test(const string &name,const string &key,int n){
    rows=moves.at(key);
    irregular=name=="FF4" || name=="CD10";
    fill_n(compat,2*R,false);
    for(auto t:rows)for(int v:t)nearby[v]=true;
    int hi=5*n,r=irregular?(hi-1)/(name=="FF4"?2:4):0;
    for(int j=-r;j<=r;++j){
        int a=j/2;
        int bias=name=="FF4"?pack(-a,-a,j-a):pack(j,-j,0);
        for(auto t:rows){
            for(auto &v:t)v+=bias;
            if(add(t,0,0,hi))return true;
        }
    }
    return false;
}
void pieces(){
    ifstream in("second.dat");
    string k;int r,u;
    while(in>>k>>r>>u){
        for(int j=0;j<r+u;++j){
            Tile t;
            for(int &q:t){
                if(!(in>>q))abort();
                q=convert(q);
            }
            if(j>=r)moves[k].push_back(t);
        }
    }
    if(moves.size()!=29)abort();
}
int main(int argc,char**argv){
    pieces();
    ifstream in("matrices.txt");
    int order;
    string g;
    map<string,vector<Mat>> matrices;
    while(in>>g>>order){
        matrices[g].resize(order);
        for(Mat &m:matrices[g])for(int &v:m)if(!(in>>v))abort();
    }
    if(matrices.size()!=31)abort();
    ifstream f("minima.csv");
    string ln,t;
    if(!getline(f,ln))abort();
    stringstream header(ln);
    vector<string> keys;
    while(getline(header,t,','))keys.push_back(t);
    if(keys.size()!=31)abort();
    int jobs=0;
    while(getline(f,ln)){
        stringstream line(ln);
        getline(line,g,',');getline(line,t,',');
        group=matrices.at(g);
        if(group.size()==2)continue;
        if(argc>1 && find(argv+1,argv+argc,g)==argv+argc)continue;
        fill_n(base,R,-1);total=0;
        for(int i=2;i<31;++i){
            if(!getline(line,t,','))abort();
            int n=t==">9"?9:stoi(t)-2;
            if(n<1)continue;
            ++jobs;nodes=0;
            auto start=chrono::steady_clock::now();
            if(test(g,keys[i],n)){
                cerr<<"Counterexample "<<g<<' '<<keys[i]<<" through "<<n<<endl;
                return 1;
            }
            cout<<g<<' '<<keys[i]<<' '<<n<<" none "<<nodes<<' '
                <<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
        }
    }
    if(jobs==0)return 2;
    cerr<<"All "<<jobs<<" lower bounds passed."<<endl;
}
