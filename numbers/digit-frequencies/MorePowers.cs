/*
Equal digit frequencies in third, fourth and fifth powers.
By Manas Agarwal. OpenAI Codex helped with the math,
wrote the programs and ran the checks.

PowerShell 7.4 or later, C# 12 and .NET 8 or later. No other packages.
Add-Type -TypeDefinition (Get-Content -Raw MorePowers.cs) -CompilerOptions '/optimize'
[PowerCounts]::Find(3,28,4,7)
[PowerCounts]::Find(3,30,3,5)
[PowerCounts]::Find(3,32,4,4)
[PowerCounts]::Find(3,36,4,6)
[PowerCounts]::Find(4,40,4,5)
[PowerCounts]::Find(4,42,6,7)
[PowerCounts]::Find(4,45,5,5)
[PowerCounts]::Find(4,48,6,8)
[PowerCounts]::Find(5,49,7,7)
[PowerCounts]::Find(5,50,5,5)
[PowerCounts]::Find(5,54,6,6)
[PowerCounts]::Find(5,56,7,8)
Other commands use the values in the tables, or call PowerCounts.Find
from a C# console project. Use a Release build. Large searches can
take hours. The arguments are exponent, length, first frequency and
second frequency. Repeat the frequency if there is only one.
*/
using System;
using System.Numerics;
using System.Runtime.CompilerServices;

public static class PowerCounts
{
    const int Inline = (int)MethodImplOptions.AggressiveInlining;
    const long B = 10000000000000000;
    const ulong U = ((1UL << 60) - 1) / 63;
    static readonly ulong[] table = Make();
    static ulong[] Make()
    {
        ulong[] a = new ulong[10000];
        for (int j=0; j<a.Length; j++)
        {
            int x=j;
            for (int i=0; i<4; i++,x/=10) a[j] += 1UL << (6*(x%10));
        }
        return a;
    }
    [MethodImpl((MethodImplOptions)Inline)]
    static ulong Group(long value)
    {
        long a=value/100000000, b=value%100000000;
        return table[a/10000]+table[a%10000]+table[b/10000]+table[b%10000];
    }
    struct Number
    {
        // Limbs are stored least significant first.
        public long a,b,c,d;
        public Number(BigInteger v)
        {
            if (v<0) throw new ArgumentException();
            a=(long)(v%B); v/=B;
            b=(long)(v%B); v/=B;
            c=(long)(v%B); v/=B;
            d=(long)v;
            if (d>=B) throw new ArgumentException();
        }
        public BigInteger Read() => ((new BigInteger(d)*B+c)*B+b)*B+a;
        [MethodImpl((MethodImplOptions)Inline)]
        static long Carry(ref long x,long y)
        {
            long t=x+y-B;
            long sign=t>>63;
            x=t+(sign&B);
            return sign+1;
        }
        [MethodImpl((MethodImplOptions)Inline)]
        public void Two(in Number n)
        {
            b+=n.b+Carry(ref a,n.a);
        }
        [MethodImpl((MethodImplOptions)Inline)]
        public void Three(in Number n)
        {
            c+=n.c+Carry(ref b,n.b+Carry(ref a,n.a));
        }
        [MethodImpl((MethodImplOptions)Inline)]
        public void Four(in Number n)
        {
            d+=n.d+Carry(ref c,n.c+Carry(ref b,n.b+Carry(ref a,n.a)));
        }
        [MethodImpl((MethodImplOptions)Inline)]
        public ulong Count(int digits)
        {
            ulong hist=Group(a)+Group(b);
            if (digits<=32) return hist-(uint)(32-digits);
            hist+=Group(c);
            if (digits<=48) return hist-(uint)(48-digits);
            return hist+Group(d)-(uint)(64-digits);
        }
    }
    sealed class Tally
    {
        readonly int e,len;
        public readonly int shift;
        public readonly ulong frequency;
        long count,least,greatest,check;
        Int128 sum;
        public Tally(int p,int digits,int f)
        {
            if (f<1 || digits%f!=0 || digits/f>10) throw new ArgumentException();
            e=p; len=digits; frequency=(uint)f;
            shift=int.TrailingZeroCount(f);
        }
        public void Hit(long root,in Number n)
        {
            // Verify a hit a second way without the recurrence or bit fields.
            BigInteger exact=BigInteger.Pow(root,e);
            string text=exact.ToString();
            if (exact!=n.Read() || text.Length!=len) throw new Exception("power");
            Span<int> hist=stackalloc int[10]; hist.Clear();
            foreach (char c in text) hist[c-'0']++;
            foreach (int k in hist) if (k!=0 && k!=(int)frequency) throw new Exception("digits");
            if (count==0) least=root;
            greatest=root; sum+=root; check^=root; count++;
        }
        public void Print() =>
            Console.WriteLine($"P{e}({len/(int)frequency}.{frequency}) count {count} roots {least} to {greatest} sum {sum} xor {check}");
    }
    static long Threshold(int e,int digits)
    {
        long lo=0,hi=7000000000000;
        BigInteger t=BigInteger.Pow(10,digits);
        while (hi-lo>1)
        {
            long mid=(lo+hi)/2;
            if (BigInteger.Pow(mid,e)<t) lo=mid;
            else hi=mid;
        }
        if (BigInteger.Pow(hi,e)<t) throw new ArgumentException("range");
        return hi;
    }
    static bool OnlyThrees(int p,int digits,int f)
    {
        // A complete check of the possible digit sums modulo 9.
        for (int m=1; m<1024; m++)
        {
            if (int.PopCount(m)!=digits/f) continue;
            int t=0;
            for (int d=0; d<=9; d++) if ((m&(1<<d))!=0) t+=d*f;
            for (int r=1; r<9; r++)
                if (r%3!=0 && BigInteger.Pow(r,p)%9==t%9) return false;
        }
        return true;
    }

