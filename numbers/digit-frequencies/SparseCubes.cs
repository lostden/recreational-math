/*
World!Of Numbers. Additional totals for cubes.
By Manas Agarwal with OpenAI Codex, which developed the
method, wrote the programs and ran the checks.

C# 12 on .NET 8 or later. No external packages or data. With PowerShell
7.4 or later, run these commands in the directory with the listing.

Add-Type -TypeDefinition (Get-Content -Raw SparseCubes.cs) -CompilerOptions '/optimize'
[SparseCubes]::Count(5,6,7,7)
[SparseCubes]::Count(5,7,8,9)
[SparseCubes]::Count(6,6,8,8)

Or call SparseCubes.Count from Program.cs in a Release build.
The arguments are number of digits, frequency, prefix and suffix lengths.
*/
using System;
using System.Collections.Generic;
using System.Numerics;

public sealed class SparseCubes
{
    // Counts use six bits per digit, with no carry into another digit.
    static ulong D(int d) => 1UL << (6*d);
    static ulong F(long x, int n)
    {
        ulong result = 0;
        for (int i=0; i<n; i++,x/=10) result += D((int)(x%10));
        return result;
    }
    static long Power(int k)
    {
        long result = 1;
        while (k-- > 0) result *= 10;
        return result;
    }
    static long CeilRoot(Int128 x)
    {
        long guess = (long)Math.Cbrt((double)x);
        while ((Int128)guess*guess*guess < x) guess++;
        while ((Int128)(guess-1)*(guess-1)*(guess-1) >= x) guess--;
        return guess;
    }
    readonly int distinct, copies, front, back, middle;
    readonly Int128 scale;
    readonly long unit;
    readonly ulong[] group = new ulong[10000];
    readonly int[] digits;
    int mask, digitSum;
    long hits, first = long.MaxValue, last = 0, check;
    Int128 sum;
    SparseCubes(int d, int f, int h, int j)
    {
        distinct=d; copies=f; front=h; back=j;
        middle=d*f-h-j;
        if (d*f>36 || j<1 || j>11 || h<1 || h>14 || middle<0 || middle>24)
            throw new ArgumentException("Choose smaller blocks or a different split.");
        scale=(Int128)Power(j)*Power(middle/2)*Power(middle-middle/2);
        unit=Power(j);
        digits=new int[d];
        for (int x=0; x<10000; x++) group[x]=F(x,4);
    }

    // The only digit restrictions here concern the last 'back' places.
    struct Tail
    {
        public long residue;
        public ulong counts;
    }
    readonly List<Tail> tails = new();
    void Endings(int i, long r, long p, ulong counts)
    {
        if (i == back)
        {
            tails.Add(new Tail{residue=r,counts=counts});
            return;
        }
        for (int d=0; d<10; d++)
        {
            long x=r+d*p;
            int t = p<=100000 ? (int)(unchecked(x*x*x)/p%10) : (int)((Int128)x*x*x/p%10);
            if ((mask & (1<<t))==0 || ((counts >> (6*t))&63)>=(uint)copies) continue;
            Endings(i+1,x,10*p,counts+D(t));
        }
    }

    // Bucket the residues by size and by their value modulo 3.
    int period, shift, bins;
    int[] start, roots;
    Tail[] bucket;
    int Key(long x) => (int)(x%period)*bins + (int)(x>>shift);
    bool Index()
    {
        if (tails.Count == 0) return false;
        period = 3;
        var wanted = new List<int>();
        for (int t=0; t<period; t++) if ((t*t*t-digitSum)%9==0) wanted.Add(t);
        roots=wanted.ToArray();
        shift=0;
        while ((unit>>shift)>Math.Min(250000,Math.Max(1000,tails.Count/period))) shift++;
        bins=(int)(unit>>shift)+1;
        int n=bins*period;
        start=new int[n+1];
        foreach (var t in tails) start[Key(t.residue)]++;
        for (int i=1; i<=n; i++) start[i]+=start[i-1];
        bucket=new Tail[tails.Count];
        foreach (var t in tails) bucket[--start[Key(t.residue)]]=t;
        tails.Clear();
        return true;
    }
    void Begin(int left, long x, ulong counts, ulong target)
    {
        if (left==0) { Test(x,target-counts); return; }
        foreach (int d in digits)
        {
            if (d==0 && x==0) continue;
            if (((counts>>(6*d))&63) >= (uint)copies) continue;
            Begin(left-1,x*10+d,counts+D(d),target);
        }
    }
    ulong Center(long value,int size)
    {
        ulong result=0;
        int i=size;
        for (; i>=4; i-=4,value/=10000) result+=group[value%10000];
        // The unused leading positions in the lookup were all zero.
        if (i!=0) result+=group[value]-(ulong)(4-i);
        return result;
    }
    void Test(long prefix, ulong needed)
    {
        Int128 low=prefix*scale;
        long lower=CeilRoot(low), upper=CeilRoot(low+scale);
        if (lower>=upper) return;
        long block=lower-lower%unit;
        for (; block<upper; block+=unit)
        {
            long a=Math.Max(0,lower-block), b=Math.Min(unit,upper-block);
            int begin=(int)(a>>shift), end=(int)((b-1)>>shift)+1;
            foreach (int w in roots)
            {
                int offset=(int)((w+period-block%period)%period)*bins;
                int stop=start[offset+end];
                for (int t=start[offset+begin]; t<stop; t++)
                {
                    long s=bucket[t].residue;
                    if (s<a || s>=b) continue;
                    long r=block+s;
                    Int128 mid=((Int128)r*r*r-low)/unit;
                    ulong center;
                    if (middle<=18) center=Center((long)mid,middle);
                    else center=Center((long)(mid%1000000000000),12)
                              + Center((long)(mid/1000000000000),middle-12);
                    if (bucket[t].counts+center!=needed) continue;
                    hits++; sum+=r; check^=r;
                    first=Math.Min(first,r); last=Math.Max(last,r);
                }
            }
        }
    }
    void Run()
    {
        for (mask=1; mask<1024; mask++)
        {
            if (int.PopCount(mask)!=distinct) continue;
            int pos=0;
            digitSum=0;
            ulong target=0;
            for (int d=0; d<10; d++)
            {
                if ((mask&(1<<d))==0) continue;
                digits[pos++]=d; digitSum+=d*copies; target+=D(d)*(uint)copies;
            }
            if (digitSum%9 is not (0 or 1 or 8)) continue;
            tails.Clear();
            Endings(0,0,1,0);
            if (Index()) Begin(front,0,0,target);
        }
        if (hits==0) first=0;
        Console.WriteLine($"P3({distinct}.{copies})  count {hits}, roots {first} to {last}, sum {sum}, xor {check}");
    }
    public static void Count(int digits,int frequency,int high,int low)
        => new SparseCubes(digits,frequency,high,low).Run();
}
