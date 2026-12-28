// Enumerate free polyominoes in all possible tight bounding rectangles.
// Manas Agarwal with OpenAI Codex. C++17. Run ./rectangle 7
#include <algorithm>
#include <array>
#include <cstdio>
#include <set>
#include <string>
#include <vector>
using namespace std;
using Cell=pair<int,int>;
using Shape=vector<Cell>;
int n;
set<Shape> shapes;
long long tried=0;

Shape normal(const Shape& p){
    Shape best;
    for(int a:{-1,1})for(int b:{-1,1})for(int flip=0;flip<=1;flip++){
        Shape q;
        int l=20,t=20;
        for(auto [x,y]:p){
            if(flip)swap(x,y);
            q.emplace_back(a*x,b*y);
            l=min(l,a*x);t=min(t,b*y);
        }
        for(auto& [x,y]:q){x-=l;y-=t;}
        sort(q.begin(),q.end());
        if(best.empty()||q<best)best=q;
    }
    return best;
}
void visit(int h,int w,int first,int left,Shape& s,int edges){
    if(!left){
        if(edges!=15)return;
        bool in[10][10]={};
        for(auto [x,y]:s)in[x][y]=true;
        int reached=0;
        auto walk=[&](auto&& self,int x,int y)->void{
            if(x<0||x>=w||y<0||y>=h||!in[x][y])return;
            in[x][y]=false;++reached;
            self(self,x-1,y);self(self,x+1,y);self(self,x,y-1);self(self,x,y+1);
        };
        walk(walk,s[0].first,s[0].second);
        if(reached==n)shapes.insert(normal(s));
        return;
    }
    if(first>=w && !(edges&1))return;
    for(int j=first;j<=h*w-left;j++){
        int x=j%w,y=j/w;
        s.emplace_back(x,y);
        visit(h,w,j+1,left-1,s,edges|(y==0)|((x==0)<<1)|((y+1==h)<<2)|((x+1==w)<<3));
        s.pop_back();
    }
}
int main(int argc,char**argv){
    n=argc==2?atoi(argv[1]):7;
    if(n<2||n>10)return 1;
    // Every added square increases the two side lengths by at most one in total.
    for(int w=1;w<=n;w++)for(int h=w;w+h<=n+1;h++)if(w*h>=n){
        Shape s;visit(h,w,0,n,s,0);
    }
    int both=0,onlyM=0,onlyC=0,neither=0,id=0;
    for(const auto& s:shapes){
        int grid[10][10]={},h=0,w=0;
        for(int i=0;i<n;i++){
            auto[x,y]=s[i];grid[x][y]=i+1;
            h=max(h,y+1);w=max(w,x+1);
        }
        // Sweep the bounding rectangle in both directions and close a run at a gap.
        int line[2][11]={},len[11]={};
        int count=0;
        for(int dir=0;dir<2;dir++){
            for(int i=0;i<(dir?w:h);i++){
                int run[10],length=0;
                for(int j=0;j<=(dir?h:w);j++){
                    int k=j==(dir?h:w)?0:(dir?grid[i][j]:grid[j][i]);
                    if(k){run[length++]=k;continue;}
                    if(length>=2){
                        len[count]=length;
                        for(int t=0;t<length;t++){
                            int z=run[t];
                            if(line[0][z])line[1][z]=count+1;
                            else line[0][z]=count+1;
                        }
                        count++;
                    }
                    length=0;
                }
            }
        }
        // Accumulate each label into its incident runs. Slot zero is unused.
        int labels[10];for(int i=0;i<n;i++)labels[i]=i+1;
        long long same=0,diff=0;
        do{
            int sum[12]={};
            for(int i=1;i<=n;i++){
                sum[line[0][i]]+=labels[i-1];
                sum[line[1][i]]+=labels[i-1];
            }
            int low=sum[1],high=low;
            unsigned long long used=0;
            for(int j=1;j<=count;j++){
                low=min(low,sum[j]);high=max(high,sum[j]);used|=1ull<<sum[j];
            }
            same+=low==high;
            diff+=used==(((1ull<<count)-1)<<low);
            tried++;
        }while(next_permutation(labels,labels+n));
        if(same&&diff)both++;else if(same)onlyM++;else if(diff)onlyC++;else neither++;
        printf("%d %lld %lld ",++id,same,diff);
        for(int y=0;y<h;y++){
            if(y)putchar('/');
            for(int x=0;x<w;x++)putchar(grid[x][y]?'#':'.');
        }
        putchar('\n');
    }
    fprintf(stderr,"size %d shapes %d assignments %lld both %d magic only %d consecutive only %d neither %d\n",n,id,tried,both,onlyM,onlyC,neither);
}
