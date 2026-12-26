/*
Quarter-turn knight circuits
Submitted by Manas Agarwal. I used OpenAI Codex to develop and check the
method and to find the paths in the accompanying Python file.

C# 12, .NET 8 or later. In PowerShell 7.4 or later, in this file's folder:

Add-Type -TypeDefinition (Get-Content -Raw .\knight-counts.cs) -CompilerOptions '/optimize'
3..16 | ForEach-Object { [QuarterTurns]::Show($_) }
[QuarterTurns]::Show(17,184,11200000,$true)

Alternatively, save this file with a .cs extension in a new console project.
Call QuarterTurns.Show(14); or QuarterTurns.Show(17,184,11200000,true);
in Program.cs, using a release build.

The columns give the side length, the maximum number of moves and the
number of longest circuits on a fixed board. A circuit is its set of
undirected edges. An example with additional symmetry is included if it
has quarter-turn symmetry. A zero count means no circuit exists.
Peak gives the largest number of states present in one table.
The optional arguments are a lower bound in moves, a state limit, and
a flag to show progress. For side 17 a 184-move example is already
known (G. P. Jelliss). A positive count also verifies the bound.
The largest sizes can need several GB. If the limit is exceeded, this
listing stops with an error and makes no claim about the result.
*/

using System;
using System.Collections.Generic;
using System.Numerics;
using System.Linq;
using System.Runtime.InteropServices;

public class QuarterTurns{
    // Each active vertex is encoded by one byte. Zero means that no
    // path ends here. Otherwise store 2*(partner+1) plus the turn parity.
    // The checked span permits cyclic indexing in 32 bytes.
    struct Ends: IEquatable<Ends>{
        public UInt128 low,high;
        public int Get(int k)=>(int)(((k&16)==0?low:high)>>((k&15)<<3))&255;
        public void Set(int k,int d){
            int shift=(k&15)<<3;
            UInt128 keep=~((UInt128)255<<shift),u=(UInt128)d<<shift;
            if((k&16)==0)low=(low&keep)|u;
            else high=(high&keep)|u;
        }
        public bool Empty=> (low|high)==0;
        public bool Equals(Ends b)=>low==b.low&&high==b.high;
    }
    // A fully used vertex is interchangeable with an unused, isolated
    // vertex once all its remaining incident edges have been forbidden.
    struct State : IEquatable<State>{
        public Ends ends;
        public UInt128 ban;
        public override int GetHashCode()=>HashCode.Combine((ulong)ban,(ulong)(ban>>64),(ulong)ends.low,(ulong)(ends.low>>64),(ulong)ends.high,(ulong)(ends.high>>64));
        public bool Equals(State b)=>ban==b.ban&&ends.Equals(b.ends);
    }
    // Prefixes with the same connections and forbidden moves have the
    // same possible continuations. Keep only the best length, adding counts
    // on ties. A count overflow throws instead of giving a wrapped answer.
    struct Data {
        public ulong ways;
        public int best;
        public void Merge(Data d){
            if(d.best>best)this=d;
            else if(d.best==best)ways=checked(ways+d.ways);
        }
    }
    struct Option{
        public int x,y,vol,e1;
        public UInt128 bits,block;
    }
    // Use each orbit's lexicographically first square. Working in this
    // order, from the outer diagonals inward, keeps the cut fairly short.
    readonly record struct Square(int x,int y);
    readonly record struct Segment(Square p,Square q);
    Square Turn(Square p) => new Square(n-1-p.y,p.x);
    IEnumerable<Square> Orbit(Square p) {
        for(int j=0;j<4;j++){yield return p;p=Turn(p);}
    }
    Square Representative(Square p) => Orbit(p).MinBy(s=>(s.x,s.y));
    (int,int,int,int) RankOf(Square p) {
        int x=Math.Abs(2*p.x+1-n),y=Math.Abs(2*p.y+1-n);
        return (-x-y,-Math.Max(x,y),p.x,p.y);
    }
    static int Side(Segment e,Square s) =>
        (e.q.x-e.p.x)*(s.y-e.p.y)-(e.q.y-e.p.y)*(s.x-e.p.x);
    static bool Cross(Segment f,Segment g) =>
        Side(f,g.p)*Side(f,g.q)<0 && Side(g,f.p)*Side(g,f.q)<0;

    readonly int n,N,M;
    readonly int[] U,V,par,start;
    readonly int[][] blocks;
    readonly List<int>[] at;
    Data record;
    Dictionary<State,Data> from=new(),to=new();

