// Six-bit membership words. A column contains two words in either order.
// Orientations of neighboring columns may be optimized independently.
typedef unsigned int U;
#define D __device__ __forceinline__
struct RNG{
    U x,y;
    D U operator()(){
        U a=x,b=y; U o=(a+b)*0x9e3779bb;
        b^=a;x=__funnelshift_l(a,a,26)^b^(b<<9); y=__funnelshift_l(b,b,13);
        return o^(o>>13);
    }
};
D int edge(U x,U y){
    U a=x&63,b=(x>>6)&63,c=y&63,d=(y>>6)&63;
    U s=(a^b)&(c^d);
    int h=__popc((a|b)^(c|d));
    int m=__popc(s&(a^c)),n=__popc(s&(a^d));
    return h+2*min(m,n);
}
constexpr int B=128;
extern "C" __global__ void search(U *g,int *cost,U seed,int loops,int temp1,int temp2,int mov){
    __shared__ U data[32][B];
    int tid=threadIdx.x,id=blockIdx.x*B+tid;
    U st=seed^((id+1)*0x85ebca6bu);st^=st>>16;st*=0x7feb352d;st^=st>>15;st*=0x846ca68b;st^=st>>16;
    RNG rng={st,id*0x243f6a88u+seed+1};
    #define X(k) data[k][tid]
    #define read(a) ((X((a)&31)>>(6*((a)>>5)))&63)
    #define find(a) ((X((a)&31)>>(12+6*((a)>>5)))&63)
    #define change(a,v) X((a)&31)^=(v)<<(6*((a)>>5))
    #define update(a,v) X((a)&31)^=(v)<<(12+6*((a)>>5))
    #define prev(x) ((x)==0?0:X((x)-1))
    #define next(x) ((x)==31?0:X((x)+1))
    int score=0;U last=0;
    #pragma unroll 4
    for(int i=0;i<32;++i){
        U v=g[i*gridDim.x*B+id];X(i)=v;score+=edge(last,v);last=v;
    }
    score+=edge(last,0);
    int best=score==14?18:score;
    float temp=temp1*.001f,inc=(temp2-temp1)*.001f/loops;
    #pragma unroll 1
    for(int t=0;t<loops && score>12;++t,temp+=inc){
        U r=rng(),q=rng();
        int a=r&63;
        int i=a&31;
        int va=read(a);
        int b=(r>>7)&63;
        int type=q&63;
        if(mov && (t&31)==0){
            int j=b&31;if(i>j){int u=i;i=j;j=u;}
            U A=X(i),Z=X(j),L=prev(i),R=next(j);
            int delta=edge(L,Z)+edge(A,R)-edge(L,A)-edge(Z,R);
            if(delta>0 && float(rng())>=4294967296.f*__expf(-float(delta)/temp))continue;
            score+=delta;
            for(;i<j;++i,--j){
                U l=X(i)&4095,w=X(j)&4095,d=i^j;
                update(l&63,d);update(l>>6,d);update(w&63,d);update(w>>6,d);
                X(i)^=l^w;X(j)^=l^w;
            }
        }else{
            U bit=1u<<(((r>>14)&255)%6);
            if(type>=29) {
                U z=bit;
                if(type>=53)z|=1u<<(((r>>22)&255)%6);
                int v=va^z;
                b=find(v);
            }
            int j=b&31;
            if(i==j)continue;
            int vb=read(b);
            U A=X(i),Z=X(j),L=prev(i),R=next(i),M=prev(j),N=next(j);
            U h=va^vb;
            U p=h<<(6*(a>>5)),w=h<<(6*(b>>5));
            U aa=A^p,zz=Z^w;
            int delta;
            if(i==j+1)delta=edge(M,zz)+edge(zz,aa)+edge(aa,R)-edge(M,Z)-edge(Z,A)-edge(A,R);
            else if(j==i+1)delta=edge(L,aa)+edge(aa,zz)+edge(zz,N)-edge(L,A)-edge(A,Z)-edge(Z,N);
            else delta=edge(L,aa)+edge(aa,R)+edge(M,zz)+edge(zz,N)-edge(L,A)-edge(A,R)-edge(M,Z)-edge(Z,N);
            if(delta>0 && float(q>>6)>=67108864.f*__expf(-float(delta)/temp))continue;
            score+=delta;
            X(i)=aa;X(j)=zz;
            update(va,(a^b));update(vb,(a^b));
        }
        if(score<best || (score==14 && !(rng()&127))){
            best=score;
            if(best<=14){
                for(int k=0;k<32;++k)g[k*gridDim.x*B+id]=X(k);
            }
        }
    }
    if(best>14){
        for(int k=0;k<32;++k)g[k*gridDim.x*B+id]=X(k);
    }
    cost[id]=best<=14?best:score;
}
