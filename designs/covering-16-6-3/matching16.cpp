// Check whether a given link can have seven other tight points.
// Input links16.txt has one set of fifteen support masks per line.
// Manas Agarwal with OpenAI Codex, 28 December 2026. Compile as C++20.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdio>
#include <fstream>
#include <set>
#include <stdexcept>
#include <vector>
using namespace std;
using Link = array<int,15>;
using Choice = array<unsigned short,9>;  // padded with zeros
using Shared = array<unsigned short,5>;
using Group = vector<pair<Shared,int>>;
int wt(int x){return popcount(unsigned(x));}
int low(int x){return countr_zero(unsigned(x));}
void require(bool b){if(!b)throw runtime_error("consistency check failed");}
vector<int> positions(int m){
    vector<int>r;
    for(;m;m&=m-1)r.push_back(low(m));
    return r;
}

// In the link B at y, let x be the center of A. Match the common rows,
// then enumerate every bijection preserving their point memberships.
void extend(const Link&A,int y,const Link&B,int x,vector<Choice>& options){
    int r=wt(A[y]);
    if(wt(B[x])!=r)return;
    auto a=positions(A[y]),b=positions(B[x]),fresh=positions(8191^B[x]);
    require(fresh.size()<=9);
    do{
        int marks[15]={},image[15]={},allowed[15]={};
        bool possible=true;
        for(int i=0;i<15;i++)if(i!=x){
            for(int j=0;j<r;j++)if(B[i]>>b[j]&1)marks[i]|=1<<a[j];
            for(int j=0;j<15;j++)if(j!=y && (A[y]&A[j])==marks[i])allowed[i]|=1<<j;
            if(!allowed[i]){possible=false;break;}
        }
        if(!possible)continue;
        auto place=[&](auto&& self,int i,int free)->void{
            if(i==15){
                Choice p={};
                for(size_t z=0;z<fresh.size();z++){
                    int block=1<<y;
                    for(int j=0;j<15;j++)
                        if(j!=x&&(B[j]>>fresh[z]&1))block|=1<<image[j];
                    require(wt(block)==6);
                    p[z]=block;
                }
                sort(p.begin(),p.end());
                options.push_back(p);
                return;
            }
            if(i==x){self(self,i+1,free);return;}
            for(int w=allowed[i]&free;w;w&=w-1){
                int j=low(w);image[i]=j;
                self(self,i+1,free^(1<<j));
            }
        };
        place(place,0,32767^(1<<y));
    }while(next_permutation(a.begin(),a.end()));
}
using Lists=array<vector<Choice>,15>;
Group indexAt(const vector<Choice>& D,int z){
    Group g;g.reserve(D.size());
    for(int i=0;i<int(D.size());i++){
        Shared t={};
        int n=0;
        // The pair is on at most six blocks, at least one through the center.
        for(auto r:D[i])if((r>>z)&1){require(n<5);t[n++]=r;}
        g.emplace_back(t,i);
    }
    sort(g.begin(),g.end());
    return g;
}
size_t score(Lists& D){
    array<vector<int>,15> counts;
    for(int i=0;i<15;i++)counts[i].resize(D[i].size());
    for(int y=0;y<15;y++)for(int z=0;z<15;z++)if(z!=y){
        auto left=indexAt(D[y],z),right=indexAt(D[z],y);
        size_t m=0;
        for(auto&[t,i]:left){
            while(m<right.size()&&right[m].first<t)m++;
            if(m<right.size()&&right[m].first==t)counts[y][i]++;
        }
    }
    size_t remain=0;
    for(int y=0;y<15;y++){
        vector<Choice> keep;
        for(size_t i=0;i<D[y].size();i++)
            if(counts[y][i]>=6)keep.push_back(D[y][i]);
        D[y].swap(keep);
        remain+=D[y].size();
    }
    return remain;
}
int main(int argc,char**argv){
    ifstream f(argc>1?argv[1]:"links16.txt");
    vector<Link> L;
    Link row;
    while(f>>row[0]){
        for(int i=1;i<15;i++)require(bool(f>>row[i]));
        for(int i=0;i<15;i++){
            require(row[i]>0 && row[i]<8192 && wt(row[i])>=4 && wt(row[i])<=6);
            for(int j=0;j<i;j++)require(row[i]&row[j]);
        }
        set<int> blocks;
        for(int j=0;j<13;j++){
            int s=0;
            for(int i=0;i<15;i++)if(row[i]>>j&1)s|=1<<i;
            require(wt(s)==5);blocks.insert(s);
        }
        require(blocks.size()==13);
        L.push_back(row);
    }
    require(L.size()==5);
    for(int i=0;i<int(L.size());i++){
        Lists D;
        size_t total=0;
        for(int y=0;y<15;y++){
            auto& p=D[y];
            for(const auto&B:L)for(int x=0;x<15;x++)extend(L[i],y,B,x,p);
            sort(p.begin(),p.end());
            p.erase(unique(p.begin(),p.end()),p.end());
            total+=p.size();
        }
        printf("Center %d initial %zu\n",i+1,total);
        for(int round=1;round<=2;round++){
            size_t n=score(D);
            printf("After %d %zu\n",round,n);
            if(round==2)require(n==0);
        }
    }
    puts("No tight center can have seven other tight points.");
}
