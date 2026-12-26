/*
Checking the narrow cases of Michael Keller's Nebula Problem
Submitted by Manas Agarwal. I used OpenAI Codex to work out the
argument, write this program and check the result.

C# 12 and .NET 8 or later. No input data or extra packages.
PowerShell 7.4 or later, from the directory containing the listing:

Add-Type -TypeDefinition (Get-Content -Raw nebula-check.cs) -CompilerOptions '/optimize'
[MirrorStrip]::new().Check(4)
[MirrorStrip]::new().Check(5)

Or use this file as a .cs file in a console project and call
new MirrorStrip().Check(5); in Program.cs, in a release build.
Use a fresh instance for each run. The program prints whether it
found a tiling with the given width and exactly 35 different pairs.
*/
using System;
using System.Linq;
using System.Numerics;
using System.Collections.Generic;

public sealed class MirrorStrip
{
    const int Size = 35;
    const ulong Full = (1UL << Size) - 1;
    int width;

    // A slash begins a new row.
    readonly string[] shapes = {
        "I ######", "L #/#/#/#/##", "y .#/##/.#/.#/.#", "n #/##/.#/.#/.#",
        "V #/#/#/###", "Y .#/.#/##/.#/.#", "P ##/##/#/#", "N #/#/##/.#/.#",
        "W #/#/##/.##", "t ####/.#/.#", "f .###/##/.#", "z ##/.#/.###",
        "C ##/#/##/#", "p #/##/##/#", "D .#/##/##/#", "M #/##/###",
        "G ##/#/##/.#", "S .##/.#/##/#", "w #/##/.##/.#", "m ##/.##/..##",
        "B #/###/##", "H #/###/#.#", "J ..#/###/.#/.#", "Q ##/##/.##",
        "T ###/.#/.#/.#", "F .##/##/.#/.#", "R .##/.#/##/.#", "Z ##/.#/.#/.##",
        "u #/#.#/###", "U #..#/####", "O ##/##/##", "x .#/###/##",
        "A .#./###/#.#", "K .#/.##/##/.#", "X .#/###/.#/.#"
    };
    readonly record struct Cell(int x, int y);
    readonly record struct Pair(int type, ulong cells);
    readonly record struct Edge(int type, int next);

    // The two copies must be related by an orientation-reversing
    // isometry. Try the eight orientations for the first and the
    // four reflected orientations relative to it for the second.
    static Cell Move(Cell p, int t)
    {
        int x = p.x, y = p.y;
        if (t >= 4) x = -x;
        for (int i = 0; i < t % 4; ++i) (x, y) = (-y, x);
        return new Cell(x, y);
    }

    List<Pair>[] Catalogue()
    {
        var options = Enumerable.Range(0, width).Select(i => new List<Pair>()).ToArray();
        for (int t = 0; t < Size; t++)
        {
            var rows = shapes[t].Substring(2).Split('/');
            var raw = (from y in Enumerable.Range(0, rows.Length)
                       from x in Enumerable.Range(0, rows[y].Length)
                       where rows[y][x] == '#' select new Cell(x, y)).ToArray();
            if (raw.Length != 6) throw new Exception(shapes[t]);
            var seen = new HashSet<ulong>();
            for (int i = 0; i < 8; ++i)
            {
                var a = raw.Select(p => Move(p, i)).ToArray();
                for (int j = 4; j < 8; ++j)
                {
                    var b = a.Select(p => Move(p, j)).ToArray();
                    // The offsets must put at least one cell of b
                    // one unit from a cell of a.
                    for (int dx = -11; dx <= 11; ++dx)
                    for (int dy = -11; dy <= 11; ++dy)
                    {
                        int distance = 100;
                        foreach (var p in a)
                        foreach (var q in b)
                        {
                            int d = Math.Abs(q.x + dx - p.x) + Math.Abs(q.y + dy - p.y);
                            if (d < distance) distance = d;
                        }
                        if (distance != 1) continue;
                        var u = a.Concat(b.Select(q => new Cell(q.x + dx, q.y + dy))).ToArray();
                        int left = u.Min(p => p.x);
                        int top = u.Min(p => p.y);
                        int span = u.Max(p => p.x) - left + 1;
                        for (int start = 0; start + span <= width; start++)
                        {
                            ulong mask = 0;
                            foreach (var p in u)
                                mask |= 1UL << ((p.y - top) * width + p.x - left + start);
                            if (!seen.Add(mask)) continue;
                            int x = BitOperations.TrailingZeroCount(mask);
                            options[x].Add(new Pair(t, mask));
                        }
                    }
                }
            }
        }
        Console.WriteLine("Possible pair placements at the top row: " + options.Sum(L => L.Count));
        return options;
    }

