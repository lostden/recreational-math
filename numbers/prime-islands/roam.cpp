// Find large connected prime islands, varying the first odd label.
// The output includes each prime label in the component, in Hilbert order.
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <numeric>
#include <algorithm>
#include <chrono>
#include <cstdint>
using namespace std;
int main(int argc,char**argv){
    setbuf(stdout,nullptr);
    if(argc<5)return 1;
    int n=atoi(argv[1]),start=atoi(argv[2]),last=atoi(argv[3]),target=atoi(argv[4]);
    if(n<1||n>12||!(start&1)||last<start||start<1||last>500000000)return 1;
    int side=1<<n,N=1<<(2*n),stride=side+2;
    vector<unsigned char> a(stride*stride);
    vector<int> where(N),inv(a.size());
    for(int d=0;d<N;d++){
        int x=0,y=0;
        for(int l=1,t=d;l<side;l*=2,t/=4){
            int b=(t>>1)&1,c=(t^b)&1;
            if(!c){if(b){x=l-1-x;y=l-1-y;}swap(x,y);}
            x+=l*b;y+=l*c;
        }
        where[d]=(y+1)*stride+x+1;
        inv[where[d]]=d;
    }
    int M=last/2+N;
    vector<bool> composite(M);composite[0]=true;
    vector<int> primes;
    for(int j=1;j<M;j++)if(!composite[j]){
        int64_t u=j*2+1;
        if(j>=start/2)primes.push_back(j);
        for(int64_t k=u*u/2;k<M;k+=u)composite[k]=true;
    }
    primes.push_back(M+1);
    int i=0,j=0,mx=0;
    vector<int> q(256);
    auto t0=chrono::steady_clock::now();
    for(int f=start;f<=last;f+=2){
        int u=f/2;
        while(primes[i]<u)i++;
        while(primes[j]<u+N)j++;
        for(int k=i;k<j;k++)a[where[primes[k]-u]]=1;
        int here=0;
        for(int k=i;k<j;k++){
            int z=where[primes[k]-u];
            if(!a[z])continue;
            a[z]=0;q[0]=z;int size=1;
            for(int h=0;h<size;h++){
                int y=q[h];
                if(size+4>=int(q.size()))q.resize(2*q.size());
                for(int w:{y-1,y+1,y-stride,y+stride})if(a[w]){
                    a[w]=0;q[size++]=w;
                }
            }
            here=max(here,size);
            if(size>=target){
                printf("ISLAND %d %d %d %d %d",n,f,size,z%stride-1,z/stride-1);
                vector<int> labels;
                for(int h=0;h<size;h++)labels.push_back(f+2*inv[q[h]]);
                sort(labels.begin(),labels.end());
                for(int k:labels)printf(" %d",k);
                printf("\n");
            }
        }
        mx=max(mx,here);
        if((f-start+2)%(n<=6?200000:20000)==0||f+2>last){
            double dt=chrono::duration<double>(chrono::steady_clock::now()-t0).count();
            printf("Through %d max %d %.2fs %.2f million cells/s\n",f,mx,dt,((f-start+2)*.5)*N/(dt*1.e6));
        }
    }
}
