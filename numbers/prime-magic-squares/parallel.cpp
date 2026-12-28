// A full multithreaded MSQ1 verifier. Manas Agarwal with OpenAI Codex.
// c++ -O3 -march=native -std=c++17 parallel.cpp -lprimesieve -pthread -o parallel
// ./parallel 4 28 A582096.msq B635526.msq
// Uses the primesieve interval reader in segments.hpp. No construction,
// checkpoints, predicted line sums or approximate primes enter this verifier.
#include "segments.hpp"
#include <fstream>
#include <iostream>
#include <memory>
using namespace std;
using namespace segments;
void require(bool b,const char* s){if(!b)throw runtime_error(s);}

struct Accum {
    vector<U> row,col;
    vector<signed char> move;
    wide diag=0,other=0;
    U count=0;
    int slices=0;
    explicit Accum(int n):row(n),col(n),move(n){}
};
struct Verify {
    char kind;
    int n;
    U last,exchanges;
    wide wanted;
    vector<int> inverse,shift,display;
    vector<vector<uint32_t>> moves;
    vector<Accum> work;
    vector<wide> row,col;
    mutex addLock;
    U beginRank()const{return kind=='B';}
    U endRank()const{return beginRank()+U(n)*n;}
    explicit Verify(const char* path,int workers){
        ifstream f(path);
        string header,sum,extra;
        require(bool(f>>header>>kind>>n>>last>>sum>>exchanges),"Invalid header");
        require(header=="MSQ1"&&(kind=='A'||kind=='B')&&n>=2&&n<=2000000,"Invalid type or order");
        require(exchanges<=U(n)*n/2,"Too many exchanges");
        wanted=parse(sum);
        inverse.assign(n,-1);shift.resize(n);display.assign(n,-1);
        for(int k=0;k<n;k++){
            int b,t,c;
            require(bool(f>>b>>t>>c),"Missing layout record");
            require(0<=b&&b<n&&inverse[b]<0,"Invalid block permutation");
            require(0<=t&&t<n,"Invalid shift");
            require(0<=c&&c<n&&display[c]<0,"Invalid column permutation");
            inverse[b]=k;shift[k]=t;display[c]=k;
        }
        // Within a fixed class k = (i+j) mod n, row i identifies a cell.
        // An exchange contributes the two opposite movements of its ends.
        moves.resize(n);
        for(U q=0;q<exchanges;q++){
            int i,j;char d;
            require(bool(f>>d>>i>>j),"Missing exchange");
            require(0<=i&&i<n&&0<=j&&j<n,"Bad exchange");
            require((d=='R'&&j+1<n)||(d=='D'&&i+1<n),"Bad neighbor");
            int k=(i+j)%n,down=d=='D';
            moves[k].push_back(4*i+2*down);
            moves[(k+1)%n].push_back(4*(i+down)+2*down+1);
        }
        require(!(f>>extra)&&f.eof(),"Extra or unread data");
        vector<int> seen(n,-1);
        for(int k=0;k<n;k++)for(auto x:moves[k]){
            require(seen[x/4]!=k,"Overlapping exchanges");
            seen[x/4]=k;
        }
        row.resize(n);col.resize(n);
        for(int a=0;a<workers;a++)work.emplace_back(n);
        printf("%c%d layout and %llu disjoint exchanges checked.\n",kind,n,(unsigned long long)exchanges);
    }
    // Each slice starts in one cyclic class, so it contains at most one
    // value in each row and each column before exchanges. After a single
    // step at most three can land on a given line. At every flush the
    // largest possible partial total is 3 * 16384 * 2e14 < 2^64.
    void flush(Accum& a){
        lock_guard<mutex> l(addLock);
        for(int i=0;i<n;i++){
            row[i]+=a.row[i];col[i]+=a.col[i];
            a.row[i]=a.col[i]=0;
        }
        a.slices=0;
    }
    template<bool changed>
    void place(Accum& a,int k,int from,int len,U low,const uint32_t* p){
        // Read ranks in increasing order. Sum columns in their internal
        // order, and use the inverse display permutation on both diagonals.
        U d=0,e=0;
        for(int u=0;u<len;u++){
            int r=from+u;
            int z=r<(n+1)/2?2*r:2*(n-1-r)+1;
            int i=z-shift[k];if(i<0)i+=n;
            int j=k-i;if(j<0)j+=n;
            if constexpr(changed){
                switch(a.move[i]){
                    case 1:++j;break;case 2:--j;break;
                    case 3:++i;break;case 4:--i;break;
                }
            }
            U v=low+p[u];
            a.row[i]+=v;a.col[j]+=v;
            int c=display[j];
            if(i==c){if(v>UINT64_MAX-d){a.diag+=d;d=0;}d+=v;}
            if(i+c==n-1){if(v>UINT64_MAX-e){a.other+=e;e=0;}e+=v;}
        }
        a.diag+=d;a.other+=e;
    }
    void blockSlice(int id,int block,int from,int len,U low,const uint32_t* p){
        require(low+p[len-1]<=200000000000000ULL,"Prime exceeds partial-sum bound");
        if(block==0&&from==0)require(low+p[0]==(kind=='A'?1U:3U),"First element");
        if(block==n-1&&from+len==n)require(low+p[len-1]==last,"Last element");
        int k=inverse[block];
        auto& a=work[id];auto& list=moves[k];
        if(list.empty())place<false>(a,k,from,len,low,p);
        else{
            for(auto x:list)a.move[x/4]=(x%4)+1;
            place<true>(a,k,from,len,low,p);
            for(auto x:list)a.move[x/4]=0;
        }
        if(++a.slices==16384)flush(a);
        a.count+=len;
    }
    void finish(){
        wide d=0,e=0;U cells=0;
        for(auto& a:work){flush(a);d+=a.diag;e+=a.other;cells+=a.count;}
        require(cells==U(n)*n,"Wrong number of cells");
        for(int i=0;i<n;i++){
            if(row[i]!=wanted)throw runtime_error("Row "+to_string(i)+" gives "+digits(row[i]));
            if(col[i]!=wanted)throw runtime_error("Column "+to_string(display[i])+" gives "+digits(col[i]));
        }
        require(d==wanted&&e==wanted,"Diagonal sum");
        cout<<"VERIFIED "<<kind<<" "<<n<<" x "<<n<<", "<<cells<<" entries, "
            <<exchanges<<" disjoint swaps\nLargest prime "<<last
            <<"\nEvery row, column and both diagonals give "<<digits(wanted)
            <<"\nChecked "<<2*n+2<<" lines."<<endl;
    }
};
int main(int argc,char** argv){
    try{
        setbuf(stdout,nullptr);
        require(argc>=4,"Usage: parallel THREADS BITS FILE.msq [FILE.msq ...]");
        int workers=stoi(argv[1]),bits=stoi(argv[2]);
        require(workers>0&&workers<=24,"Invalid thread count");
        vector<unique_ptr<Verify>> files;vector<Verify*> jobs;
        for(int a=3;a<argc;a++){
            files.push_back(make_unique<Verify>(argv[a],workers));
            jobs.push_back(files.back().get());
        }
        segments::run(jobs,workers,bits);
        for(auto* j:jobs)j->finish();
    }catch(const exception& e){cerr<<"Check failed: "<<e.what()<<'\n';return 1;}
}
