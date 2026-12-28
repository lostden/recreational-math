// Count connected pieces with no repeated free heptomino.
// Manas Agarwal with OpenAI Codex. MIT license. C++20.
#include <cstdint>
#include <fstream>
#include <algorithm>
#include <array>
#include <chrono>
#include <iostream>
#include <map>
#include <stdexcept>
#include <vector>
#include <bitset>
#include <unordered_map>
#include <string>
using namespace std;
using Shape=basic_string<char16_t>;
using Seen=bitset<108>;
constexpr int W=80, D=12, pad=W*D+D;
const int step[]={1,W,-1,-W};
Shape canonical(const Shape& s){
    // Incoming coordinates are nonnegative. Minimize row-major
    // coordinates over rotations, reflections and translations.
    int top=W,left=W,bot=0,right=0;
    for(int i:s){
        top=min(top,i/W);left=min(left,i%W);
        bot=max(bot,i/W);right=max(right,i%W);
    }
    Shape answer;
    for(int o=0;o<8;o++){
        Shape t;
        t.reserve(s.size());
        for(int i:s){
            int y=o&1?bot-i/W:i/W-top;
            int x=o&2?right-i%W:i%W-left;
            t+=char16_t(o&4?x*W+y:y*W+x);
        }
        sort(t.begin(),t.end());
        if(o==0||t<answer)answer=t;
    }
    return answer;
}
struct Node{
    int id=-1;
    vector<pair<int,int>> next;
};
vector<Node> tree(1);
map<Shape,int> type;
void setup(){
    // All rooted translations and orientations, distinguished here.
    // Start at the origin, and adjoin any edge neighbor to reach size 7.
    map<Shape,int> a;
    a[Shape(1,char16_t(pad))]=0;
    for(int n=1;n<=6;n++){
        map<Shape,int> b;
        for(auto& [r,id]:a)for(int cell:r)for(int delta:step){
            int q=cell+delta;
            if(binary_search(r.begin(),r.end(),q))continue;
            Shape s=r;s+=char16_t(q);
            sort(s.begin(),s.end());
            b.emplace(s,0);
        }
        a.swap(b);
    }
    if(a.size()!=5320)throw runtime_error("rooted count");
    for(auto& [r,id]:a)type.emplace(canonical(r),0);
    int k=0;
    for(auto& [p,id]:type)id=k++;  // row-major lexicographic order
    for(auto& [r,id]:a){
        auto key=canonical(r);
        auto it=type.find(key);
        // Insert each embedding once. The order always gives every
        // cell after the first an earlier neighbor.
        Shape left=r;
        left.erase(left.find(char16_t(pad)),1);
        vector<int> order{pad};int v=0;
        while(!left.empty()){
            int q=-1;
            for(int u:order){
                for(int d:step)if(left.find(char16_t(u+d))!=Shape::npos){q=u+d;break;}
                if(q!=-1)break;
            }
            if(q==-1)throw runtime_error("disconnected");
            left.erase(left.find(char16_t(q)),1);
            order.push_back(q);
            int w=-1;
            for(auto edge:tree[v].next)if(edge.first==q-pad)w=edge.second;
            if(w==-1){
                w=int(tree.size());
                tree[v].next.emplace_back(q-pad,w);
                tree.emplace_back();
            }
            v=w;
        }
        if(tree[v].id!=-1)throw runtime_error("duplicate");
        tree[v].id=it->second;
    }
    if(type.size()!=108)throw runtime_error("types");
}
bool used[W*W];
bool check(int v,int root,Seen& m){
    int id=tree[v].id;
    if(id>=0){
        if(m[id])return false;
        m.set(id);
        return true;
    }
    for(auto [d,k]:tree[v].next)
        if(used[root+d]&&!check(k,root,m))return false;
    return true;
}
int main(){
    setup();
    ofstream out("pieces.dat",ios::binary);
    if(!out)throw runtime_error("create pieces.dat");
    auto time=chrono::steady_clock::now();
    unordered_map<Shape,Seen> cur;
    for(auto& [s,j]:type)cur[s].set(j);
    int sum=0;
    for(int n=7;!cur.empty();n++){
        if(n>=60)throw runtime_error("coordinate limit");
        unordered_map<Shape,Seen> after;
        int peak=0,ties=0;
        for(auto& [s,old]:cur){
            uint64_t row[3]={0,0,uint64_t(n)};
            for(int j=0;j<108;j++)if(old[j])row[j/64]|=uint64_t(1)<<(j%64);
            out.write(reinterpret_cast<const char*>(row),sizeof row);
            int p=int(old.count());
            if(p>peak){peak=p;ties=0;}
            if(p==peak)ties++;
            Shape a;
            for(int x:s){
                used[x+pad]=true;
                a+=char16_t(x+pad);
            }
            vector<int> frontier;
            for(int x:a)for(int d:step)if(!used[x+d])frontier.push_back(x+d);
            sort(frontier.begin(),frontier.end());
            frontier.erase(unique(frontier.begin(),frontier.end()),frontier.end());
            for(int q:frontier){
                Seen z=old;
                if(!check(0,q,z))continue;
                a+=char16_t(q);
                auto [loc,inserted]=after.emplace(canonical(a),z);
                if(!inserted&&loc->second!=z)throw runtime_error("inconsistent masks");
                a.pop_back();
            }
            for(int x:a)used[x]=false;
        }
        sum+=int(cur.size());
        cout<<n<<" "<<cur.size()<<" "<<peak<<" "<<ties<<" "<<sum<<" "
            <<chrono::duration<double>(chrono::steady_clock::now()-time).count()<<endl;
        cur.swap(after);
    }
    out.close();
    if(!out||sum!=3942974)throw runtime_error("piece count or write failure");
}
