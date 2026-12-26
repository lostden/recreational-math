/*
Squares with equally frequent digits
By Manas Agarwal. OpenAI Codex helped with the method,
wrote the programs and ran the checks.

C# 12 and .NET 8 or later. No input data or libraries needed.
For PowerShell 7.4+, run these commands in the directory with the listing.

Add-Type -TypeDefinition (Get-Content -Raw SquareCount.cs) -CompilerOptions '/optimize'
[SquareCount]::Triples(6)
[SquareCount]::Triples(7)
[SquareCount]::Triples(8)
[SquareCount]::Fives()

For a console project, save with the .cs extension and use, for example,
SquareCount.Triples(7); in Program.cs. Use a Release build.
The 24-digit count is the slowest. The searches run on a single thread.
*/
using System;
using System.Numerics;
using System.Collections.Generic;
using System.Diagnostics;

public static class SquareCount
{
    // Ten independent fields of five bits. At most 25 digits are counted.
    const ulong Ones = ((1UL << 50) - 1) / 31;
    static ulong Digit(int x) => 1UL << (5 * x);
    static ulong Pack(int value, int length)
    {
        ulong result = 0;
        for (int i = 0; i < length; i++, value /= 10) result += Digit(value % 10);
        return result;
    }
    static ulong[] MakeTable(int size, int length)
    {
        ulong[] table = new ulong[size];
        for (int i = 0; i < size; i++) table[i] = Pack(i, length);
        return table;
    }
    sealed class Statistics
    {
        public long count, least = long.MaxValue, greatest;
        public Int128 sum;
        public long check;
        public void Hit(long r)
        {
            count++;
            least = Math.Min(least, r);
            greatest = Math.Max(greatest, r);
            sum += r;
            check ^= r;
        }
        public void Print(string caseName)
        {
            Console.WriteLine($"{caseName}  count {count}, roots {least} to {greatest}, sum {sum}, xor {check}");
        }
    }

    static long CeilingRoot(Int128 n)
    {
        long r = (long)Math.Sqrt((double)n);
        while ((Int128)r * r < n) r++;
        while ((Int128)(r-1) * (r-1) >= n) r--;
        return r;
    }

    // The digit sum is divisible by 3, so only multiples of 3 are needed.
    public static void Triples(int distinct)
    {
        if (distinct < 6 || distinct > 8) throw new ArgumentOutOfRangeException();
        int length = 3 * distinct;
        Int128 limit = 1;
        for (int i = 0; i < length; i++) limit *= 10;
        long lo = CeilingRoot(limit/10), hi = CeilingRoot(limit);
        lo += (3 - lo % 3) % 3;
        var s = new Statistics();
        var table = MakeTable(10000, 4);
        const long radix = 10000000000000000;
        Int128 square = (Int128)lo * lo;
        long rest = (long)(square % radix);
        int top = (int)(square / radix);
        ulong header = Pack(top, length - 16);
        for (long r = lo; r < hi; r += 3)
        {
            // Four fixed-width groups of four digits, leading zeroes included.
            long t = rest / 100000000;
            long u = rest - t * 100000000;
            ulong hist = header + table[u % 10000] + table[u / 10000]
                                + table[t % 10000] + table[t / 10000];
            // Legal counts are 00000 and 00011 only.
            if ((hist & (28 * Ones)) == 0 && ((hist ^ (hist >> 1)) & Ones) == 0)
                s.Hit(r);
            rest += 6 * r + 9;
            if (rest >= radix)
            {
                rest -= radix;
                header = Pack(++top, length - 16);
            }
        }
        s.Print($"P2({distinct}.3)");
    }

    // Nine leading digits, nine middle digits, seven trailing digits.
    // The last seven depend only on r modulo ten million.
    const int Mod = 10000000;
    const long Scale = 10000000000000000;
    static int[] masks = new int[10000];
    static int Mask(int n, int length)
    {
        int result = 0;
        for (int j = 0; j < length; j++, n /= 10) result |= 1 << (n % 10);
        return result;
    }

    sealed class FiveSet
    {
        readonly int[] allowed = new int[5];
        readonly int[] index = new int[Mod / 100];
        readonly List<(int residue, ulong count)> endings = new();
        readonly Statistics stats;
        readonly ulong[] table;
        public FiveSet(int mask, ulong[] table, Statistics stats)
        {
            this.stats = stats;
            this.table = table;
            int k = 0;
            ulong full = 0;
            for (int i = 0; i < 10; i++)
            {
                if ((mask & (1 << i)) == 0) continue;
                allowed[k++] = i;
                full += Digit(i) * 5;
            }
            for (int r = 0; r < Mod; r++)
            {
                if (r % 100 == 0) index[r / 100] = endings.Count;
                int trail = (int)((long)r * r % Mod);
                if ((masks[trail % 10000] & ~mask) != 0) continue;
                if ((masks3[trail / 10000] & ~mask) == 0)
                    endings.Add((r, Pack(trail, 7)));
            }
            if (endings.Count != 0) Grow(0, 0, 0, full);
        }
        void Grow(int n, int prefix, ulong used, ulong target)
        {
            if (n == 9)
            {
                RunInterval(prefix, target - used);
                return;
            }
            foreach (int d in allowed)
            {
                if (d == 0 && n == 0) continue;
                if (((used >> (5*d)) & 31) >= 5) continue;
                Grow(n + 1, prefix*10 + d, used + Digit(d), target);
            }
        }
        void RunInterval(int prefix, ulong need)
        {
            Int128 lower = (Int128)prefix * Scale;
            long lo = CeilingRoot(lower), hi = CeilingRoot(lower + Scale);
            int pos = (int)(lo % Mod);
            long start = lo - pos;
            int j = index[pos/100];
            while (true)
            {
                if (j == endings.Count)
                {
                    start += Mod;
                    j = 0;
                }
                var (offset, right) = endings[j++];
                long r = start + offset;
                if (r >= hi) return;
                if (r < lo) continue;
                // The difference is in [0, 10^16); both products can be
                // reduced modulo 2^64 before subtracting.
                long tail = unchecked(r*r - (long)prefix*Scale);
                long mid = tail / Mod;
                ulong rest = right + table[mid % 10000] + table[(mid / 10000) % 10000] + Digit((int)(mid / 100000000));
                if (rest == need) stats.Hit(r);
            }
        }
    }
    static int[] masks3 = new int[1000];
    public static void Fives()
    {
        var stats = new Statistics();
        var table = MakeTable(10000, 4);
        for (int i=0; i<10000; i++) masks[i] = Mask(i, 4);
        for (int i=0; i<1000; i++) masks3[i] = Mask(i, 3);
        for (int mask = 0; mask < 1024; mask++)
        {
            if (BitOperations.PopCount((uint)mask) != 5) continue;
            int sum = 0;
            for (int d=0; d<10; d++) if ((mask & (1<<d)) != 0) sum += 5*d;
            if (sum%9 is 0 or 1 or 4 or 7) new FiveSet(mask, table, stats);
        }
        stats.Print("P2(5.5)");
    }
}
