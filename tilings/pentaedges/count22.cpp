// Exact count of three-colour pentaedge tilings of two icosahedra.
// Manas Agarwal with OpenAI Codex. MIT license.
#include <array>
#include <algorithm>
#include <bit>
#include <cstdint>
#include <iostream>
#include <fstream>
#include <stdexcept>
#include <vector>
#include <string>
using namespace std;
using U=uint32_t;
using Big=uint64_t;
U perm[120][3][1024];
U moveMask(int a,U m){
    return perm[a][0][m&1023]|perm[a][1][(m>>10)&1023]|perm[a][2][m>>20];
}
void load(){
    ifstream f("actions.dat");
    for(int a=0;a<120;a++)for(int b=0;b<3;b++){
        U v[10];
        for(int j=0;j<10;j++){int x;if(!(f>>x))throw runtime_error("missing group element");v[j]=1u<<x;}
        for(int m=1;m<1024;m++)perm[a][b][m]=perm[a][b][m&(m-1)]|v[countr_zero(unsigned(m))];
    }
}
struct Five{U m,t,v;};
struct Ten{U m,t;};
vector<Ten> pairs10;
constexpr int sizeH=1<<22;
Ten table[sizeH];
int indexOf(U m){return (m*0x9e3779b9u)>>(32-22);}
int findslot(U m){
    int i=indexOf(m);
    while(table[i].m&&table[i].m!=m)i=(i+1)&(sizeH-1);
    return i;
}
vector<Ten> has[30];
void enumeratePairs(){
    ifstream f("p22.dat");int n;if(!(f>>n))throw runtime_error("input");
    vector<Five> r(n);
    for(auto &a:r){f>>a.m>>a.t>>a.v;a.t=1u<<a.t;}
    for(int i=0;i<n;i++)for(int j=0;j<i;j++){
        auto a=r[i],b=r[j];if(a.v&b.v||a.t==b.t)continue;
        U m=a.m|b.m;
        int s=findslot(m);
        if(table[s].m)throw runtime_error("ambiguous pair");
        Ten q{m,a.t|b.t};table[s]=q;pairs10.push_back(q);
        for(U x=m;x;x&=x-1)has[countr_zero(x)].push_back(q);
    }
}
Big raw[4096],orbits[4096],symmetric[121],reps,ok;
constexpr U all=(1u<<30)-1;
int main(int argc,char**argv){
    bool direct=argc>1;
    load();enumeratePairs();
    cerr<<"pairs "<<pairs10.size()<<endl;
    for(auto a:pairs10){
        int st[120],s=0;
        if(direct){st[s++]=0;}
        else for(int i=0;i<120;i++){
            U m=moveMask(i,a.m);
            if(m<a.m){s=0;break;}
            if(m==a.m)st[s++]=i;
        }
        if(!s)continue;
        ++reps;
        U first=a.t&-a.t,left=all^a.m;
        // Name the first pair by the lowest-numbered type used.
        // Of the two others exactly one contains a specified uncovered edge.
        int edge=direct?31-countl_zero(left):countr_zero(left);
        for(auto b:has[edge]){
            if((a.m&b.m)||(a.t&b.t)||b.t& (first-1))continue;
            U m=left^b.m;
            U t=table[findslot(m)].t;
            if(!t||(t&(a.t|b.t|(first-1))))continue;
            U pick=a.t|b.t|t;
            ++ok;
            if(direct){raw[pick]++;continue;}
            // Symmetries cannot swap pairs, as the types they contain differ.
            // Use the lower-numbered pair type mask, not the selected edge.
            U y=b.t<t?b.m:m;
            int stabilizer=0;
            for(int j=0;j<s;j++){
                U z=moveMask(st[j],y);
                if(z<y){stabilizer=0;break;}
                if(z==y)stabilizer++;
            }
            if(!stabilizer)continue;
            if(120%stabilizer)throw runtime_error("orbit");
            symmetric[stabilizer]++;orbits[pick]++;raw[pick]+=120/stabilizer;
        }
    }
    Big one=0,small=0,both=0,types=0,named=0,classes=0;
    ofstream out(direct?"direct.csv":"orbit.csv");
    for(int t=0;t<4096;t++)if(raw[t]){
        out<<t<<","<<raw[t]<<","<<orbits[t]<<"\n";
        ++types;
        one+=raw[t];small+=orbits[t];
        if(t&1&&raw[t^4095]){
            both++;named+=72*raw[t]*raw[t^4095];
            classes+=6*orbits[t]*orbits[t^4095];
        }
    }
    for(int s=1;s<=120;s++)if(symmetric[s])cout<<"stabilizer "<<s<<" count "<<symmetric[s]<<endl;
    cout<<"first "<<reps<<" trials "<<ok<<" types "<<types<<" one-board "<<one<<" orbits "<<small<<endl;
    cout<<"splits "<<both<<" labelled "<<named<<" orbits "<<classes<<endl;
}
