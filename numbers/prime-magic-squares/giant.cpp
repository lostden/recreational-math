// Batched construction of large prime magic squares, with local checkpoints.
// Built with Clang or GCC, C++17 or later, and primesieve 13.
// c++ -O3 -march=native -std=c++17 giant.cpp -lprimesieve -pthread -o giant
// ./giant gather 4 28 A582096 B635526
// ./giant solve A582096
// ./giant solve B635526
// The .base checkpoint belongs to the producing platform. The final .msq
// is the same portable plain text as for make.cpp.
#define MSQ_LIBRARY
#include "make.cpp"
#include "segments.hpp"
#include <memory>
#include <filesystem>
using U=uint64_t;
using segments::digits;
struct Part{
    vector<U> row,col;
    D sum=0,diag[2]={};
    Part(int n):row(n),col(n){}
};
struct Large:Maker{
    vector<Part> partial;
    vector<int> heads[2],links[2];
    string label;
    D total=0,diagTotal[2]={},M=0;
    U beginRank()const{return type=='B';}
    U endRank()const{return beginRank()+U(n)*n;}
    Large(const string& v,int workers):Maker(stoi(v.substr(1)),v.at(0),20261228),label(v){
        if(n<6000||n>2000000||(type!='A'&&type!='B')||label!=string(1,type)+to_string(n))
            throw runtime_error("Unsupported label");
        plan(false);
        for(int a=0;a<workers;a++)partial.emplace_back(n);
        for(int d=0;d<2;d++){
            if(workers){heads[d].resize(n,-1);links[d].resize(n);}
            for(int i=0;i<n;i++){
                int j=column[d?n-1-i:i],k=wrap(i+j);
                if(workers){links[d][i]=heads[d][k];heads[d][k]=i;}
                if(designation[k]!=2||!step[k]||j==n-1||protectedCell(i,j+1)||column[i]==column[n-1-i])continue;
                int z=int(diagonal[d].size());
                diagonal[d].push_back({i,j});
                at[k].push_back({d,z});at[wrap(k+1)].push_back({d+2,z});
            }
        }
        printf("%s layout ready. %zu candidates per vertical edge. %.2fs\n",v.c_str(),active[0].size(),now());
    }
    // During construction we use unsigned line totals modulo 2^64, but
    // full 128-bit totals for the magic sum and both diagonals. The final
    // certificate is checked separately with full precision on every line.
    void blockSlice(int id,int high,int from,int cnt,U low,const uint32_t* p){
        Part& a=partial[id];int k=inverse[high];
        int until=from+cnt;
        if(!from)least[k]=I(low+p[0]);
        if(high==n-1&&until==n)maximum=I(low+p[cnt-1]);
        for(int d=0;d<2;d++){
            for(int i=heads[d][k];i>=0;i=links[d][i]){
                int v=zig[wrap(i+offset[k])];
                if(v>=from&&v<until)a.diag[d]+=low+p[v-from];
            }
        }
        for(auto [code,idx]:at[k]){
            auto& c=diagonal[code%2][idx];
            int v=zig[wrap(c.i+offset[k])];
            if(v>=from&&v<until){
                I prime=I(low+p[v-from]);
                if(code>=2)c.after=prime;else c.before=prime;
            }
        }
        int middle=(n+1)/2;
        U subtotal=0;
        auto piece=[&](int start,int end,int sign){
            if(start>=end)return;
            int i=wrap((sign>0?2*start:2*(n-1-start)+1)-offset[k]);
            int j=wrap(k-i);
            for(int r=start;r<end;r++){
                U x=p[r-from];subtotal+=x;
                U val=low+x;
                a.row[i]+=val;a.col[j]+=val;
                i+=sign;j-=sign;
                if(sign>0){if(i>=n)i-=n;if(j<0)j+=n;}
                else{if(i<0)i+=n;if(j>=n)j-=n;}
            }
        };
        piece(from,min(middle,until),2);
        piece(max(middle,from),until,-2);
        a.sum+=D(low)*cnt+subtotal;
    }
    void gather(){
        for(auto& t:partial){
            total+=t.sum;
            for(int d=0;d<2;d++)diagTotal[d]+=t.diag[d];
            for(int i=0;i<n;i++){row[i]+=t.row[i];col[i]+=t.col[i];}
        }
        if(total%n||total<=0||maximum<=0)throw runtime_error("Total");
        for(int i=0;i<n;i++)if(least[i]<=0)throw runtime_error("Missing block");
        for(int d=0;d<2;d++)for(auto c:diagonal[d])if(!c.before||!c.after)throw runtime_error("Bad diagonal candidate");
        M=total/n;
        printf("%s total %s magic %s max %lld diagonal errors %s %s. %.2fs\n",
              label.c_str(),digits(total).c_str(),digits(M).c_str(),maximum,
              digits(diagTotal[0]-M).c_str(),digits(diagTotal[1]-M).c_str(),now());
        checkpoint(true);
    }
    void checkpoint(bool write){
        string name=label+".base";
        FILE* f=fopen(name.c_str(),write?"wb":"rb");
        if(!f)throw runtime_error("Opening "+name);
        auto io=[&](auto* p,size_t count=1){
            size_t t=write?fwrite(p,sizeof(*p),count,f):fread(p,sizeof(*p),count,f);
            if(t!=count)throw runtime_error("Checkpoint I/O");
        };
        int order=n;io(&order);if(order!=n)throw runtime_error("Checkpoint order");
        io(&total);io(&M);io(&maximum);io(diagTotal,2);
        io(least.data(),n);io(row.data(),n);io(col.data(),n);
        for(int d=0;d<2;d++)for(auto& c:diagonal[d]){io(&c.before);io(&c.after);}
        if(fclose(f)||M*n!=total)throw runtime_error("Checkpoint");
    }
    // Revisit just the designated prime blocks. Save the small within-block
    // deviations in slabs so a line can later access its alternatives together.
    void half(int g){
        constexpr int chunk=24576;
        int m=int(active[g].size());
        string scratch=label+"-candidates-"+to_string(Clock::now().time_since_epoch().count())+".tmp";
        if(filesystem::exists(scratch))throw runtime_error("Temporary file already exists");
        FILE* tmp=fopen(scratch.c_str(),"w+b");
        if(!tmp)throw runtime_error("Cannot make scratch file");
        vector<int32_t> p[2],diff(n);
        for(auto& v:p)v.resize(n);
        primesieve::iterator it;
        for(int k:active[g]){
            for(int a=0;a<2;a++){
                int b=k+a;
                U first=least[b];
                U last=block[b]==n-1?maximum:least[inverse[block[b]+1]]-1;
                if(last-first>=U(numeric_limits<int32_t>::max())/2)throw runtime_error("Block too wide");
                it.jump_to(first,last);
                U lastPrime=0;
                for(int r=0;r<n;r++){
                    int i=wrap((r<(n+1)/2?2*r:2*(n-1-r)+1)-offset[b]);
                    lastPrime=it.next_prime();
                    p[a][i]=int32_t(lastPrime-first);
                }
                if(lastPrime>last||p[a][wrap(-offset[b])]!=0)throw runtime_error("Prime interval");
            }
            for(int x=0;x<n;x++){
                int i=g?wrap(k-x):x;
                diff[x]=p[1][wrap(i+1-g)]-p[0][i];
            }
            for(int l=0;l<n;l+=chunk){
                int count=min(n-l,chunk);
                I pos=(I(l)*m+I(where[k])*count)*sizeof(int32_t);
#ifdef _WIN32
                int result=_fseeki64(tmp,pos,SEEK_SET);
#else
                int result=fseeko(tmp,pos,SEEK_SET);
#endif
                if(result||fwrite(diff.data()+l,sizeof(int32_t),count,tmp)!=size_t(count))
                    throw runtime_error("Unable to write candidate data");
            }
            if(where[k]%100==99)printf("%s prepared %d of %d sets of differences at %.1fs\n",label.c_str(),where[k]+1,m,now());
        }
        if(fseek(tmp,0,SEEK_SET))throw runtime_error("Unable to rewind");
        vector<int32_t> local(size_t(chunk)*m);
        vector<Option> opts;auto& totals=g?col:row;
        I maximumShift=0;
        for(int l=0;l<n;l+=chunk){
            int count=min(n-l,chunk);
            size_t need=size_t(m)*count;
            if(fread(local.data(),sizeof(int32_t),need,tmp)!=need)throw runtime_error("Read candidate data");
            for(int c=l;c<l+count&&c+1<n;c++){
                opts.clear();
                for(int k:active[g]){
                    int i=g?wrap(k-c):c,j=g?c:wrap(k-c);
                    if(protectedCell(i,j)||protectedCell(i+1-g,j+g))continue;
                    I amount=least[k+1]-least[k]+local[size_t(where[k])*count+c-l];
                    opts.push_back({amount,i,j,step[k]});
                }
                I needLine=I(U(M)-totals[c]);
                maximumShift=max(maximumShift,abs(needLine));
                fix(opts,needLine,g?'R':'D',c);
                if(totals[c]!=U(M))throw runtime_error("Unbalanced");
            }
            if((l/chunk)%5==4)printf("%s balanced %d lines. %.2fs\n",label.c_str(),l+count,now());
        }
        if(fclose(tmp))throw runtime_error("Close candidate data");
        filesystem::remove(scratch);
        if(totals.back()!=U(M))throw runtime_error("Final line");
        printf("%s finished %s. %zu swaps, biggest shift %lld. %.2fs\n",label.c_str(),g?"columns":"rows",swaps.size(),maximumShift,now());
    }
    void finish(){
        checkpoint(false);
        for(int d=0;d<2;d++){
            vector<Option> options;
            for(auto [i,j,x,y]:diagonal[d])options.push_back({y-x,i,j,step[wrap(i+j)]});
            I goal=I(M-diagTotal[d]);
            if(D(goal)!=M-diagTotal[d])throw runtime_error("Diagonal error too large");
            fix(options,goal,'X',d);
        }
        half(0);half(1);
        string path=label+".msq";
        FILE* out=fopen(path.c_str(),"wb");
        if(!out)throw runtime_error("Create square");
        fprintf(out,"MSQ1 %c %d %lld %s %zu\n",type,n,maximum,digits(M).c_str(),swaps.size());
        for(int k=0;k<n;k++)fprintf(out,"%d %d %d\n",block[k],offset[k],column[k]);
        for(auto [i,j,t]:swaps)fprintf(out,"%c %d %d\n",t,i,j);
        if(ferror(out)||fclose(out))throw runtime_error("Write failed");
        printf("Wrote %s in %.2fs\n",path.c_str(),now());
    }
};
int main(int argc,char**argv){
    setbuf(stdout,nullptr);
    try{
        if(argc==3&&string(argv[1])=="solve"){
            Large m(argv[2],0);m.finish();
        }else if(argc>=5&&string(argv[1])=="gather"){
            int workers=stoi(argv[2]),bits=stoi(argv[3]);
            vector<unique_ptr<Large>> items;
            vector<Large*> jobs;
            for(int x=4;x<argc;x++){
                items.push_back(make_unique<Large>(argv[x],workers));
                jobs.push_back(items.back().get());
            }
            segments::run(jobs,workers,bits);
            for(auto *j:jobs)j->gather();
        }else throw runtime_error("giant gather THREADS BITS LABEL...  or  giant solve LABEL");
    }catch(const exception& e){fprintf(stderr,"%s\n",e.what());return 1;}
}
