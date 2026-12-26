// Independent count: compute each power by multiplication in base 10^8.
// Every hit is checked again using BigInteger. Internal cross-check.
using System;
using System.IO;
using System.Linq;
using System.Numerics;
using System.Runtime.CompilerServices;
using System.Collections.Generic;
public static class DirectCounts{
    const long B=100000000;
    const int Mask=(1<<19)-1;
    static readonly int[] w={123451,338548,212186,28119,172611,304144,329719,21675,59580,349725};
    static int[] table=new int[10000];
    static int power,n,zeroes;
    static bool[] marks=new bool[Mask+1];
    sealed class Stat{
        public int freq;
        public long count,totalXor,lo,hi;
        public Int128 sum;
        public void Hit(long r){
            if(count==0)lo=r;
            hi=r;count++;totalXor^=r;sum+=r;
        }
        public void Print(){
            Console.WriteLine($"P{power}({n/freq}.{freq}) count {count} roots {lo} to {hi} sum {sum} xor {totalXor}");
        }
    }
    static Stat a,b;
    static StreamWriter hits;
    [MethodImpl(MethodImplOptions.AggressiveInlining)]
    static int Score(long x){
        return table[x/10000]+table[x%10000];
    }
    static long Root(int d,int p){
        BigInteger y=BigInteger.Pow(10,d);
        long t=(long)Math.Pow(10,d/(double)p);
        while(BigInteger.Pow(t,p)>=y)t--;
        while(BigInteger.Pow(t,p)<y)t++;
        return t;
    }
    static void Test(long r){
        var val=BigInteger.Pow(r,power).ToString();
        if(val.Length!=n)throw new Exception(val);
        Span<int> h=stackalloc int[10];h.Clear();
        foreach(char ch in val)h[ch-'0']++;
        int f=h[val[0]-'0'];
        foreach(int k in h)if(k!=0&&k!=f)return;
        if(f==a.freq)a.Hit(r);
        else if(f==b.freq)b.Hit(r);
        else return;
        hits.WriteLine($"{f},{r},{val}");
    }
    [MethodImpl(MethodImplOptions.AggressiveInlining)]
    static int Evaluate(long r,int k){
        long hi=r/B,lo=r%B;
        long x=lo*lo,y=2*hi*lo+x/B,z=hi*hi+y/B;
        long x0=x%B, x1=y%B, x2=z;  // r^2 < 4e25
        long t=x0*lo, c0=t%B;
        t=x1*lo+x0*hi+t/B;long c1=t%B;
        t=x2*lo+x1*hi+t/B;long c2=t%B;
        t=x2*hi+t/B;long c3=t%B,c4=t/B;
        if(k==3)return Score(c0)+Score(c1)+Score(c2)+Score(c3)+Score(c4);
        t=c0*lo;long d0=t%B;
        t=c1*lo+c0*hi+t/B;long d1=t%B;
        t=c2*lo+c1*hi+t/B;long d2=t%B;
        t=c3*lo+c2*hi+t/B;long d3=t%B;
        t=c4*lo+c3*hi+t/B;long d4=t%B,d5=c4*hi+t/B;
        if(k==4)return Score(d0)+Score(d1)+Score(d2)+Score(d3)+Score(d4)+Score(d5%B)+Score(d5/B);
        t=d0*lo;int result=Score(t%B);
        t=d1*lo+d0*hi+t/B;result+=Score(t%B);
        t=d2*lo+d1*hi+t/B;result+=Score(t%B);
        t=d3*lo+d2*hi+t/B;result+=Score(t%B);
        t=d4*lo+d3*hi+t/B;result+=Score(t%B);
        long d6=d5/B;d5%=B;
        t=d5*lo+d4*hi+t/B;result+=Score(t%B);
        t=d6*lo+d5*hi+t/B;result+=Score(t%B);
        t=d6*hi+t/B;return result+Score(t);
    }
    public static void Find(int e,int length,int f,int g)=>Range(e,length,f,g,0,7000000000000);
    public static void Range(int e,int length,int f,int g,long start,long end){
        var output=$"direct-{e}-{length}-{start}.csv";
        using var wr=new StreamWriter(output);
        hits=wr;
        for(int i=0;i<10000;i++){
            int x=i;
            table[i]=w[x%10]+w[x/10%10]+w[x/100%10]+w[x/1000];
        }
        a=new Stat{freq=f};b=new Stat{freq=g};power=e;n=length;
        int fill=(e==3?40:e==4?56:64)-n;
        zeroes=fill*w[0];
        Array.Clear(marks);
        for(int i=1;i<1024;i++){
            int d=int.PopCount(i);
            if(n!=d*f&&n!=d*g)continue;
            int t=zeroes;
            for(int j=0;j<10;j++)if((i&(1<<j))!=0)t+=w[j]*(n/d);
            marks[t&Mask]=true;
        }
        long first=Math.Max(start,Root(n-1,e)),stop=Math.Min(end,Root(n,e));
        long step=(f%3==0&&g%3==0)||(f==g&&f*10==n)?3:1;
        first+=((step-first%step)%step);
        for(long r=first;r<stop;r+=step){
            int score=Evaluate(r,e);
            if(marks[score&Mask])Test(r);
        }
        Console.WriteLine($"first {first} stop {stop} step {step}");
        a.Print();if(f!=g)b.Print();
    }
}
