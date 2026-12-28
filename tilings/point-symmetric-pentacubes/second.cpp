// Recompute using quarter turns, a different lattice and a different recursion.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Tile=array<int,5>;
constexpr int m=101*101*101;
bool cells[m],distances[2*m];
bool *has=cells+m/2,*compat=distances+m;
vector<Tile> shifts;
int taken[45];
string label;
long long calls,solutions;
int goal;
bool extra;
void answer(){
    cout<<label<<' '<<goal;
    for(int i=0;i<goal*5;++i)cout<<' '<<taken[i];
    cout<<'\n';++solutions;
}
void search(int size){
    ++calls;
    // Reconstruct all requirements directly from the board.
    int missing[45],n=0,left=goal*5-size,x=-m;
    for(int t=0;t<size;++t)if(!has[-taken[t]]){
        int a=-taken[t];
        if(n>=left)return;
        missing[n++]=a;
        if(a>x)x=a;
    }
    if(!n){
        if(!left)answer();
        else if(extra){
            // A smaller point-symmetric core. At the next odd size a
            // connected extension has two more tiles, one touching it.
            if(left!=10)abort();
            vector<int> boundary;
            for(int i=0;i<size;i++){
                for(int d:{1,-1,101,-101,10201,-10201}){
                    int u=taken[i]+d;
                    if(!has[u])boundary.push_back(u);
                }
            }
            sort(boundary.begin(),boundary.end());
            boundary.erase(unique(boundary.begin(),boundary.end()),boundary.end());
            for(int q:boundary)for(const auto& t:shifts){
                bool ok=true;
                for(int d:t)if(has[q+d])ok=false;
                if(!ok)continue;
                int k=size;
                for(int d:t)has[taken[k++]=q+d]=true;
                search(k);
                for(int d:t)has[q+d]=false;
            }
        }
        return;
    }
    if(left<=20 && n*5>left){
        // Choose greedily a subset in which no two cubes can be
        // covered together. This requires at least one tile per cube.
        int chosen[5]={x},q=1;
        for(int i=n;i--;){
            int j=q;
            while(j && !compat[chosen[j-1]-missing[i]])--j;
            if(!j){
                if(5*q>=left)return;
                chosen[q++]=missing[i];
            }
        }
    }
    if(left==5 && n==5){
        sort(missing,missing+5);
        Tile v;
        for(int i=0;i<5;++i){
            taken[size+i]=missing[i];
            v[i]=missing[i]-x;
        }
        if(binary_search(shifts.begin(),shifts.end(),v))answer();
        return;
    }
    for(const auto& t:shifts){
        if(has[x+t[0]] || has[x+t[1]] || has[x+t[2]] || has[x+t[3]] || has[x+t[4]])continue;
        for(int i=0;i<5;++i){
            taken[size+i]=x+t[i];
            has[x+t[i]]=true;
        }
        if(n+5<=left-5)search(size+5);
        else{
            // A newly placed tile covers some old requirements and
            // may create new ones. When near capacity check these first.
            int added=0;
            for(int a:t)added+=!has[-x-a];
            if(n+2*added-5<=left-5)search(size+5);
        }
        for(int a:t)has[x+a]=false;
    }
}
int main(int argc,char **argv){
    if(argc<2)return 1;
    int cap=stoi(argv[1]);if(cap<1 || cap>9)return 1;
    extra=argc>2 && string(argv[2])=="+";
    ifstream f("second.dat");int r,b;
    if(!f)return 1;
    while(f>>label>>r>>b){
        vector<Tile> start(r);
        shifts.resize(b);
        for(auto& a:start)for(int& x:a)f>>x;
        for(auto& a:shifts)for(int& x:a)f>>x;
        if(!f)return 1;
        if(argc>2 && find(argv+2,argv+argc,label)==argv+argc)continue;
        sort(shifts.begin(),shifts.end());
        fill_n(distances,2*m,false);
        for(auto& a:shifts)for(int x:a)compat[x]=true;
        for(goal=extra?cap:1;goal<=cap;goal+=2){
            auto begin=chrono::steady_clock::now();
            calls=solutions=0;
            for(auto& a:start){
                copy(a.begin(),a.end(),taken);
                for(int x:a)has[x]=true;
                search(5);
                for(int x:a)has[x]=false;
            }
            cout.flush();cerr<<label<<' '<<goal<<' '<<solutions<<" in "<<calls<<" nodes "<<chrono::duration<double>(chrono::steady_clock::now()-begin).count()<<" seconds"<<endl;
            if(solutions)break;
        }
    }
}
