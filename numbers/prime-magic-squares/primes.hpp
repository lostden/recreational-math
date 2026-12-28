// Odd primes in increasing order, for constructing the magic squares.
// A block of bits has one bit per odd number. The pattern of multiples
// of 3, 5, 7, 11 and 13 repeats every 15015 bits.
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <stdexcept>
#include <vector>
namespace first_primes {
using u64=uint64_t;
template<class Action>
void generate(u64 needed, Action take){
    if(!needed)return;
    constexpr unsigned period=3*5*7*11*13;
    constexpr unsigned span=1<<20,words=span/64;
    std::vector<u64> init(period+words),mask(words);
    for(unsigned i=0;i<period*64;i++){
        u64 p=2*i+1;
        if(!(p%3)||!(p%5)||!(p%7)||!(p%11)||!(p%13))init[i/64]|=u64(1)<<(i%64);
    }
    for(unsigned i=0;i<words;i++)init[period+i]=init[i];
    for(int p:{3,5,7,11,13}){
        take(u64(p));if(!--needed)return;
    }
    u64 limit=64*needed+4096;
    unsigned bound=unsigned(std::sqrt(double(limit)))+2;
    std::vector<bool> crossed(bound+1);
    std::vector<unsigned> small,offset;
    for(unsigned p=3;p<=bound;p+=2)if(!crossed[p]){
        if(p>=17)small.push_back(p);
        if(p<=bound/p)for(unsigned a=p*p;a<=bound;a+=p*2)crossed[a]=true;
    }
    for(u64 lo=0;lo*2<limit;lo+=span){
        std::memcpy(mask.data(),init.data()+(lo/64)%period,words*sizeof(u64));
        if(!lo)mask[0]|=1;
        while(offset.size()<small.size()){
            u64 p=small[offset.size()],index=p*p/2;
            if(index>=lo+span)break;
            offset.push_back(unsigned(index-lo));
        }
        for(unsigned k=0;k<offset.size();k++){
            unsigned p=small[k],a=offset[k];
            for(;a<span;a+=p)mask[a/64]|=u64(1)<<(a%64);
            offset[k]=a-span;
        }
        for(unsigned i=0;i<words;i++){
            u64 m=~mask[i];
            while(m){
                unsigned bit=__builtin_ctzll(m);
                take((lo+i*64+bit)*2+1);
                if(!--needed)return;
                m&=m-1;
            }
        }
    }
    throw std::runtime_error("Increase the sieve range");
}
}
