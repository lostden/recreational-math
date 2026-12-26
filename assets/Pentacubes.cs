// Orthographic rendering of the CF6 construction from symmetry-coordinates.csv.
// Run render.ps1 on Windows. Geometry and lighting use unit cubes.
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Drawing;
using System.Drawing.Imaging;
using System.Drawing.Drawing2D;
using System.Drawing.Text;
using System.Runtime.InteropServices;
using System.Threading.Tasks;
using V = System.Numerics.Vector3;

public static class Pentacubes
{
    static readonly int[] cells = new int[32*32*32], paint = new int[64];
    static readonly V[] palette = {
        new(246, 156, 46), new(25, 189, 178), new(77, 137, 246),
        new(255, 222, 159), new(237, 89, 62), new(125, 221, 203),
        new(143, 132, 230), new(242, 181, 116)
    };
    static readonly V eye = V.Normalize(new V(1.12f,-1.65f,1.22f));
    static readonly V right = V.Normalize(V.Cross(V.UnitZ,eye));
    static readonly V up = V.Cross(eye,right);
    static readonly V[] axis = {V.UnitX,V.UnitY,V.UnitZ};
    static readonly int[] stride = {1,32,1024};
    static readonly V[] sky = Enumerable.Range(0,64).Select(i => {
        float t = (i+.5f)/64, r = MathF.Sqrt(t), angle = i*2.39996323f;
        return new V(r*MathF.Cos(angle),r*MathF.Sin(angle),MathF.Sqrt(1-t));
    }).ToArray();

    static void Read(string path)
    {
        Array.Clear(cells);
        Array.Fill(paint,-1);
        foreach (var line in File.ReadLines(path).Where(x=>x.StartsWith("CF6,")))
        {
            var v=line.Split(',');
            int x=15+int.Parse(v[3]), y=15+int.Parse(v[4]), z=15+int.Parse(v[5]);
            cells[x+32*y+1024*z]=int.Parse(v[1]);
        }
        if (cells.Count(v=>v!=0)!=315) throw new InvalidDataException();
        // Assign different colours to neighbours, starting with the most constrained.
        var adj=Enumerable.Range(0,64).Select(t=>new HashSet<int>()).ToArray();
        for(int j=0;j<cells.Length;j++) if(cells[j]>0)
            foreach(int k in stride) foreach(int p in new[]{j-k,j+k})
                if(cells[p]!=0&&cells[p]!=cells[j]) adj[cells[j]].Add(cells[p]);
        int[] counts = new int[palette.Length];
        for(int i=1;i<=63;i++)
        {
            int t=Enumerable.Range(1,63).Where(j=>paint[j]<0)
                .OrderByDescending(j=>adj[j].Select(k=>paint[k]).Distinct().Count())
                .ThenByDescending(j=>adj[j].Count).First();
            paint[t]=Enumerable.Range(0,palette.Length)
                .Where(c=>!adj[t].Any(k=>paint[k]==c))
                .OrderBy(c=>counts[c]+Math.Max(0,c-3)*3+(c*37+t*13)%7*.13).First();
            counts[paint[t]]++;
        }
    }

    static bool Hit(V p,V dir,float limit,out int cell,out int face,out float dist)
    {
        int x=(int)p.X,y=(int)p.Y,z=(int)p.Z;
        int a=dir.X>0?1:-1, b=dir.Y>0?1:-1, c=dir.Z>0?1:-1;
        float u=1/MathF.Abs(dir.X),v=1/MathF.Abs(dir.Y),w=1/MathF.Abs(dir.Z);
        float tx=(a>0?x+1-p.X:p.X-x)*u,ty=(b>0?y+1-p.Y:p.Y-y)*v,tz=(c>0?z+1-p.Z:p.Z-z)*w;
        // A ray parallel to a grid plane never crosses it, even if it starts on it.
        if(dir.X==0) tx=float.PositiveInfinity;
        if(dir.Y==0) ty=float.PositiveInfinity;
        if(dir.Z==0) tz=float.PositiveInfinity;
        cell=x+32*y+1024*z;
        while(true) {
            if(tx<ty&&tx<tz){dist=tx;tx+=u;cell+=a;face=0;}
            else if(ty<tz){dist=ty;ty+=v;cell+=32*b;face=1;}
            else {dist=tz;tz+=w;cell+=1024*c;face=2;}
            if(dist>limit) return false;
            if(cells[cell]!=0) return true;
        }
    }

