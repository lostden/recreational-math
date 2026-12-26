/*
The layer problem for two or three hexominoes
Submitted by Manas Agarwal. I used OpenAI Codex to develop the
arguments, generate the searches and run the checks.

C# 12, .NET 8 or later. No input files are needed. Run in a writable
folder. Here are the commands for PowerShell 7.4 or later:

Add-Type -TypeDefinition (Get-Content -Raw .\layer-counts.cs) -CompilerOptions '/optimize'
[LayerCheck]::new().Run(12,7,'pair7')
[LayerCheck]::new().Run(12,8,'pair8')
[LayerCheck]::new().Run(18,10,'triple10')
[LayerCheck]::new().Run(18,11,'triple11')

With a console project, save this file with extension .cs and use,
for example, new LayerCheck().Run(18,10,"triple10"); in Program.cs.
Use a release build. The two large runs can take several minutes each.

Run writes a progress log and a list of successful figures to files named
after the third argument, with the extensions .log and .txt. Existing
files with those names will be overwritten. Start with a fresh instance
each time. The output on the console gives the area, target, number of
connected figures before any filters, number reaching the packing test,
number of successes after filtering and elapsed seconds.

The four expected counts before filtering are 505861 twice and 1540820542
twice. After keeping width <= height and filtering, the success counts are
8, 0, 20 and 0. The 8 and 20 still include turns and reflections. The
Python listing can reduce the two lists to one and three free figures.
Each line has the cells of the figure as x+40*y, followed by a slash and
one bit mask per layer. Take -17 <= x <= 17. The least significant bit
is the first member of this list in Michael Keller's notation:

ILynVYPNWtfzCpDMGSwmBHJQTFRZuUOxAKX

The 35 patterns below follow that order. The search grows every connected
figure from its first cell in reading order. From each partial figure the
unused candidates are scanned in order. A candidate passed over cannot be
chosen later on the same branch. New neighbours are appended when a cell
is chosen. This is the untried set method of D. H. Redelmeier.

The distance filter is only a necessary test. Each piece has at most five
steps from its first cell. Look at cells within four steps first, ignoring
any requirements farther away, then use all five steps. A stack of r layers
needs at least r distinct possible pieces at either extreme cell.

A layer is then its set of types. Pack chooses the first available type,
tries every compatible layer using it, and also tries omitting it entirely.
*/


using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Linq;
using System.IO;
using System.Numerics;

