// Integer Lagrangian lower bounds for completions of a partial packing.
// A nontrivial piece is assigned to one of the heptominoes it contains.
// Each group can provide at most one member of the packing.
struct SlackCut{
    static constexpr int Q=4096;
    int pin[108],sum[108],arg[108],price[108],slope[108],times[108],mm[108];
    V buf,saved;
    uint64_t cycles=0,first=0,fallen=0;
    bool reduce(V& ids,B free,int cost,int steps,bool trim){
        int hits[N]={},T=(goal-1-cost)*Q;
        if(T<0)return true;
        B live=0;
        for(int i:ids){
            live|=pool[i].m;
            for(B x=pool[i].m;x;x&=x-1)hits[lo(x)]++;
        }
        T-=cnt(free^live)*7*Q;
        if(T<0)return true;
        const int k=ids.size();
        buf.resize(k);saved.resize(k);
        for(B x=live;x;x&=x-1){
            int j=lo(x);
            int v=hits[j]==1?5*Q:hits[j]<5?3*Q:Q;
            price[j]=min(7*Q,weight[j]+v);
            mm[j]=0;
        }
        V groups;
        for(int u=0;u<k;u++){
            int z=ids[u];
            int best=0,j=0;
            for(B x=pool[z].m;x;x&=x-1){
                int b=lo(x);
                if(hits[b]>best)best=hits[b],j=b;
            }
            if(!mm[j]++)groups.push_back(j);
            buf[u]=j;
        }
        int lb=-1000000000;
        int stale=0;
        float mu=1.78f;
        for(int it=0;it<steps;it++){
            cycles++;
            int L=0;
            for(B x=live;x;x&=x-1){
                int j=lo(x);L+=price[j];slope[j]=1;
            }
            for(int g:groups){sum[g]=0;arg[g]=-1;}
            for(int u=0;u<k;u++){
                auto r=pool[ids[u]];
                int d=r.n*Q;
                for(B x=r.m;x;x&=x-1)d-=price[lo(x)];
                int g=buf[u];
                if(d<sum[g]){sum[g]=d;arg[g]=u;}
            }
            for(int g:groups)if(arg[g]>=0){
                L+=sum[g];
                for(B x=pool[ids[arg[g]]].m;x;x&=x-1)slope[lo(x)]--;
            }
            if(L>T){if(it==0)first++;return true;}
            if(L>lb){
                stale=0;
                lb=L;
                if(trim){
                    for(B x=live;x;x&=x-1){int j=lo(x);pin[j]=price[j];}
                    for(int g:groups)times[g]=sum[g];
                }
            }else if(++stale==6){stale=0;mu*=.75f;}
            int norm=0;
            for(B x=live;x;x&=x-1){
                int j=lo(x);
                if(slope[j]>0&&price[j]>=7*Q)slope[j]=0;
                norm+=slope[j]*slope[j];
            }
            if(!norm)break;
            int step=min(int(1.6*Q),max(1,int(mu*(T+1-L)/norm)));
            for(B x=live;x;x&=x-1){
                int j=lo(x);
                price[j]=min(7*Q,max(-32*Q,price[j]+step*slope[j]));
            }
        }
        if(trim){
            int h=0;
            for(int u=0;u<k;u++){
                auto r=pool[ids[u]];
                int d=r.n*Q;
                for(B x=r.m;x;x&=x-1)d-=pin[lo(x)];
                if(lb+d-times[buf[u]]<=T)ids[h++]=ids[u];
            }
            fallen+=k-h;
            ids.resize(h);
        }
        return false;
    }
};
SlackCut cut;
int rounds=52;
