// Canonicalize tilings and count their solids without marking a symmetry.
// Allow all rigid grid motions except in the fixed-hand cases.
#include <algorithm>
#include <array>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <vector>
using namespace std;
using Cell=array<int,3>;
using Mat=array<int,3>;
using Tile=array<int,5>;
using Packed=array<int,45>;
constexpr int M=111; // signed coordinate differences are between -44 and 44
vector<Mat> ops;
bool fixed(string k){
    return k=="P08" || k=="P09" || k=="P10" || k=="P16" || k=="P20" || k=="P22";
}
void prepare(){
    for(int parity:{1,-1}){
        Mat p={0,1,2};
        do{
            int sign=((p[0]>p[1])+(p[0]>p[2])+(p[1]>p[2]))%2?-1:1;
            for(int a:{1,-1})for(int b:{1,-1})for(int c:{1,-1}){
                if(a*b*c*sign!=parity)continue;
                Mat t{};
                t[p[0]]=a;t[p[1]]=b*M;t[p[2]]=c*M*M;
                ops.push_back(t);
            }
        }while(next_permutation(p.begin(),p.end()));
    }
}
Cell decode(int a,int b){
    int q=b*b*b/2+a;
    if(q<0 || q>=b*b*b)abort();
    return {q%b-b/2,q/b%b-b/2,q/(b*b)-b/2};
}
int act(Cell v,Mat g){
    return v[0]*g[0]+v[1]*g[1]+v[2]*g[2];
}
Packed fold(const Cell *q,int n,int count){
    Packed result;
    result.fill(1000000000);
    for(int i=0;i<count;++i){
        Tile a[9];
        int lowest=1000000000;
        for(int j=0;j<n;++j){
            for(int u=0;u<5;++u)a[j][u]=act(q[5*j+u],ops[i]);
            sort(a[j].begin(),a[j].end());
            lowest=min(lowest,a[j][0]);
        }
        sort(a,a+n);
        Packed z{};
        for(int j=0;j<n;++j)for(int u=0;u<5;++u)z[5*j+u]=a[j][u]-lowest;
        result=min(z,result);
    }
    return result;
}
pair<Packed,int> solid(const Packed &b,int n){
    array<Cell,45> q{};
    for(int j=0;j<5*n;++j)q[j]=decode(b[j],M);
    Packed result;
    result.fill(1000000000);
    int count=0;
    for(auto g:ops){
        Packed z{};
        for(int j=0;j<5*n;++j)z[j]=act(q[j],g);
        sort(z.begin(),z.begin()+5*n);
        for(int j=5*n-1;j>=0;--j)z[j]-=z[0];
        if(z<result){result=z;count=1;}
        else if(z==result)++count;
    }
    return {result,count};
}
struct List{
    int n=0;
    set<Packed> all;
};
map<pair<string,string>,List> inventory;
int main(int argc,char **argv){
    if(argc<4)return 1;
    prepare();
    int B=stoi(argv[1]);
    for(int i=3;i<argc;++i){
        ifstream file(argv[i]);
        if(!file){cerr<<argv[i]<<" missing"<<endl;return 1;}
        string group,k;
        int n;
        while(file>>group>>k>>n){
            if(n<1 || n>9 || n%2==0)abort();
            Cell q[45];
            for(int j=0;j<5*n;++j){
                int a;
                if(!(file>>a))abort();
                q[j]=decode(a,B);
            }
            auto &a=inventory[{group,k}];
            if(a.n && a.n!=n)abort();
            a.n=n;
            a.all.insert(fold(q,n,fixed(k)?24:48));
        }
    }
    ofstream out(argv[2]);
    if(!out || inventory.empty())return 1;
    for(auto &[g,t]:inventory){
        map<Packed,int> counts;
        set<Packed> exact;
        int m=0,pure=0;
        for(const auto &b:t.all){
            auto [u,c]=solid(b,t.n);
            if(c==2){exact.insert(u);++pure;}
            m=max(m,++counts[u]);
            out<<g.first<<' '<<g.second<<' '<<t.n;
            for(int j=0;j<5*t.n;++j)out<<' '<<b[j];
            out<<'\n';
        }
        cout<<g.first<<' '<<g.second<<' '<<t.n<<' '<<t.all.size()<<' '<<counts.size()
            <<' '<<pure<<' '<<exact.size()<<' '<<m<<endl;
    }
}