    int n;
    Edge[][] next, prev;
    ulong canvas, rim, first, last;
    bool Fits(ulong used)
    {
        // All free cells in the last row can reach the unoccupied
        // strip below. Other regions must have area divisible by 12.
        if (used == 0) return true;
        ulong free = canvas ^ used;
        while (free != 0)
        {
            ulong part = free & (~free + 1);
            for (;;)
            {
                ulong more = (part << width) | (part >> width)
                    | ((part & ~first) >> 1) | ((part & ~last) << 1);
                more &= free & ~part;
                if (more == 0) break;
                part |= more;
            }
            if ((part & rim) == 0 && BitOperations.PopCount(part) % 12 != 0) return false;
            free ^= part;
        }
        return true;
    }
    void Profiles()
    {
        var options = Catalogue();
        var entries = new List<ulong> { 0 };
        var number = new Dictionary<ulong, int> { [0] = 0 };
        var distance = new List<int> { 0 };
        var edges = new List<List<Edge>>();
        ulong row = (1UL << width) - 1;
        canvas = (1UL << (12 * width)) - 1;
        rim = row << (11 * width);
        first = canvas / row;
        last = first << (width - 1);
        // Read across the first unfinished row, always covering
        // its first blank. A pair has at most 12 rows. All occupied
        // cells above the discarded full rows fit in one word.
        for (int i = 0; i < entries.Count; ++i)
        {
            var list = new List<Edge>();
            edges.Add(list);
            if (distance[i] == Size) continue;
            ulong s = entries[i];
            int column = BitOperations.TrailingZeroCount(~s);
            foreach (var a in options[column])
            {
                if ((s & a.cells) != 0) continue;
                ulong u = s | a.cells;
                while ((u & row) == row) u >>= width;
                if (!number.TryGetValue(u, out int v))
                {
                    if (!Fits(u)) continue;
                    v = entries.Count;
                    number.Add(u, v);
                    entries.Add(u);
                    distance.Add(distance[i] + 1);
                }
                list.Add(new Edge(a.type, v));
            }
        }

        // A path back to the empty profile is necessary. Compute
        // the minimum number of steps, allowing repeated letters.
        var away = Enumerable.Repeat(Size + 1, entries.Count).ToArray();
        away[0] = 0;
        for (int depth = 1; depth <= Size; ++depth)
        {
            int count = 0;
            for (int i = 1; i < away.Length; ++i)
            {
                if (away[i] <= Size) continue;
                foreach (var e in edges[i])
                    if (away[e.next] < depth) { away[i] = depth; ++count; break; }
            }
            if (count == 0) break;
        }
        int[] keep = new int[away.Length];
        for (int i = 0; i < keep.Length; ++i)
            keep[i] = distance[i] + away[i] <= Size ? n++ : -1;
        var a1 = Enumerable.Range(0, n).Select(j => new List<Edge>()).ToArray();
        var a2 = Enumerable.Range(0, n).Select(j => new List<Edge>()).ToArray();
        for (int i = 0; i < keep.Length; ++i)
        {
            int j = keep[i];
            if (j < 0) continue;
            foreach (var e in edges[i])
            {
                int k = keep[e.next];
                if (k < 0) continue;
                a1[j].Add(new Edge(e.type, k));
                a2[k].Add(new Edge(e.type, j));
            }
        }
        next = a1.Select(x => x.ToArray()).ToArray();
        prev = a2.Select(x => x.ToArray()).ToArray();
        Console.WriteLine($"Profiles: {entries.Count}, kept: {n}, moves: {next.Sum(x => x.Length)}");
    }

