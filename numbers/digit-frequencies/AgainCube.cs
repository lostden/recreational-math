using System;
using System.IO;
using System.Linq;
using System.Diagnostics;
using System.Collections.Generic;
public sealed class AgainCube {
    int d,f,h,j,n,mask;
    long mod;
    readonly List<long> tails=new();
    int[] first;
    int shift;
    int[] letter={911941,38258,104427,371053,663138,541637,101358,135091,836473,253452};
    int[] fours=new int[10000];
    bool[] ok=new bool[9];
    int[] digits;
    int target;
    long count,least=long.MaxValue,greatest,xor;
    Int128 sum,scale;
    StreamWriter outfile,proof;
    Stopwatch sw=new Stopwatch();
    long p10(int a){
        long r=1;
        for(int i=0;i<a;i++)r*=10;
        return r;
    }
    int Score(long value,int k){
        int x=0;
        while(k>=4){x+=fours[value%10000];value/=10000;k-=4;}
        if(k!=0)x+=fours[value]-letter[0]*(4-k);
        return x;
    }
    void Check(long r){
        Span<int> cnt=stackalloc int[10];cnt.Clear();
        string s=((Int128)r*r*r).ToString();
        if(s.Length!=n)throw new Exception(s);
        foreach(char c in s)cnt[c-'0']++;
        for(int e=0;e<10;e++)if(cnt[e]!=f*((mask>>e)&1))return;
        count++;xor^=r;sum+=r;
        least=Math.Min(r,least);greatest=Math.Max(r,greatest);
        if(count<2500000)proof.WriteLine($"{r} {s}");
    }
    void Low(int k,long x,long p){
        if(k==j){tails.Add(x);return;}
        for(long z=x;z<x+10*p;z+=p){
            int e;
            if(p<=100000)e=(int)(z*z*z/p%10);
            else e=(int)(((Int128)z*z*z)/p%10);
            if(((mask>>e)&1)!=0)Low(k+1,z,p*10);
        }
    }
    long start(Int128 x){
        long t=(long)Math.Pow((double)x,1.0/3.0);
        while((Int128)t*t*t>=x)t--;
        do{t++;}while((Int128)t*t*t<x);
        return t;
    }
    void Top(long x,int k,int u){
        if(k!=0){
            foreach(int a in digits)if(x!=0||a!=0)Top(x*10+a,k-1,u-letter[a]);
            return;
        }
        Int128 low=x*scale;
        long upper=start(low+scale);
        long lower=start(low);
        long block=lower/mod*mod;
        int z=first[(lower-block)>>shift];
        for(;;z++){
            if(z==tails.Count){block+=mod;z=0;}
            long r=block+tails[z];
            if(r>=upper)break;
            if(r<lower||!ok[r%9])continue;
            long rest;
            if(n-h<=18)rest=unchecked(r*r*r-(long)low);
            else{
                Int128 t=(Int128)r*r*r-low;
                rest=(long)(t%10000000000000000);
                if(Score(rest,16)+Score((long)(t/10000000000000000),n-h-16)==u)Check(r);
                continue;
            }
            if(Score(rest,n-h)==u)Check(r);
        }
    }
    public void Solve(int digitsWanted,int copies,int top,int bottom){
        d=digitsWanted;f=copies;h=top;j=bottom;n=d*f;
        mod=p10(j);
        scale=1;for(int i=h;i<n;i++)scale*=10;
        string label=$"cubetest-{d}-{f}";
        using var writ=new StreamWriter(""+label+".log"){AutoFlush=true};
        using var res=new StreamWriter(""+label+".tsv");
        outfile=writ;proof=res;sw.Start();
        for(int a=0;a<10000;a++){
            int x=a;
            for(int b=0;b<4;b++,x/=10)fours[a]+=letter[x%10];
        }
        for(mask=0;mask<1024;mask++){
            digits=Enumerable.Range(0,10).Where(i=>((mask>>i)&1)!=0).ToArray();
            if(digits.Length!=d)continue;
            int w=digits.Sum()*f;target=digits.Sum(t=>letter[t])*f;
            ok=Enumerable.Range(0,9).Select(r=>(r*r*r-w)%9==0).ToArray();
            if(!ok.Any(t=>t))continue;
            tails.Clear();
            Low(0,0,1);
            if(tails.Count==0)continue;
            tails.Sort();shift=0;
            while((mod>>shift)>Math.Min(2500000,tails.Count))shift++;
            first=new int[(mod>>shift)+1];
            for(int z=0,i=0;i<first.Length;i++){
                while(z<tails.Count&&(tails[z]>>shift)<i)z++;first[i]=z;
            }
            Top(0,h,target);
            Log(mask);
        }
        Log(1024);
    }
    void Log(int a){
        outfile.WriteLine($"case {d}*{f} set {a} {count} min {least} max {greatest} sum {sum} xor {xor} seconds {sw.Elapsed.TotalSeconds:f1}");
    }
}
