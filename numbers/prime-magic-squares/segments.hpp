// Independent integer intervals are sieved concurrently with primesieve.
// Only the starting rank of each interval needs to be assigned in order.
// Virtual rank zero is the number 1. Rank one is 3, rank two is 5, etc.
#pragma once
#include <primesieve.hpp>
#include <algorithm>
#include <atomic>
#include <chrono>
#include <condition_variable>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <exception>
#include <mutex>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>
namespace segments {
using U=uint64_t;
using wide=__int128;
inline std::string digits(wide n){
    if(!n)return "0";
    bool negative=n<0;if(negative)n=-n;
    std::string v;
    while(n){v.push_back('0'+int(n%10));n/=10;}
    if(negative)v.push_back('-');
    std::reverse(v.begin(),v.end());return v;
}
inline wide parse(const std::string& s){
    wide n=0;
    if(s.empty()||s.size()>36)throw std::runtime_error("Decimal field");
    for(char c:s){
        if(c<'0'||c>'9')throw std::runtime_error("Decimal field");
        n=n*10+c-'0';
    }
    return n;
}
template<class Job>
void run(std::vector<Job*>& jobs,int workers,int bits){
    if(workers<1||workers>24||bits<20||bits>30)throw std::runtime_error("Worker or segment argument");
    U interval=U(1)<<bits,need=0,assigned=0,current=0;
    std::atomic<U> next{0},done{0};
    std::atomic<bool> stop{false};
    std::mutex gate,output;
    std::condition_variable ready;
    std::exception_ptr error;
    for(auto* j:jobs)need=std::max(need,j->endRank());
    auto t0=std::chrono::steady_clock::now();
    auto runWorker=[&](int id){
        try{
            std::vector<uint32_t> off;
            off.reserve(interval/19);
            primesieve::iterator it;
            while(!stop.load()){
                U index=next++,lo=index*interval,high=lo+interval;
                off.clear();
                if(!index)off.push_back(1);
                it.jump_to(std::max<U>(3,lo),high);
                for(;;){
                    U q=it.next_prime();
                    if(q>=high)break;
                    off.push_back(uint32_t(q-lo));
                }
                U first;
                {
                    std::unique_lock<std::mutex> lock(gate);
                    ready.wait(lock,[&]{return index==current||stop.load();});
                    if(stop.load())break;
                    first=assigned;
                    assigned+=off.size();
                    current++;
                    if(assigned>=need)stop.store(true);
                }
                ready.notify_all();
                for(auto* j:jobs){
                    U start=j->beginRank();
                    U a=std::max(first,start);
                    U b=std::min<U>(first+off.size(),j->endRank());
                    if(a>=b)continue;
                    while(a<b){
                        U rank=a-start;
                        int group=int(rank/j->n),from=int(rank%j->n);
                        int cnt=int(std::min<U>(b-a,j->n-from));
                        j->blockSlice(id,group,from,cnt,lo,off.data()+(a-first));
                        a+=cnt;
                    }
                }
                U step=std::min<U>(off.size(),need-first);
                U num=done.fetch_add(step);
                if((num*100)/need!=((num+step)*100)/need){
                    std::lock_guard<std::mutex> lock(output);
                    double dt=std::chrono::duration<double>(std::chrono::steady_clock::now()-t0).count();
                    printf("Processed %llu of %llu ranks in %.2fs, %.2f million/s\n",
                           (unsigned long long)(num+step),(unsigned long long)need,dt,(num+step)/(1.e6*dt));
                }
            }
        }catch(...){
            std::lock_guard<std::mutex> lock(gate);
            if(!error)error=std::current_exception();
            stop.store(true);ready.notify_all();
        }
    };
    std::vector<std::thread> pool;
    for(int id=0;id<workers;id++)pool.emplace_back(runWorker,id);
    for(auto& t:pool)t.join();
    if(error)std::rethrow_exception(error);
    if(done!=need)throw std::runtime_error("Missing segment");
}
}