    // The same physical colour is used for all five cubes of each G.
    static V Pixel(float x,float y,float size)
    {
        float r2=x*x+y*y;
        var bg = new V(9,17,33) + new V(19,39,55)*MathF.Exp(-2.4f*r2) + new V(1,4,5)*(-y);
        if(r2>1.08f) return bg;
        V p=new V(15.5f)+eye*9.2f+(right*x-up*y)*size;
        if(!Hit(p,-eye,18.4f,out int j,out int f,out float d)) return bg;
        p-=eye*d;
        int sign=eye[f]>0?1:-1;
        V n=axis[f]*sign;
        int a=(f+1)%3,b=(f+2)%3;
        var q=p+n*.001f;
        float occ=0;
        foreach(V s in sky){
            var ray=axis[a]*s.X+axis[b]*s.Y+n*s.Z;
            if(Hit(q,ray,4.5f,out _,out _,out float h)) occ+=1/(1+.4f*h);
        }
        occ/=sky.Length;
        float shade=(f==2?1.09f:f==1?.885f:.655f)*(1-.84f*occ);
        float bevel=0;
        for(int k=0;k<4;k++){
            int u=k<2?a:b, step=k%2==0?1:-1;
            float t=p[u]-MathF.Floor(p[u]);
            t=step>0?1-t:t;
            if(t>=.055f) continue;
            int next=j+step*stride[u];
            if(cells[next]==cells[j]) continue;
            if(cells[next]!=0 && t<.017f) shade*=.25f+.45f*t/.017f;
            else if(cells[next]==0 && t<.008f) shade*=.72f;
            else bevel+=Math.Max(0,1-t/.055f)*(u==2?step:step*(u==0?-1:1)*.6f);
        }
        V tint=palette[paint[cells[j]]];
        float range=1+(9.2f-d)*.012f;
        return tint*shade*range + new V(7,10,17)*(1-shade) + new V(1,.99f,.92f)*bevel*(bevel>0?55:25);
    }
    static byte Value(float x) => (byte)Math.Clamp(x+.5f,0,255);
    static Bitmap Render(int width,int h,int samples)
    {
        int cx=width-h/2;
        var data=new byte[width*h*4];
        Parallel.For(0,h,y=>{
            for(int x=0;x<width;x++){
                V color=V.Zero;
                for(int i=0;i<samples;i++) for(int j=0;j<samples;j++){
                    float u=(x+(i+.5f)/samples-cx)*2/h;
                    float v=(y+(j+.5f)/samples)*2/h-1;
                    color+=Pixel(u,v,6.05f);
                }
                color/=samples*samples;
                int t=(y*width+x)*4;
                data[t]=Value(color.Z); data[t+1]=Value(color.Y);
                data[t+2]=Value(color.X); data[t+3]=255;
            }
        });
        Bitmap img=new Bitmap(width,h,PixelFormat.Format32bppArgb);
        var bits=img.LockBits(new Rectangle(0,0,width,h),ImageLockMode.WriteOnly,PixelFormat.Format32bppArgb);
        Marshal.Copy(data,0,bits.Scan0,data.Length);
        img.UnlockBits(bits);
        return img;
    }
    public static void Draw(string input,string output,bool square,int h,int samples){
        Read(input);
        using var img=Render(square?h:2*h,h,samples);
        if(!square){
            using var g=Graphics.FromImage(img);
            g.ScaleTransform(h/640f,h/640f);
            g.TextRenderingHint=TextRenderingHint.AntiAliasGridFit;
            g.SmoothingMode=SmoothingMode.AntiAlias;
            Color white=Color.FromArgb(251,245,227), mint=Color.FromArgb(110,225,202),
                  amber=Color.FromArgb(255,185,78), grey=Color.FromArgb(165,188,208);
            void Text(string s,string family,float size,float x,float y,Color ink,FontStyle style=FontStyle.Regular){
                using var font=new Font(family,size,style,GraphicsUnit.Pixel);
                using var brush=new SolidBrush(ink);
                g.DrawString(s,font,brush,x,y,StringFormat.GenericTypographic);
            }
            using var pen=new Pen(amber,3);
            g.DrawLine(pen,75,97,119,97);
            Text("MANAS AGARWAL","Segoe UI",21,137,82,amber,FontStyle.Bold);
            Text("Recreational","Times New Roman",99,70,156,white,FontStyle.Italic);
            Text("Mathematics","Times New Roman",99,69,251,white);
            Text("Proofs, constructions and code","Segoe UI",29,75,391,grey);
            g.DrawLine(new Pen(Color.FromArgb(55,79,101),1),75,486,612,486);
            Text("63 G pentacubes","Segoe UI",23,75,514,mint,FontStyle.Bold);
            Text("315 cubes     /     12 symmetries","Segoe UI",21,285,516,grey);
        }
        img.Save(output,ImageFormat.Png);
    }
}