    public QuarterTurns(int size) {
        n=size;
        if(n<3||n>21)throw new ArgumentException("This implementation is for sides 3 through 21.");
        var reps=(from x in Enumerable.Range(0,n) from y in Enumerable.Range(0,n)
                  let p=new Square(x,y)
                  where p!=Turn(p) && p==Representative(p)
                  orderby RankOf(p) select p).ToArray();
        N=reps.Length;
        var labels=new Dictionary<Square,(int group,int turn)>();
        for(int a=0;a<N;a++){
            int t=0;
            foreach(var p in Orbit(reps[a]))labels[p]=(a,t++);
        }
        var edges=new List<(int a,int b,int turn,Segment[] copies)>();
        for(int a=0;a<N;a++){
            Square p=reps[a];
            for(int dx=-2;dx<=2;dx++)for(int dy=-2;dy<=2;dy++){
                if(dx*dx+dy*dy!=5)continue;
                Square q=new Square(p.x+dx,p.y+dy);
                if(!labels.TryGetValue(q,out var t)||t.group<a)continue;
                var copies=Orbit(p).Zip(Orbit(q),(u,v)=>new Segment(u,v)).ToArray();
                if(copies.Any(e=>Cross(copies[0],e)))continue;
                if(t.group==a){
                    // A loop can only form a four-move circuit on its own.
                    // Its two directions give turns 1 and 3. Count it once.
                    if(t.turn==1)record.Merge(new Data{ways=1,best=1});
                }else edges.Add((a,t.group,t.turn&1,copies));
            }
        }
        M=edges.Count;
        U=new int[M];V=new int[M];par=new int[M];blocks=new int[M][];
        start=Enumerable.Repeat(M,N+1).ToArray();
        at=Enumerable.Range(0,N).Select(j=>new List<int>()).ToArray();
        for(int e=0;e<M;e++){
            var q=edges[e];
            U[e]=q.a;V[e]=q.b;par[e]=q.turn;
            blocks[e]=Enumerable.Range(0,M).Where(j=>
                edges[j].copies.Any(s=>Cross(q.copies[0],s))).ToArray();
            at[q.a].Add(e);at[q.b].Add(e);
            start[q.a]=Math.Min(e,start[q.a]);
            if(q.b-q.a>31)throw new ArgumentException("vertex span");
        }
        for(int x=N-1;x>=0;x--)start[x]=Math.Min(start[x],start[x+1]);
    }

    int i,j0,j1,shift,scan;
    UInt128[] masks;
    UInt128[] inhibit;
    bool[] safe;
    int high;