    // These integer weights affect the amount of work only.
    // They give pieces that are hard to fit more weight.
    readonly int[] weight = {
        -322,-249,-262,36,-363,-235,-330,131,-1,-196,60,134,-183,-262,17,-162,
        91,101,-14,283,-141,-9,225,-145,252,243,380,410,-189,6,-287,80,162,345,395
    };
    const int Absent = 1000000;
    int[][] cut;
    void ChooseCut()
    {
        // P[k][i] is a sum of positive weights for k-step paths
        // from 0 to i. The two rows R and S similarly count suffixes.
        // Every path contributes the product of its letter factors.
        // Bounds on a nonzero sum are exp(-128) and
        // (6981 exp(4.10))^35. Zero means unreachable.
        double[] factor = weight.Select(v => Math.Exp(v / 100.0)).ToArray();
        var P = new double[Size + 1][];
        cut = new int[Size + 1][];
        P[0] = new double[n];
        P[0][0] = 1;
        for (int k = 0; k < Size; ++k)
        {
            P[k+1] = new double[n];
            for (int i = 0; i < n; ++i)
            {
                double p = P[k][i];
                if (p == 0) continue;
                foreach (var e in next[i])
                    P[k+1][e.next] += p * factor[e.type];
            }
        }
        var R = new double[n];
        var S = new double[n];
        R[0] = 1;
        int total = weight.Sum();
        for (int k = Size; k >= 0; --k)
        {
            cut[k] = new int[n];
            for (int i = 0; i < n; ++i)
            {
                if (P[k][i] == 0 || R[i] == 0)
                {
                    cut[k][i] = Absent;
                    continue;
                }
                // Use the log ratio as a first guess at a balanced cut.
                int b = (int)Math.Round(50 * (Math.Log(P[k][i]) - Math.Log(R[i])) + total / 2.0);
                if (k < Size)
                    foreach (var e in next[i])
                        if (cut[k+1][e.next] != Absent)
                            b = Math.Min(b, cut[k+1][e.next] - weight[e.type]);
                cut[k][i] = b;
            }
            if (k == 0) break;
            for (int i = 0; i < n; ++i)
            {
                double s = 0;
                foreach (var e in next[i]) s += factor[e.type] * R[e.next];
                S[i] = s;
            }
            (R, S) = (S, R);
        }
        // Verify every inequality in integers. A partial path is on
        // the left if its sum of weights is at least its cut value.
        // Each complete path using all letters crosses just once.
        if (cut[0][0] > 0 || cut[Size][0] <= total || cut[Size][0] == Absent)
            throw new Exception("Check endpoints");
        for (int k = 0; k < Size; ++k)
        for (int i = 0; i < n; ++i)
        {
            if (cut[k][i] == Absent) continue;
            foreach (var e in next[i])
                if (cut[k+1][e.next] != Absent &&
                    cut[k+1][e.next] < cut[k][i] + weight[e.type])
                    throw new Exception("Check transition");
        }
    }

    readonly HashSet<ulong> boundary = new();
    long prefixes, suffixes;
    static ulong Key(int i, ulong mask) => ((ulong)i << Size) | mask;

    void FromLeft(int k, int i, ulong used, int sum)
    {
        prefixes++;
        bool save = false;
        foreach (var e in next[i])
        {
            ulong bit = 1UL << e.type;
            if ((used & bit) != 0) continue;
            int b = cut[k+1][e.next];
            if (b == Absent) continue;
            int s = sum + weight[e.type];
            if (s >= b) FromLeft(k + 1, e.next, used | bit, s);
            else save = true;
        }
        // Store the state just before a crossing step, once.
        if (save) boundary.Add(Key(i, used));
    }

    bool FromRight(int k, int i, ulong used, int sum)
    {
        suffixes++;
        foreach (var e in prev[i])
        {
            ulong bit = 1UL << e.type;
            if ((used & bit) != 0) continue;
            int b = cut[k-1][e.next];
            if (b == Absent) continue;
            int s = sum - weight[e.type];
            if (s < b)
            {
                if (FromRight(k - 1, e.next, used | bit, s)) return true;
            }
            else
            {
                // The edge belongs to the suffix. Its complement
                // must be a prefix ending at precisely this profile.
                ulong missing = Full ^ (used | bit);
                if (boundary.Contains(Key(e.next, missing))) return true;
            }
        }
        return false;
    }

    public void Check(int w)
    {
        if (w != 4 && w != 5) throw new ArgumentException();
        width = w;
        Profiles();
        var available = new bool[Size];
        foreach (var list in next)
            foreach (var e in list)
                available[e.type] = true;
        var missing = new string(Enumerable.Range(0, Size)
            .Where(i => !available[i]).Select(i => shapes[i][0]).ToArray());
        if (missing.Length > 0)
        {
            Console.WriteLine("No tiling. Missing letters: " + missing);
            return;
        }
        ChooseCut();
        FromLeft(0, 0, 0, 0);
        bool answer = FromRight(Size, 0, 0, weight.Sum());
        Console.WriteLine($"Prefixes: {prefixes}. Distinct keys: {boundary.Count}.");
        Console.WriteLine($"Suffixes: {suffixes}. Tiling found: {answer}.");
    }
}