// An independent search by the outline of the whole figure.
public sealed class LayerCheck {
    const int row=40;
    static readonly int[] steps={1,-1,row,-row};
    int n,goal;
    int[] board=new int[1000],positions=new int[20],pool=new int[180];
    bool[] seen=new bool[1000];
    int[] near=new int[1000],reverse=new int[1000];
    uint[] code=new uint[1000];
    static readonly string[] shapes={
        "######","#/#/#/#/##","#/#/#/##/#","#/#/#/##/.#","#/#/#/###","#/#/##/#/#",
        "#/#/##/##","#/#/##/.#/.#","#/#/##/.##","#/#/###/#","#/#/###/.#","#/#/###/..#",
        "#/##/#/##","#/##/##/#","#/##/##/.#","#/##/###","#/##/.#/##","#/##/.#/.##",
        "#/##/.##/.#","#/##/.##/..#","#/###/##","#/###/#.#","#/###/.#/.#","#/###/.##",
        "#/####/#","#/####/.#","#/####/..#","#/####/...#","#/#.#/###","##/#/#/##",
        "##/##/##","##/###/.#","##/.##/##",".#/##/.##/.#",".#/###/.#/.#"
    };
    ulong[] filter=new ulong[1<<20];
    readonly record struct Tile(int[] offsets,uint required,ulong bit);
    Tile[] tiles;
    Dictionary<uint,ulong> kind=new();
    public LayerCheck(){
        int index=0;
        for(int r=1;r<=5;r++)for(int y=0;y<=r;y++)for(int x=-r;x<=r;x++){
            if(Math.Abs(x)+y!=r||x+row*y<=0)continue;
            int p=x+row*y;
            code[p]=1u<<index;
            if(r<=4)near[p]=1<<index;
            index++;
        }
        if(index!=30)throw new Exception("cell count");
        uint limit=(1u<<20)-1;
        var T=new List<Tile>();
        for(int i=0;i<35;i++){
            string[] pattern=shapes[i].Split('/');
            for(int t=0;t<8;t++){
                var coords=new List<int>();
                for(int y=0;y<pattern.Length;y++)for(int x=0;x<pattern[y].Length;x++)if(pattern[y][x]=='#'){
                    int a=(t&1)==0?x:y;
                    int b=(t&1)==0?y:x;
                    coords.Add(((t&2)==0?a:-a)+row*((t&4)==0?b:-b));
                }
                int root=coords.Min();
                var dots=coords.Select(q=>q-root).OrderBy(q=>q).ToArray();
                uint mask=0;
                foreach(int p in dots)mask|=code[p];
                if(BitOperations.PopCount(mask)!=5)throw new Exception("disconnected piece");
                ulong flag=1ul<<i;
                if(kind.TryGetValue(mask,out var old)){
                    if(old!=flag)throw new Exception("duplicate piece");
                    continue;
                }
                kind[mask]=flag;
                filter[mask&limit]|=flag;
                T.Add(new Tile(dots,mask,flag));
            }
        }
        tiles=T.ToArray();
        if(tiles.Length!=216)throw new Exception("orientations");
        for(int p=1;p<filter.Length;p*=2)for(int i=0;i<filter.Length;i+=p*2)
            for(int j=i;j<i+p;j++)filter[j+p]|=filter[j];
    }
    long total,prefilter,firsthits,lastHits,rounds,success;
    Stopwatch watch;
    StreamWriter log;
    System.IO.TextWriter notices;
    int[] sets=new int[216];
    ulong[] labels=new ulong[216];
    HashSet<ulong> choices=new();
    List<ulong>[] units=Enumerable.Range(0,35).Select(_=>new List<ulong>()).ToArray();
    ulong[] selection=new ulong[11];
    bool Pack(ulong available,int need) {
        if(need==0)return true;
        if(BitOperations.PopCount(available)<need*(n/6))return false;
        int b=BitOperations.TrailingZeroCount(available);
        foreach(ulong r in units[b]){
            if((r&available)!=r)continue;
            selection[need-1]=r;
            if(Pack(available^r,need-1))return true;
        }
        return Pack(available&(available-1),need);
    }
    uint Signature(int m,out int p){
        p=int.MaxValue;
        for(int s=m;s!=0;s&=s-1)p=Math.Min(p,positions[BitOperations.TrailingZeroCount(s)]);
        uint k=0;
        for(int s=m;s!=0;s&=s-1)k|=code[positions[BitOperations.TrailingZeroCount(s)]-p];
        return k;
    }
    ulong Type(int m){
        uint q=Signature(m,out int _);
        return kind.GetValueOrDefault(q);
    }
    int Fit(int p,Tile t){
        int m=0;
        foreach(int offset in t.offsets)m|=board[p+offset];
        return m;
    }
    bool Covers(uint a){
        if(BitOperations.PopCount(filter[a&0xfffff])<goal)return false;
        ulong kinds=0;
        foreach(var t in tiles)if((a&t.required)==t.required)kinds|=t.bit;
        return BitOperations.PopCount(kinds)>=goal;
    }
    void Test(int lo,int hi,int ry,int last) {
        // Turn a figure as needed so its width does not exceed its height.
        if(hi-lo>ry)return;
        prefilter++;
        uint root=0,end=0;
        for(int i=0;i<n;i++){
            root|=code[positions[i]];
            end|=code[last-positions[i]];
        }
        if(!Covers(end))return;
        lastHits++;
        int nf=0;
        ulong possible=0;
        foreach(var t in tiles)if((root&t.required)==t.required){
            sets[nf]=Fit(0,t);labels[nf++]=t.bit; possible|=t.bit;
        }
        if(BitOperations.PopCount(possible)<goal)return;
        firsthits++;
        int full=(1<<n)-1;
        choices.Clear();
        ulong types=0;
        for(int i=0;i<nf;i++){
            int rest=full^sets[i];
            ulong b=labels[i];
            if(n==12){
                ulong v=Type(rest);
                if(v!=0&&v!=b){choices.Add(v|b);types|=v|b;}
                continue;
            }
            uint sig=Signature(rest,out int p);
            foreach(var t in tiles){
                if((sig&t.required)!=t.required||t.bit==b)continue;
                int m=Fit(p,t);
                ulong v=Type(rest^m);
                if(v==0||v==b||v==t.bit)continue;
                choices.Add(b|t.bit|v);types|=b|t.bit|v;
            }
        }
        if(choices.Count<goal||BitOperations.PopCount(types)<goal*(n/6))return;
        rounds++;
        foreach(var set in units)set.Clear();
        foreach(var b in choices)for(ulong z=b;z!=0;z&=z-1)units[BitOperations.TrailingZeroCount(z)].Add(b);
        if(Pack(types,goal)){
            success++;
            log.WriteLine(string.Join(" ",positions.Take(n).OrderBy(i=>i))+" / "+string.Join(" ",selection.Take(goal)));
        }
    }
    void Grow(int depth,int begin,int top,int lo,int hi,int maxy,int last,int stamp) {
        for(int i=begin;i<top;i++){
            int p=pool[i];
            positions[depth]=p;board[p]=1<<depth;
            int x=(p+20)%row-20,y=(p-x)/row;
            int u=Math.Min(lo,x),v=Math.Max(hi,x),r=Math.Max(y,maxy);
            int z=Math.Max(p,last),tag=stamp|near[p];
            if(depth==n-1){
                total++;
                if(total%50000000==0)Progress();
                if(BitOperations.PopCount(filter[tag])>=goal)Test(u,v,r,z);
            }else{
                int head=top;
                foreach(var delta in steps){
                    int site=p+delta;
                    if(site>0&&!seen[site]){
                        pool[head++]=site;
                        seen[site]=true;
                    }
                }
                Grow(depth+1,i+1,head,u,v,r,z,tag);
                while(head>top)seen[pool[--head]]=false;
            }
            board[p]=0;
        }
    }
    void Progress(){
        notices.WriteLine($"{n} {goal} {total} {prefilter} {lastHits} {firsthits} {rounds} {success} {watch.Elapsed.TotalSeconds:f2}");
    }
    public void Run(int size,int layers,string name){
        n=size;goal=layers;
        using var output=new StreamWriter(name+".txt"){AutoFlush=true};
        using var progress=new StreamWriter(name+".log"){AutoFlush=true};
        log=output;notices=progress;watch=Stopwatch.StartNew();
        seen[0]=true;
        Grow(0,0,1,0,0,0,0,0);
        Progress();
        Console.WriteLine($"{n} {goal} {total} {rounds} {success} {watch.Elapsed.TotalSeconds:f2}");
    }
}
