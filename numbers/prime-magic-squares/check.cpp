// Independent decoder and verifier. Manas Agarwal with OpenAI Codex.
// Compile: c++ -std=c++17 -O3 check.cpp -o check
// Run:     ./check B22359.msq
// Export:  ./check B22359.msq square.csv
// Sample:  ./check B22359.msq rows.csv 0 5
// Optional last two arguments are the zero-based first row and row count.
// The default check streams the entire square. A CSV export also uses
// 8 * order * requested_rows bytes for the output buffer.
#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
using U=uint64_t;
// Two decimal limbs keep this checker portable even when a sum exceeds
// 64 bits. Every addend is below 2 * 10^14, far smaller than radix.
struct Total {
    static constexpr U radix=1000000000000000000ULL;
    U hi=0,lo=0;
    void operator+=(U v){
        lo+=v;
        if(lo>=radix){lo-=radix;hi++;}
    }
    string decimal()const{
        if(!hi)return to_string(lo);
        return to_string(hi)+to_string(radix+lo).substr(1);
    }
};
static void insist(bool ok,const string& message){
    if(!ok)throw runtime_error(message);
}
// Independent segmented Eratosthenes sieve. Each entry is an odd integer.
// The marking position of each prime starts at its square.
template<class Action> void oddPrimes(U last,Action consume){
    unsigned root=unsigned(sqrt((long double)last));
    while(U(root+1)*(root+1)<=last)root++;
    while(U(root)*root>last)root--;
    vector<unsigned char> composite(root+1);
    vector<unsigned> p;
    vector<U> next;
    for(unsigned d=2;d<=root;d++){
        if(composite[d])continue;
        if(d>2){p.push_back(d);next.push_back(U(d)*d/2);}
        if(d<=root/d)for(unsigned k=d*d;k<=root;k+=d)composite[k]=1;
    }
    constexpr unsigned N=1<<18;
    vector<unsigned char> crossed(N);
    for(U first=1;2*first+1<=last;first+=N){
        unsigned len=unsigned(min<U>(N,(last+1)/2-first));
        fill(crossed.begin(),crossed.begin()+len,0);
        for(size_t a=0;a<p.size()&&U(p[a])*p[a]/2<first+len;a++){
            unsigned j=unsigned(next[a]-first);
            for(;j<len;j+=p[a])crossed[j]=1;
            next[a]=first+j;
        }
        for(unsigned k=0;k<len;k++)if(!crossed[k])consume(2*(first+k)+1);
    }
}
int main(int argc,char** argv){
    auto start=chrono::steady_clock::now();
    try{
        if(argc!=2&&argc!=3&&argc!=5){
            cerr<<"Usage: check FILE.msq [FILE.csv [first_row row_count]]\n";return 1;
        }
        ifstream file(argv[1]);
        string signature,target;char kind;int n;U last,swaps;
        insist(bool(file>>signature>>kind>>n>>last>>target>>swaps),"Header");
        insist(signature=="MSQ1"&&(kind=='A'||kind=='B'),"Type");
        insist(n>0&&n<=2000000&&last>2&&last%2==1&&last<200000000000000ULL,"Range");
        insist(swaps<=U(n)*n/2,"Too many swaps");
        vector<int> blockOfRank(n,-1),shift(n),display(n,-1);
        for(int k=0;k<n;k++){
            int b,s,c;
            insist(bool(file>>b>>s>>c),"Layout");
            insist(b>=0&&b<n&&blockOfRank[b]<0,"Repeated or invalid prime block");
            insist(c>=0&&c<n&&display[c]<0,"Repeated or invalid column");
            insist(s>=0&&s<n,"Offset");
            blockOfRank[b]=k;shift[k]=s;display[c]=k;
        }
        // A cell in cyclic diagonal k is uniquely identified by its row.
        vector<vector<pair<int,int>>> routes(n);
        for(U u=0;u<swaps;u++){
            int i,j;char dir;
            insist(bool(file>>dir>>i>>j),"Incomplete exchange");
            insist(i>=0&&i<n&&j>=0&&j<n,"Exchange outside square");
            insist((dir=='R'&&j+1<n)||(dir=='D'&&i+1<n),"Invalid exchange");
            int dy=dir=='D',k=(i+j)%n;
            routes[k].push_back({i,dy?2:1});
            routes[(k+1)%n].push_back({i+dy,dy?-2:-1});
        }
        string extra;
        insist(!(file>>extra)&&file.eof(),"Unexpected trailing data");
        int firstRow=0,rowsToPrint=0;
        if(argc>=3){
            insist(string(argv[1])!=argv[2],"Choose a different output file");
            firstRow=argc==5?stoi(argv[3]):0;
            rowsToPrint=argc==5?stoi(argv[4]):n;
            insist(firstRow>=0&&firstRow<n&&rowsToPrint>0&&rowsToPrint<=n-firstRow,"Output rows");
        }
        vector<U> output(size_t(rowsToPrint)*n);
        vector<Total> row(n),col(n);
        vector<signed char> route(n);
        U count=0,mostRecent=0;
        Total mainDiag,otherDiag;
        int q=0,r=0,k=-1;
        auto place=[&](U value){
            if(!r){
                if(q==n)throw runtime_error("More than n squared values");
                k=blockOfRank[q++];
                fill(route.begin(),route.end(),0);
                for(auto [i,t]:routes[k]){
                    if(route[i])throw runtime_error("Overlapping exchanges");
                    route[i]=(signed char)t;
                }
            }
            // Inverse of 0,n-1,1,n-2,... for the within-block rank r.
            int z=r<(n+1)/2?2*r:2*(n-1-r)+1;
            int i=z-shift[k];if(i<0)i+=n;
            int j=k-i;if(j<0)j+=n;
            int move=route[i];
            if(move==2)i++;
            if(move==-2)i--;
            if(move==1)j++;
            if(move==-1)j--;
            int y=display[j];
            row[i]+=value;col[y]+=value;
            if(i==y)mainDiag+=value;
            if(i+y==n-1)otherDiag+=value;
            if(i>=firstRow&&i-firstRow<rowsToPrint)output[size_t(i-firstRow)*n+y]=value;
            count++;mostRecent=value;
            if(++r==n){
                r=0;
                if(n>=20000&&q%(n/5)==0)cout<<"Processed "<<count<<" cells"<<endl;
            }
        };
        if(kind=='A')place(1);
        oddPrimes(last,place);
        insist(count==U(n)*n&&q==n&&r==0&&mostRecent==last,"Entry count or last prime");
        for(int i=0;i<n;i++){
            if(row[i].decimal()!=target)throw runtime_error("Row "+to_string(i)+" gives "+row[i].decimal());
            if(col[i].decimal()!=target)throw runtime_error("Column "+to_string(i)+" gives "+col[i].decimal());
        }
        insist(mainDiag.decimal()==target&&otherDiag.decimal()==target,"Diagonal sum");
        cout<<"VERIFIED "<<kind<<" "<<n<<" x "<<n<<", "<<count<<" entries, "
            <<swaps<<" disjoint swaps\nLargest prime "<<last
            <<"\nEvery row, column and both diagonals give "<<target
            <<"\nChecked "<<2*n+2<<" lines in "
            <<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<" seconds."<<endl;
        if(rowsToPrint){
            ofstream out(argv[2]);
            insist(bool(out),"Cannot open output");
            for(int a=0;a<rowsToPrint;a++){
                for(int b=0;b<n;b++){
                    if(b)out<<',';
                    out<<output[size_t(a)*n+b];
                }
                out<<'\n';
            }
            out.close();insist(bool(out),"CSV write");
        }
    }catch(const exception& e){
        cerr<<"Check failed: "<<e.what()<<'\n';return 1;
    }
}
