// A blocker for the 7 by 7 board. Enumerate each solid set up to D4,
// then all permitted rows, checking the column and diagonal completion costs.
#include <algorithm>
#include <array>
#include <bit>
#include <chrono>
#include <cstdlib>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
using Mask=unsigned long long;
struct Cost{int t,p,h;};
Cost cache[8][78125];
int pw[8]={1,5,25,125,625,3125,15625,78125};
struct Line{
    int c[7],p,h;
};
int order_[7],solid[7],base_[7],cost[8][3];
int vertical[7],rise[5],fall_[5],diagStart[5],diagLen[5];
vector<Line> good[128];
Mask peg,ring,stone;
int pmax=10,hmax=4,smax=4,target=18,ns;
long long nodes[9],sets_,kept,answers;
int weight(const array<int,7>& a,int n){
    for(int j=0;j+4<n;++j){
        // 1 empty, 2 peg, 3 hollow, 4 solid
        bool pass=false;
        for(int i=j;i<=j+4;++i)pass|=a[i]==4;
        if(pass || a[j]==2 || a[j+4]==2)continue;
        if(a[j+1]!=3 && a[j+3]!=3)return 0;
        if(a[j+1]!=2 && a[j+3]!=2 && a[j+2]!=3)return 0;
    }
    return 1;
}
void init(){
    for(int n=5;n<=7;++n){
        for(int x=pw[n];x--;){
            Cost& u=cache[n][x];
            u={99,99,99};
            int b=x,i=0,s=0,p=0,h=0;
            array<int,7>a;
            for(;i<n;++i){
                int j=b%5;b/=5;
                if(!j)break;
                a[i]=j;
                if(j==4)s|=1<<i;
                if(j==2)p|=1<<i;
                if(j==3)h|=1<<i;
            }
            if(i<n){
                for(int j=1;j<=3;++j){
                    auto v=cache[n][x+pw[i]*j];
                    u.t=min(u.t,v.t);u.p=min(u.p,v.p);u.h=min(u.h,v.h);
                }
            }else if(weight(a,n)){
                u.p=popcount((unsigned)p);u.h=popcount((unsigned)h);u.t=u.p+u.h;
                if(n==7){
                    Line z;
                    z.p=p;z.h=h;for(int i=0;i<7;i++)z.c[i]=a[i]==4?0:a[i];
                    good[s].push_back(z);
                }
            }
        }
    }
    for(auto& g:good)sort(g.begin(),g.end(),[](const Line&x,const Line&y){
        return popcount((unsigned)(x.p|x.h))<popcount((unsigned)(y.p|y.h));});
    for(int k=0;k<5;k++){
        diagStart[k]=max(0,2-k);diagLen[k]=7-abs(k-2);
    }
}
Mask turn(Mask a,int op){
    Mask r=0;
    while(a){
        int s=countr_zero(a);
        int i=s/7,j=s%7;
        if(op&1)swap(i,j);
        if(op&2)i=6-i;
        if(op&4)j=6-j;
        r|=1ull<<(7*i+j);
        a&=a-1;
    }
    return r;
}
int code[7][7];
bool check(int t,int p,int h){
    for(int d=0;d<3;++d){
        int v=0,a=0,b=0;
        for(int i=0;i<(d?5:7);++i){
            const Cost& c=d?cache[diagLen[i]][d==1?rise[i]:fall_[i]]:cache[7][vertical[i]];
            v+=c.t;a+=c.p;b+=c.h;
        }
        if(v>t||a>p||b>h)return false;
    }
    return true;
}
int cap;
void search(int level,int p,int h){
    ++nodes[level];
    if(p+cost[level][1]>pmax||h+cost[level][2]>hmax||p+h+cost[level][0]>cap)return;
    if(level==7){
        ++answers;
        cout<<stone<<' '<<peg<<' '<<ring<<'\n';
        return;
    }
    int i=order_[level];
    for(const auto& row:good[solid[i]]){
        int P=p+popcount((unsigned)row.p),H=h+popcount((unsigned)row.h);
        if(P+H+cost[level+1][0]>cap)break;
        if(P+cost[level+1][1]>pmax||H+cost[level+1][2]>hmax)continue;
        int t=0,b=0,c=0,j=0,tmp[7];
        for(;j<7;++j){
            int z=vertical[j]+pw[i]*row.c[j];
            tmp[j]=z;
            auto v=cache[7][z];t+=v.t;b+=v.p;c+=v.h;
            if(t>cap||b>pmax||c>hmax)break;
        }
        if(j!=7)continue;
        bool ok=true;
        int up[5],down[5],sum1=0,sum2=0;
        for(int k=0;k<5;k++){
            int y=i+k-2,q=0,w=0;
            if(y>=0&&y<7){
                q=pw[i-diagStart[k]]*row.c[y];
                w=pw[i-diagStart[k]]*row.c[6-y];
            }
            up[k]=rise[k]+q;down[k]=fall_[k]+w;
            sum1+=cache[diagLen[k]][up[k]].t;
            sum2+=cache[diagLen[k]][down[k]].t;
            if(sum1>cap||sum2>cap){ok=false;break;}
        }
        if(!ok)continue;
        for(int k=0;k<5;k++){swap(rise[k],up[k]);swap(fall_[k],down[k]);}
        for(int j=0;j<7;j++)swap(vertical[j],tmp[j]);
        peg^=Mask(row.p)<<(7*i);
        ring^=Mask(row.h)<<(7*i);
        search(level+1,P,H);
        peg^=Mask(row.p)<<(7*i);
        ring^=Mask(row.h)<<(7*i);
        for(int k=0;k<5;k++){swap(rise[k],up[k]);swap(fall_[k],down[k]);}
        for(int j=0;j<7;j++)swap(vertical[j],tmp[j]);
    }
}
void solve(Mask a){
    for(int i=1;i<8;++i)if(turn(a,i)<a)return;
    ++sets_;
    stone=a;ns=popcount(a);cap=min(pmax+hmax,target-ns);
    fill_n(vertical,7,0);fill_n(rise,5,0);fill_n(fall_,5,0);
    for(int i=0;i<7;i++){
        order_[i]=i;
        solid[i]=(a>>(7*i))&127;
        base_[i]=0;
        for(int j=0;j<7;j++)if(solid[i]>>j&1){
            base_[i]+=pw[j]*4;vertical[j]+=pw[i]*4;
            int k=j-i+2;
            if(k>=0&&k<5)rise[k]+=pw[i-diagStart[k]]*4;
            k=6-j-i+2;
            if(k>=0&&k<5)fall_[k]+=pw[i-diagStart[k]]*4;
        }
    }
    if(!check(cap,pmax,hmax))return;
    sort(order_,order_+7,[](int i,int j){
        int x=cache[7][base_[i]].t, y=cache[7][base_[j]].t;
        if(x!=y)return x<y;
        return abs(i-3)<abs(j-3);});
    for(int k=6;k>=0;k--){
        auto v=cache[7][base_[order_[k]]];
        cost[k][0]=v.t+cost[k+1][0];
        cost[k][1]=v.p+cost[k+1][1];
        cost[k][2]=v.h+cost[k+1][2];
    }
    if(cost[0][0]>cap||cost[0][1]>pmax||cost[0][2]>hmax)return;
    ++kept;
    search(0,0,0);
}
void enumerate(int start,int left,Mask a){
    if(left==0){solve(a);return;}
    for(int j=start;j+left<=49;++j)enumerate(j+1,left-1,a|(1ull<<j));
}
int main(int argc,char **argv){
    if(argc>1)target=atoi(argv[1]);
    if(argc>2)pmax=atoi(argv[2]);
    if(argc>3)hmax=atoi(argv[3]);
    if(argc>4)smax=atoi(argv[4]);
    init();auto start=chrono::steady_clock::now();
    for(int k=0;k<=smax;k++){
        enumerate(0,k,0);
        cout.flush();
        cerr<<k<<" solids, cumulative "<<sets_<<' '<<kept<<" patterns, "<<answers<<" answers,";
        for(int i=0;i<=7;i++)cerr<<' '<<nodes[i];
        cerr<<" after "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
    }
}
