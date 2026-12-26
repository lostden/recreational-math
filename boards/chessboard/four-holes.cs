/*
Four missing cells on a chessboard
Submitted by Manas Agarwal. I used OpenAI Codex for the proofs,
the searches and the checks.

C# 12, .NET 8 or later. No extra packages or input files.
To use the listing from PowerShell 7.4 or later, in its folder:

Add-Type -TypeDefinition (Get-Content -Raw .\four-holes.cs) -CompilerOptions '/optimize'
[FourHoles]::new().Show("a3b3g3h3")
[FourHoles]::new().Check()

Show takes four algebraic cell names, in any order, and prints the
number of tilings and one example if there is one. Check tests every
set of holes up to symmetry and all the square and domino counts.
Use Check(true) for the slower count of all two-domino dissections.
When using a C# console project you can instead put the text below
in a new .cs file and use new FourHoles().Check(); in Program.cs.
*/

using System;
using System.Collections.Generic;
using System.Linq;
using System.Numerics;
public sealed class FourHoles {
    readonly struct Moves {
        public readonly uint kind;
        public readonly ulong[] masks;
        public Moves(uint kind,ulong[] masks) {this.kind=kind;this.masks=masks;}
    }
    readonly Moves[][] options=new Moves[128][];
    readonly ulong[][] masks;
    readonly ulong[] path=new ulong[12];
    long count,nodes;
    string example;
    bool once;
    const string names="FILNPTUVWXYZD";
    readonly string[] raw={
        ".##/##./.#.", "#####", "####/#...", "..##/###.", "##/##/#.",
        "###/.#./.#.", "#.#/###","#../#../###","#../##./.##",".#./###/.#.",
        "####/.#..","##./.#./.##","##"
    };
    static ulong Bit(int x,int y)=>1ul<<(8*y+x);
    readonly HashSet<ulong>[] all;
    public FourHoles(){
        all=raw.Select(s=>new HashSet<ulong>()).ToArray();
        for(int i=0;i<raw.Length;i++){
            string[] s=raw[i].Split('/');
            for(int f=0;f<8;f++){
                var P=new List<(int x,int y)>();
                for(int y=0;y<s.Length;y++)for(int x=0;x<s[y].Length;x++)if(s[y][x]=='#'){
                    int a=(f&1)==0?x:y,b=(f&1)==0?y:x;
                    P.Add(((f&2)==0?a:-a,(f&4)==0?b:-b));
                }
                for(int x=-P.Min(q=>q.x);x+P.Max(q=>q.x)<8;x++)
                    for(int y=-P.Min(q=>q.y);y+P.Max(q=>q.y)<8;y++){
                        ulong m=0;
                        foreach(var p in P)m|=Bit(p.x+x,p.y+y);
                        all[i].Add(m);
                    }
            }
        }
        if(all.SelectMany(t=>t).Distinct().Count()!=all.Sum(t=>t.Count))throw new Exception("Duplicate");
        if(all[12].Count!=112)throw new Exception("Dominoes");
        masks=all.Take(12).Select(t=>t.OrderBy(x=>x).ToArray()).ToArray();
        for(int i=0;i<128;i++){
            var list=new List<Moves>();
            for(int j=0;j<12;j++){
                var available=masks[j].Where(t=>(i<64?BitOperations.TrailingZeroCount(t):64+BitOperations.LeadingZeroCount(t))==i).ToArray();
                if(available.Length!=0)list.Add(new Moves(1u<<j,available));
            }
            options[i]=list.OrderBy(m=>m.masks.Length).ToArray();
        }
    }
    // A component of the remaining board has to contain a whole
    // number of five-cell pieces. Flood from the lowest set bit.
    static bool Parts(ulong remain){
        while(remain!=0){
            ulong v=remain&(~remain+1),w;
            do{
                w=v;
                v|=remain&((v<<8)|(v>>8)|((v&0x7f7f7f7f7f7f7f7f)<<1)|((v&0xfefefefefefefefe)>>1));
            }while(w!=v);
            if(v==remain)return true;
            if(BitOperations.PopCount(v)%5!=0)return false;
            remain-=v;
        }
        return true;
    }
    // Either extreme square can be filled first. The cost is only
    // a tie breaker, except for an isolated cell (cost -1).
    int Cost(ulong t,int i){
        int a=i%8,b=7-i/8;
        if((t&256)==0&&(a==7||(t&2)==0))return -1;
        if((t&256)==0)return a<7&&((t&4)!=0&&a<6)?2:0;
        if(a==7||(t&2)==0)return (t&(1ul<<16))!=0?2:0;
        return 6+BitOperations.PopCount(t & (4ul|512ul|65536ul));
    }
    static ulong Reverse(ulong x){
        x=System.Buffers.Binary.BinaryPrimitives.ReverseEndianness(x);
        x=((x&0x5555555555555555)<<1)|((x>>1)&0x5555555555555555);
        x=((x&0x3333333333333333)<<2)|((x>>2)&0x3333333333333333);
        x=((x&0x0f0f0f0f0f0f0f0f)<<4)|((x>>4)&0x0f0f0f0f0f0f0f0f);
        return x;
    }
    // A placement covering the first remaining cell must start
    // there. One covering the last cell must end there. The arrays of
    // placements were grouped by both extremes for this reason.
    bool Extend(ulong remain,uint group){
        nodes++;
        if(group==0){
            count++;
            if(count==1)example=String.Join(" ",path);
            return once;
        }
        int i=BitOperations.TrailingZeroCount(remain);
        int j=BitOperations.LeadingZeroCount(remain);
        int b=Cost(remain>>i,i);
        if(b<0)return false;
        int a=Cost(Reverse(remain)>>j,j);
        if(a<0)return false;
        if(a<b)i=64+j;
        if(!Parts(remain))return false;
        foreach(var u in options[i]){
            if((group&u.kind)==0)continue;
            int k=BitOperations.TrailingZeroCount(u.kind);
            foreach(ulong m in u.masks){
                if((remain&m)!=m)continue;
                path[k]=m;
                if(Extend(remain^m,group^u.kind))return true;
            }
        }
        return false;
    }
    long Search(ulong holes,bool stopEarly){
        count=nodes=0;
        example="";
        once=stopEarly;
        Extend(~holes,4095);
        return count;
    }
    static ulong Input(string s){
        if(s.Length!=8)throw new ArgumentException("Enter four squares such as a1b1c1d1.");
        ulong m=0;
        for(int i=0;i<8;i+=2){
            int x=s[i]-'a',y=s[i+1]-'1';
            if(x<0||x>7||y<0||y>7)throw new ArgumentException("Invalid square");
            m|=Bit(x,y);
        }
        if(BitOperations.PopCount(m)!=4)throw new ArgumentException("Use different squares.");
        return m;
    }
    public void Show(string s){
        var r=Search(Input(s),false);
        Console.WriteLine($"{s}  {r} tilings");
        if(r==0)return;
        var pieces=example.Split(' ').Select(ulong.Parse).ToArray();
        for(int y=7;y>=0;y--){
            for(int x=0;x<8;x++){
                int k=Array.FindIndex(pieces,t=>(t&Bit(x,y))!=0);
                Console.Write(k<0?'.':names[k]);
            }
            Console.WriteLine();
        }
    }
    static ulong Transform(ulong m,int t){
        ulong u=0;
        while(m!=0){
            int i=BitOperations.TrailingZeroCount(m);m&=m-1;
            int x=i%8,y=i/8;
            if((t&1)!=0)(x,y)=(y,x);
            if((t&2)!=0)x=7-x;
            if((t&4)!=0)y=7-y;
            u|=Bit(x,y);
        }
        return u;
    }
    static ulong Least(ulong m){
        ulong u=m;
        for(int t=1;t<8;t++)u=Math.Min(u,Transform(m,t));
        return u;
    }
    static int Square(ulong m){
        // Return 0 for a nonsquare, 1 for a centred square and 2 otherwise.
        Span<int> d=stackalloc int[6];
        int i=0,sx=0,sy=0;
        while(m!=0){
            int k=BitOperations.TrailingZeroCount(m);m&=m-1;
            int x=k%8,y=k/8;
            sx+=x;sy+=y;
            for(ulong u=m;u!=0;u&=u-1){
                int j=BitOperations.TrailingZeroCount(u);
                int a=j%8-x,b=j/8-y;
                d[i++]=a*a+b*b;
            }
        }
        d.Sort();
        if(d[0]!=d[3]||d[4]!=d[5]||d[4]!=2*d[0])return 0;
        return sx==14&&sy==14?1:2;
    }
    static bool Connected(ulong m){
        ulong v=m&(~m+1),old;
        do{
            old=v;
            v|=m&((v<<8)|(v>>8)|((v&0x7f7f7f7f7f7f7f7f)<<1)|((v&0xfefefefefefefefe)>>1));
        }while(v!=old);
        return v==m;
    }
    public void Check(bool totals=false){
        var dominoes=all[12].ToArray();
        var mult=new Dictionary<ulong,int>();
        for(int i=0;i<dominoes.Length;i++)for(int j=0;j<i;j++){
            ulong a=dominoes[i],b=dominoes[j];
            if((a&b)!=0)continue;
            ulong k=Least(a|b);
            mult[k]=mult.GetValueOrDefault(k)+1;
        }
        ulong[] hard=new[]{"a3c1f1h3","a2a4c2d1","a6c8f1h3"}.Select(s=>Least(Input(s))).ToArray();
        var orbits=new Dictionary<ulong,int>();
        for(int a=0;a<61;a++)for(int b=a+1;b<62;b++)
            for(int c=b+1;c<63;c++)for(int d=c+1;d<64;d++){
                ulong u=Least((1ul<<a)|(1ul<<b)|(1ul<<c)|(1ul<<d));
                orbits[u]=orbits.GetValueOrDefault(u)+1;
            }
        int good=0,groups=0,apart=0,bad=0,fit=0,notFit=0,pockets=0;
        long grand=0,least=long.MaxValue,most=0;
        int sq=0,off=0,oksq=0,okoff=0,allsq=0,alloff=0;
        foreach(var row in orbits){
            ulong p=row.Key;
            int w=row.Value;
            int multiplicity=mult.GetValueOrDefault(p);
            long r=Search(p,!(totals&&multiplicity>0));
            bool connected=Connected(~p);
            if((r>0)!=(Parts(~p)&&!hard.Contains(p)))throw new Exception($"Exception list {p}, tilings {r}, connected {connected}, listed {hard.Contains(p)}");
            if(!connected && r>0) {
                if(p!=Least(Input("a3b3c2d1")))throw new Exception("Pocket");
                pockets+=w;
            }
            if(r==0){
                if(!connected)apart+=w;
                else bad+=w;
            }
            if(r>0){
                good+=w;groups++;
            }
            int s=Square(p);
            if(s!=0){
                sq+=w;
                if(s==2)off+=w;
                if(r>0){
                    oksq+=w;allsq++;
                    if(s==2){okoff+=w;alloff++;}
                }
            }
            if(multiplicity==0)continue;
            if(connected!=(r>0))throw new Exception("Domino condition");
            if(r==0){notFit+=multiplicity;continue;}
            fit+=multiplicity;
            if(totals){
                least=Math.Min(least,r);most=Math.Max(most,r);
                grand+=r*multiplicity;
            }
        }
        Console.WriteLine($"Four cells: {good} of {orbits.Values.Sum()}, {groups} of {orbits.Count} up to symmetry");
        Console.WriteLine($"Failures: {apart} disconnected, {bad} connected");
        Console.WriteLine($"Successful boards in two parts: {pockets}");
        Console.WriteLine($"Squares: {oksq} of {sq}, {allsq} successful classes");
        Console.WriteLine($"Off-centre squares: {okoff} of {off}, {alloff} successful classes");
        Console.WriteLine($"Two dominoes: {fit} possible pairs and {notFit} impossible");
        if(totals)Console.WriteLine($"Tilings: {grand}, range on successful pairs {least} to {most}");
    }
}
