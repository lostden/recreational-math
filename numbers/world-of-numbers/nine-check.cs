/*
Least multipliers for WON plate 96
Submitted by Manas Agarwal. I used OpenAI Codex to devise the search
and to write and run the two checks.

C# 12 and .NET 8 or later. Use a Release build.
From PowerShell 7.4 or later, in a writable directory:

Add-Type -TypeDefinition (Get-Content -Raw nine-check.cs) -CompilerOptions '/optimize'
[Nine]::new().Table("regular.csv", 1, 9, 26)

The second and third arguments select the range of initial digits, inclusive.
The final argument is the maximum palindrome length. The table will replace
an existing file of the same name. No internet access or inputs are needed.
With these settings 412 rows have a zero multiplier. The Python file
checks them separately. Pass regular.csv to it with the --build option.
*/
using System;
using System.Collections.Generic;
using System.Numerics;
using System.IO;
using System.Diagnostics;
public sealed class Nine
{
    readonly int[] power = new int[36], places = new int[18];
    readonly int[] prefix = new int[100000], suffix = new int[100000];
    int[] inner = Array.Empty<int>(), bucket = Array.Empty<int>(), next = Array.Empty<int>();
    int m;
    int Add(int a, int b)
    {
        int t = a+b;
        return t >= m ? t-m : t;
    }
    static int Size(int digits)
    {
        int a = 1;
        while (digits-- > 0) a *= 10;
        return a;
    }
    // At end, a[k] is the residue contributed by the digits of k
    // at the indicated places in the half-palindrome. Zeroes allowed.
    int Fill(int[] a, int start, int end)
    {
        a[0] = 0;
        int n = 1;
        for (int i=end-1; i>=start; i--)
        {
            int step = places[i];
            for (int j=n; j<10*n; j++) a[j] = Add(a[j-n], step);
            n *= 10;
        }
        return n;
    }
    static int Group(int r, int capacity)
        => (int)((ulong)unchecked((uint)r*2654435769u)*(uint)capacity>>32);
    long FirstHalf(int length)
    {
        int h = (length+1)/2, j = h/2, w = h-j;
        for (int i=0; i<h; i++)
        {
            int z = length-1-i;
            places[i] = z==i ? power[i] : Add(power[i], power[z]);
        }
        int cap = Size(j);
        int size = 2*cap;
        if (inner.Length < cap)
        {
            inner = new int[cap];
            next = new int[cap];
            bucket = new int[size];
        }
        Array.Clear(bucket,0,size);
        Fill(inner,w,h);
        for (int k=cap-1; k>=0; k--)
        {
            int t = Group(inner[k],size);
            next[k] = bucket[t];
            bucket[t] = k+1;
        }
        int lead = (w+1)/2;
        int a = Fill(prefix,0,lead);
        int b = Fill(suffix,lead,w);
        for (int i=a/10; i<a; i++)
        {
            int t = m-prefix[i];
            for (int s=0; s<b; s++)
            {
                int r = t-suffix[s];
                if (r<0) r+=m;
                if (r==m) r=0;
                int z = bucket[Group(r,size)];
                while (z!=0)
                {
                    int k = z-1;
                    if (inner[k]==r) return ((long)i*b+s)*cap+k;
                    z = next[k];
                }
            }
        }
        return -1;
    }
    public BigInteger Multiplier(int n, int first, int last)
    {
        if (n<=0 || n>1000000000 || last>32 || first<1) throw new ArgumentException();
        m=n;
        power[0]=1%m;
        for (int i=1;i<last;i++) power[i]=(int)(10L*power[i-1]%m);
        for (int l=first;l<=last;l++)
        {
            long h=FirstHalf(l);
            if (h<0) continue;
            BigInteger p=h;
            if (l%2==1) h/=10;
            for (int i=0;i<l/2;i++,h/=10) p=p*10+h%10;
            if (p%n!=0) throw new InvalidOperationException("remainder");
            return p/n;
        }
        return 0;
    }
    static IEnumerable<int> Permutations(int low, int high, int used=0, int n=0)
    {
        if (used==1022) { yield return n; yield break; }
        for (int d=low;d<=high;d++)
        {
            if ((used & (1<<d)) != 0) continue;
            foreach (int x in Permutations(1,9,used|(1<<d),10*n+d)) yield return x;
        }
    }
    public void Table(string path, int first, int last, int bound)
    {
        using var file = new StreamWriter(path);
        using var report = new StreamWriter(path+".log"){AutoFlush=true};
        var watch = Stopwatch.StartNew();
        BigInteger least=long.MaxValue, biggest=0;
        int a=0,b=0,missing=0,c=0;
        file.WriteLine("number,multiplier");
        foreach (int x in Permutations(first,last))
        {
            bool special = x%8991==0 || x%899991==0 || x==715698423;
            BigInteger y=special ? 0 : Multiplier(x,9,bound);
            file.WriteLine($"{x},{y}");
            if (y==0) missing++;
            else
            {
                if (y<least) {least=y;a=x;}
                if (y>biggest) {biggest=y;b=x;}
            }
            if (++c%5040==0 || c==200) {
                file.Flush();
                report.WriteLine($"{c} {a} {least} {b} {biggest} unresolved {missing} seconds {watch.Elapsed.TotalSeconds:f2}");
            }
        }
        Console.WriteLine($"Rows {c}. Minimum {least} at {a}. Largest verified {biggest} at {b}. Unresolved {missing}.");
    }
}