    public static void Find(int p,int digits,int f,int g)
        => Range(p,digits,f,g,0,7000000000000);
    public static void Range(int p,int digits,int f,int g,long lower,long upper)
    {
        if (p<3 || p>5 || digits<2 || (digits>(p==3?36:p==4?49:64))) throw new ArgumentException();
        var s=new Tally(p,digits,f);
        var t=new Tally(p,digits,g);
        long low=Math.Max(lower,Threshold(p,digits-1));
        long high=Math.Min(upper,Threshold(p,digits));
        long step=OnlyThrees(p,digits,f) && OnlyThrees(p,digits,g) ? 3 : 1;
        low+=(step-low%step)%step;
        if (low>=high) throw new ArgumentException("empty range");
        // Initialize forward differences of orders 0 to p at 'low'.
        var dif=new Number[6];
        var sample=new BigInteger[p+1];
        for (int i=0; i<=p; i++) sample[i]=BigInteger.Pow(low+i*step,p);
        for (int i=0; i<=p; i++)
        {
            dif[i]=new Number(sample[0]);
            for (int j=0; j<p-i; j++) sample[j]=sample[j+1]-sample[j];
        }
        Number x=dif[0],a=dif[1],b=dif[2],c=dif[3],d=dif[4],e=dif[5];
        int u=s.shift,v=t.shift;
        long r=low;
        for (; r<high; r+=step)
        {
            // Each 6-bit field is zero or f iff the vector of all
            // fields equals f times the indicated bit in each field.
            // For a valid answer the largest multiplicity is at
            // most nine in these searches. Six bits suffice. Even
            // if a rejected number fills a field with 64 copies
            // of one digit, it cannot suppress any other test.
            ulong h=x.Count(digits);
            if (((h>>u)&U)*(uint)f==h) s.Hit(r,x);
            if (f!=g && ((h>>v)&U)*(uint)g==h) t.Hit(r,x);
            // Steps are at most 3. For fourth powers r < 1.78e12,
            // so the third difference is below 1.2e15. For fifth
            // powers r < 6.31e12 and both the third and fourth
            // differences are below 1e32. The intermediate sums
            // used in Carry are less than 2e16, well within Int64.
            if (p==3)
            {
                x.Three(a); a.Two(b); b.a+=c.a;
            }
            else if (p==4)
            {
                x.Four(a); a.Three(b); b.Two(c); c.a+=d.a;
            }
            else
            {
                x.Four(a); a.Four(b); b.Three(c); c.Two(d); d.Two(e);
            }
        }
        if (x.Read()!=BigInteger.Pow(r,p)) throw new Exception("last power");
        Console.WriteLine($"First root {low}, stop before {high}, step {step}");
        s.Print();
        if (f!=g) t.Print();
    }
}