    Option[] single,pairs;
    UInt128 Bit(int e){
        if(e<j0||e-j0>=128)throw new ArgumentException("span2");
        return (UInt128)1<<(e-j0);
    }
    // Edges are numbered by their earlier endpoint. The bits of a
    // forbidden set are relative to the first edge at the current vertex.
    // Only vertices whose remaining incident edges fit in the current
    // window take part in the look-ahead rules.
    void Prepare(){
        j0=start[i];j1=start[i+1];shift=j1-j0;
        masks=new UInt128[N];inhibit=new UInt128[M];
        scan=N;
        for(int v=i+1;v<N;v++){
            if(at[v].Any(u=>u>=j0+128)){scan=Math.Min(v,scan);continue;}
            foreach(int e in at[v])if(e>=j1)masks[v]|=Bit(e);
        }
        high=Math.Min(scan,i+32);
        safe=new bool[M];
        for(int e=j1;e<Math.Min(M,j0+128);e++){
            safe[e]=V[e]<high;
            foreach(int p in blocks[e])if(p>=j1){
                if(p<j0+128)inhibit[e]|=Bit(p);
                else safe[e]=false;
            }
        }
        var a=new List<Option>();var b=new List<Option>();
        for(int e=j0;e<j1;e++){
            if(V[e]>=scan)throw new ArgumentException("span3");
            foreach(int k in blocks[e])if(k>=j1)inhibit[e]|=Bit(k);
            var x=new Option{x=i,y=V[e],vol=par[e],e1=-1,bits=Bit(e),block=inhibit[e]};
            foreach(var y in a)if(!blocks[e].Contains(j0+Zeros(y.bits))){
                b.Add(new Option{x=y.y,y=x.y,vol=x.vol^y.vol,e1=e,bits=x.bits|y.bits,block=x.block|y.block});
            }
            a.Add(x);
        }
        single=a.ToArray();pairs=b.ToArray();
    }
    static int Zeros(UInt128 bits)=> (ulong)bits!=0?BitOperations.TrailingZeroCount((ulong)bits):64+BitOperations.TrailingZeroCount((ulong)(bits>>64));
    static bool Single(UInt128 bits)=>(bits&(bits-1))==0;
    // Force an unused vertex to be skipped when it has fewer than two
    // free incident edges, and reject isolated open endpoints.
    // Add the only extension of an endpoint. If the new edge closes
    // a path, accept it only if it has odd turn parity and no other paths
    // remain open. A circuit cannot be extended.
    bool Force(ref State a,ref Data d,int e){
        int x=U[e],y=V[e],p=a.ends.Get(x),q=a.ends.Get(y),t=par[e];
        a.ban|=inhibit[e]|Bit(e);
        d.best++;
        if((p>>1)==y+1){
            if((t^(p&1))==0)return false;
            a.ends.Set(x,0);a.ends.Set(y,0);
            if(a.ends.Empty)record.Merge(d);
            return false;
        }
        if(p!=0){
            a.ban|=masks[x];a.ends.Set(x,0);x=(p>>1)-1;t^=p&1;
        }
        if(q!=0){
            a.ban|=masks[y];a.ends.Set(y,0);y=(q>>1)-1;t^=q&1;
        }
        a.ends.Set(x,2*(y+1)+t);a.ends.Set(y,2*(x+1)+t);
        return true;
    }
    bool Viable(ref State a,ref Data d){
        // Keep the closure loop independent of the iteration order of the states.
        UInt128 before;
        do{
            before=a.ban;
            for(int k=i+1;k<high;k++){
                var avail=masks[k]&~a.ban;
                int z=a.ends.Get(k);
                if(z==0){
                    if(avail!=0&&Single(avail))a.ban|=avail;
                    continue;
                }
                if(avail==0)return false;
                if(Single(avail)){
                    int e=j0+Zeros(avail);
                    if(safe[e]){if(!Force(ref a,ref d,e))return false;}
                    else a.ban|=inhibit[e];
                    continue;
                }
                int buddy=(z>>1)-1;
                UInt128 common=UInt128.MaxValue;
                var w=avail;
                while(w!=0){
                    int e=j0+Zeros(w);w&=w-1;
                    int h=U[e]+V[e]-k;
                    if(h==buddy){
                        bool deny=(par[e]^(z&1))==0;
                        if(!deny){
                            var o=a.ends;o.Set(k,0);o.Set(h,0);deny=!o.Empty;
                        }
                        if(deny){a.ban|=Bit(e);continue;}
                    }
                    var forbid=inhibit[e];
                    if(h<high&&a.ends.Get(h)!=0)forbid|=masks[h]&~Bit(e);
                    common&=forbid;
                    if(common==0)break;
                }
                if(common==UInt128.MaxValue)return false;
                a.ban|=common;
            }
        }while(a.ban!=before);

        return true;
    }
    void Add(State s,Data d){
        if(!Viable(ref s,ref d))return;
        if(Rank(s,d)<target)return;
        s.ban>>=shift;
        ref Data place=ref CollectionsMarshal.GetValueRefOrAddDefault(to,s,out bool existed);
        if(!existed)place=d;
        else place.Merge(d);
    }
    // Join the other ends of two paths. If there are no incoming
    // edges at i, a choice is a pair of edges meeting at i. With one
    // incoming edge, a choice is just one more edge.
    void Link(State s,Data d,Option e){
        if((s.ban&e.bits)!=0)return;
        int x=e.x,y=e.y,t=e.vol;
        int a=s.ends.Get(x),b=s.ends.Get(y);
        if(x==y&&a!=0)return;
        s.ban|=e.block;
        d.best++;
        if(e.e1>=0)d.best++;
        if(x==y||((a>>1)==y+1)){
            if((t^(a&1))==0)return;
            s.ends.Set(x,0);s.ends.Set(y,0);
            if(s.ends.Empty)record.Merge(d);
            return;
        }
        if(a!=0){
            s.ban|=masks[x];
            s.ends.Set(x,0);
            x=(a>>1)-1;t^=a&1;
        }
        if(b!=0){
            s.ban|=masks[y];
            s.ends.Set(y,0);
            y=(b>>1)-1;t^=b&1;
        }
        s.ends.Set(x,2*(y+1)+t);s.ends.Set(y,2*(x+1)+t);
        Add(s,d);
    }
    int target;
    // Each unprocessed vertex can contribute at most two new ends,
    // or one if it is already an endpoint. A vertex with no free edges
    // contributes none. The sum divided by two bounds additional moves.
    int Rank(State s,Data d){
        int z=2*(d.best+N-i-1);
        for(int k=i+1;k<high;k++){
            if(s.ends.Get(k)!=0)z--;
            else if((masks[k]&~s.ban)==0)z-=2;
        }
        return z>>1;
    }
    public string Count(int lowerBound=0,int maxStates=6000000,bool trace=false) {
        // The lower bound is in moves on the original board. Discard
        // states only if even using all remaining capacity falls short.
        target=(lowerBound+3)/4;
        from[default]=new Data{ways=1};
        int peak=0;
        for(i=0;i<N;i++){
            Prepare();
            to.Clear();
            foreach(var row in from){
                var s=row.Key;
                if(s.ends.Get(i)==0){
                    Add(s,row.Value);
                    foreach(var pair in pairs)Link(s,row.Value,pair);
                }else{
                    foreach(var edge in single)Link(s,row.Value,edge);
                }
                if(to.Count>maxStates)
                    throw new InvalidOperationException($"State limit at side {n}, step {i}. No conclusion.");
            }
            (from,to)=(to,from);
            peak=Math.Max(peak,from.Count);
            if(trace)Console.WriteLine($"{n} {i} {from.Count} {record.best*4} {record.ways}");
        }
        if(record.best<target)return $"{n}  none at or above {lowerBound} moves  peak {peak}";
        return $"{n}  maximum {4*record.best}  tours {record.ways}  peak {peak}";
    }
    public static void Show(int n,int lower=0,int cap=6000000,bool trace=false){
        Console.WriteLine(new QuarterTurns(n).Count(lower,cap,trace));
    }
}
