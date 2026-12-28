// A second enumeration of the links for C(14,6,3).
// Manas Agarwal with OpenAI Codex, 28 December 2026.
// Build with c++ -O3 -std=c++17 tripartite.cpp -o tripartite
// Run ./tripartite > other.log, then python cliques.py other.log
#include <algorithm>
#include <array>
#include <cstdio>
#include <set>
using namespace std;
using Link = array<int,13>;

int pop[1024],indexOf[128];
int groupMask[12],col[7],load[7];
set<Link> output;
int total;

// Each of the first three blocks contains a marked point (support 7)
// and one group of four other points. Seven remaining blocks must meet
// all 48 cross-group pairs. The masks here refer to those seven blocks.
Link representative(Link a) {
    Link best; best.fill(1024);
    for(int x:a) if(pop[x]==3) for(int y:a) if(pop[y]==3 && x!=y) {
        int fixed=x&y;
        int end[5],lo[2],hi[2],i=0,j=0,k=0;
        for(int b=1;b<1024;b*=2) {
            if(b&(x^fixed)) lo[i++]=b;
            if(b&(y^fixed)) hi[j++]=b;
            if(!(b&(x|y))) end[k++]=b;
        }
        do { do { do {
            int order[]={fixed,lo[0],lo[1],hi[0],hi[1],end[0],end[1],end[2],end[3],end[4]};
            Link r={};
            for(int s=0;s<13;s++) for(int t=0;t<10;t++)
                if(a[s]&order[t]) r[s]|=1<<t;
            sort(r.begin(),r.end());
            best=min(best,r);
        } while(next_permutation(lo,lo+2));
        } while(next_permutation(hi,hi+2));
        } while(next_permutation(end,end+5));
    }
    return best;
}
void extend(int i,int slots) {
    if(i==12) {
        Link f={7};
        for(int j=0;j<12;j++) f[j+1]=(groupMask[j]<<3)|(1<<(j/4));
        for(int a=0;a<7;a++) for(int b=0;b<a;b++) if(col[a]==col[b]) return;
        total++;
        output.insert(representative(f));
        return;
    }
    int available=127,forced=0,tied=0;
    for(int k=0;k<7;k++) {
        if(load[k]==5) available-=1<<k;
        if(load[k]+12-i==5) forced+=1<<k;
        if(k>0 && col[k]==col[k-1]) tied|=1<<k;
    }
    int maxSize=slots-2*(11-i);
    // Take a lexicographically least list of the twelve masks. Within
    // a group they are sorted. Among columns equal so far, use lower
    // bits first. Otherwise a column swap decreases the list.
    int first=(i%4)?groupMask[i-1]:3;
    for(int s=available;s>=first;s=(s-1)&available) {
        if(pop[s]<2 || pop[s]>maxSize || (s&forced)!=forced || (s&tied&~(s<<1))) continue;
        bool ok=true;
        for(int j=0;j<(i/4)*4;j++) if(!(groupMask[j]&s)) {ok=false;break;}
        if(!ok) continue;
        groupMask[i]=s;
        for(int m=s;m;m&=m-1) {
            int t=indexOf[m&-m]; col[t]+=1<<i; load[t]++;
        }
        extend(i+1,slots-pop[s]);
        for(int m=s;m;m&=m-1) {
            int t=indexOf[m&-m]; col[t]-=1<<i; load[t]--;
        }
    }
}
int main() {
    for(int i=1;i<1024;i++) pop[i]=1+pop[i&(i-1)];
    for(int i=0;i<7;i++) indexOf[1<<i]=i;
    // Each remaining point needs at least two slots to meet the other
    // two groups. There are only 35 slots, so one point uses exactly two.
    groupMask[0]=3; col[0]=col[1]=load[0]=load[1]=1;
    extend(1,33);
    for(auto& a:output) {
        for(int i=0;i<13;i++) printf("%d%c",a[i],i==12?'\n':' ');
    }
    fprintf(stderr,"Completed labelings %d. Link types %zu.\n",total,output.size());
    return output.size()==30?0:1;
}
