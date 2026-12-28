// A second enumeration of 13 rows of size five covering the pairs of 15 points.
// Manas Agarwal with OpenAI Codex. Compile as C++20 with optimization.
// The last at most five points are placed row by row. No input files.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdio>
#include <cstdint>
#include <vector>
using namespace std;

int pc[32768],one[32768];
int pts[15],rows[13],excess[15];
int tail[14][15],todo[13],need[13],where[5];
long long nodes[16],num[16],finishNodes[16];
vector<int> four,small[6][6];
int upto;
void fillRows(int t,int tied,int pairs[15]) {
    finishNodes[upto]++;
    int h=15-upto;
    if(t==13) {
        for(int a=0;a<h;a++) if(pc[where[a]]<5) return;
        for(int a=0;a<h;a++)for(int b=0;b<a;b++)if(!(where[a]&where[b])) return;
        for(int a=0;a<13;a++)for(int b=0;b<a;b++)if(rows[a]==rows[b])return;
        num[upto]++;
        for(int j=0;j<upto;j++)printf("%d ",pts[j]);
        for(int j=0;j<h;j++)printf("%d%c",where[j],j+1==h?'\n':' ');
        return;
    }
    int j=todo[t], u=rows[j];
    int next[15];
    for(int m:small[h][need[j]]){
        if(m&tied&~(m<<1))continue;
        int scan=u;
        bool ok=true;
        for(int i=0;i<upto;i++)next[i]=pairs[i];
        while(scan){
            int i=one[scan];scan&=scan-1;
            next[i]|=m;
            if(pc[next[i]]+tail[t+1][i]<h){ok=false;break;}
        }
        if(!ok)continue;
        // Each high point must still be able to reach degree at least five.
        for(int z=0;z<h;z++)if(pc[where[z]]+((m>>z)&1)+12-t<5){ok=false;break;}
        if(!ok)continue;
        for(int z=m;z;z&=z-1)where[one[z]]|=1<<j;
        rows[j]|=m<<upto;
        fillRows(t+1,tied&~(m^(m<<1)),next);
        rows[j]=u;
        for(int z=m;z;z&=z-1)where[one[z]]^=1<<j;
    }
}
void complete(int n) {
    upto=n;
    for(int j=0;j<13;j++){
        need[j]=5-pc[rows[j]];
        if(need[j]>15-n) return;
    }
    // Prefer a row that finishes many of the nearly full point supports.
    int used=0;
    for(int t=0;t<13;t++){
        int score=-999,best=-1;
        for(int j=0;j<13;j++)if(!(used>>j&1)){
            int value=-8*int(small[15-n][need[j]].size());
            for(int v=rows[j];v;v&=v-1)
                value+=10*pc[used&pts[one[v]]]+3*excess[one[v]];
            if(value>score){score=value;best=j;}
        }
        todo[t]=best; used|=1<<best;
    }
    for(int t=12;t>=0;t--)for(int i=0;i<n;i++)
        tail[t][i]=tail[t+1][i]+(pts[i]>>todo[t]&1)*need[todo[t]];
    int pairs[15]={};
    fillRows(0,((1<<(15-n))-1)^1,pairs);
}
void light(int n,int start) {
    nodes[n]++;
    if(n>=10)complete(n);
    if(n==14) return;
    int forbidden=0,order=0;
    for(int j=0;j<13;j++){
        if(pc[rows[j]]==5)forbidden|=1<<j;
        if(j&&rows[j]==rows[j-1])order|=1<<j;
    }
    for(int i=start;i<(int)four.size();i++){
        int m=four[i];
        if((m&forbidden) || (m&order&~(m<<1))) continue;
        int plus=0;
        bool legal=true;
        for(int r=n-1;r>=0;r--){
            int common=pc[m&pts[r]];
            if(common==0||common+excess[r]>3){legal=false;break;}
            plus+=common-1;
            if(plus>2){legal=false;break;}
        }
        if(!legal)continue;
        pts[n]=m;excess[n]=plus;
        for(int r=0;r<n;r++)excess[r]+=pc[m&pts[r]]-1;
        for(int b=m;b;b&=b-1)rows[one[b]]+=1<<n;
        light(n+1,i+1);
        for(int b=m;b;b&=b-1)rows[one[b]]-=1<<n;
        for(int r=0;r<n;r++)excess[r]-=pc[m&pts[r]]-1;
    }
}
int main(){
    for(int i=1;i<32768;i++){
        pc[i]=popcount(unsigned(i));
        one[i]=countr_zero(unsigned(i));
        if(i<8192 && pc[i]==4)four.push_back(i);
    }
    for(int n=1;n<=5;n++)for(int i=0;i<(1<<n);i++)small[n][pc[i]].push_back(i);
    light(0,0);
    for(int i=10;i<=14;i++)fprintf(stderr,"Low points %d prefixes %lld search %lld links %lld\n",i,nodes[i],finishNodes[i],num[i]);
}
