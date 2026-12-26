using System;
using System.Numerics;
using System.Linq;
using System.IO;
using System.Diagnostics;
using System.Collections.Generic;

// Independent tally. Screen with a 16-bit linear combination of the
// digit counts. Every match must then pass a direct count on its string.
public sealed class RecountSquares
{
    readonly int[] weights = {16783,21379,11415,2800,29158,33057,61281,13032,59155,41307};
    int[] vals4=new int[10000],vals3=new int[1000],vals5=new int[100000];
    bool[] accepted=new bool[65536];
    long count=0,lo=long.MaxValue,hi=0,xor=0;
    Int128 sum;
    int f,k;
    Stopwatch clock=new();
    StreamWriter stat;
    int Weight(int x,int d){
        int m=0;
        for(int i=0;i<d;i++,x/=10)m+=weights[x%10];
        return m;
    }
    public RecountSquares(){
        for(int i=0;i<10000;i++)vals4[i]=Weight(i,4);
        for(int i=0;i<1000;i++)vals3[i]=Weight(i,3);
        for(int i=0;i<100000;i++)vals5[i]=Weight(i,5);
    }
    void Prepare(int order,int rep){
        f=rep;k=order;clock.Start();
        for(int mask=0;mask<1024;mask++){
            if(int.PopCount(mask)!=k)continue;
            int s=0;
            for(int i=0;i<10;i++)if((mask&(1<<i))!=0)s+=weights[i]*f;
            accepted[s&65535]=true;
        }
    }
    void Inspect(long root,int mask=0){
        Span<int> group=stackalloc int[10];group.Clear();
        Int128 q=(Int128)root*root;
        string str=q.ToString();
        if(str.Length!=k*f)throw new Exception("length");
        foreach(char c in str)++group[c-'0'];
        int a=0;
        for(int d=0;d<10;d++){
            if(group[d]==0)continue;
            if(group[d]!=f)return;
            a|=1<<d;
        }
        if(mask!=0&&mask!=a)return;
        count++;xor^=root;sum+=root;
        lo=Math.Min(lo,root);hi=Math.Max(hi,root);
    }
    void Log(long a){
        stat.WriteLine($"at {a} count {count} min {lo} max {hi} sum {sum} xor {xor} sec {clock.Elapsed.TotalSeconds:f2}");
    }
    public void Triples(string fname,int order,long start,long end){
        // Split the root into upper and lower 6-digit chunks.
        using var write=new StreamWriter(fname){AutoFlush=true};stat=write;
        Prepare(order,3);
        int[] L=new int[1000000];
        for(long x=0;x<L.Length;x++)L[x]=Weight((int)(x*x%1000000),6);
        for(long a=start/1000000;a<=(end-1)/1000000;a++){
            long t=a*1000000,top=a*a;
            long begin=Math.Max(t,start),stop=Math.Min(t+1000000,end);
            long y=(begin+2)/3*3-t, last=stop-t;
            for(;y<last;y+=3){
                long m=2*a*y+y*y/1000000;
                long h=top+m/1000000;
                int w=L[y]+vals3[m%1000]+vals3[m/1000%1000];
                if(order==8)w+=vals4[h%10000]+vals4[h/10000%10000]+vals4[h/100000000];
                else if(order==7)w+=vals3[h%1000]+vals3[h/1000%1000]+vals3[h/1000000];
                else w+=vals3[h%1000]+vals3[h/1000];
                if(accepted[w&65535])Inspect(t+y);
            }
            if(a%10000==0)Log(t);
        }
        Log(end);
    }
    int flags;
    readonly List<int> residues=new();
    int[] skip;
    void LowRoots(int len,int x,int scale){
        if(len==8){residues.Add(x);return;}
        for(int d=0;d<10;d++){
            int b=x+d*scale;
            int digit=(int)((long)b*b/scale%10);
            if((flags&(1<<digit))!=0)LowRoots(len+1,b,scale*10);
        }
    }
    int[] allowed;
    void Prefix(int high,int left){
        if(left>0){
            foreach(int d in allowed)if(high!=0||d!=0)Prefix(high*10+d,left-1);return;
        }
        const long mod=100000000;
        // Fix the first 8 and last 8 digits; square roots lie in an
        // interval of length far below the modulus. Round the endpoints
        // outward, verifying the upper block exactly before each count.
        long lower=(long)(Math.Sqrt(high*10.0)*100000000.0)-1;
        long upper=(long)(Math.Sqrt((high+1)*10.0)*100000000.0)+2;
        int offset=(int)(lower%mod);
        int j=skip[offset/1000];
        long start=lower-offset;
        int head=vals4[high/10000]+vals4[high%10000];
        for(;;j++){
            if(j==residues.Count){j=0;start+=mod;}
            long r=start+residues[j];
            if(r>=upper)break;
            if(r<lower)continue;
            long part=unchecked(r*r-high*100000000000000000L);
            if(part<0||part>=100000000000000000L)continue;
            int W=head+vals4[part%10000]+vals4[part/10000%10000]+vals4[part/mod%10000]+vals5[part/1000000000000];
            if(accepted[W&65535])Inspect(r,flags);
        }
    }
    public void Fives(string fname){
        using var write=new StreamWriter(fname){AutoFlush=true};stat=write;
        Prepare(5,5);skip=new int[100000];
        for(flags=31;flags<1024;flags++){
            if(int.PopCount(flags)!=5)continue;
            allowed=Enumerable.Range(0,10).Where(d=>(flags&(1<<d))!=0).ToArray();
            if(!Enumerable.Range(0,9).Any(r=>r*r%9==allowed.Sum()*5%9))continue;
            residues.Clear();LowRoots(0,0,1);
            if(residues.Count==0)continue;
            residues.Sort();
            for(int i=0,j=0;i<skip.Length;i++){
                while(j<residues.Count&&residues[j]<i*1000)j++;
                skip[i]=j;
            }
            Prefix(0,8);Log(flags);
        }
        Log(1024);
    }
}
