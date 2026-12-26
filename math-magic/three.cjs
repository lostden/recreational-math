'use strict';
// Complete three-row cases of the June 2003 Math Magic problem
// https://erich-friedman.github.io/mathmagic/0603.html
// No packages needed. Run node three.cjs or node three.cjs --show
const assert=require('node:assert/strict');
const all=d=>Array.from({length:900},(_,i)=>100+i).filter(k=>k%d===0).map(String);
const gcd=(a,b)=>{while (b) [a,b]=[b,a%b];return a;};
function upper(w){
    for(let d=Math.floor(999/w);d>=1;d--){
        if(d%10===0)continue;
        const cols=all(d);
        if(cols.length<w)continue;
        // Each of the three digits of the final column must be a
        // possible units digit of a multiple of d.
        if(d%5===0 && !cols.some(x=>/^[05]+$/.test(x)))continue;
        // If d shares factors with 9, row sums must vanish modulo those.
        // Test every possible omission when zero or one columns are spare.
        const mod=Number(gcd(BigInt(d),9n));
        if(mod>1 && cols.length<=w+1){
            const sums=[0,1,2].map(i=>cols.reduce((s,c)=>s+Number(c[i]),0));
            const omitted=cols.length===w?['000']:cols;
            if(!omitted.some(s=>sums.every((x,i)=>(x-Number(s[i]))%mod===0)))continue;
        }
        return d;
    }
    return 0;
}
// The fixed seed only generates candidate witnesses. It is never used to
// exclude any d or to justify an upper bound.
let seed=20261225;
function rand(max){
    seed=(Math.imul(seed,1664525)+1013904223)>>>0;
    return Math.floor(seed*max/4294967296);
}
function witness(w,d){
    const items=all(d), ns=items.map(s=>[...s].map(Number)), L=ns.length;
    const perm=Array.from({length:L},(_,i)=>i);
    for(let t=0;t<250000;t++){
        for(let i=L-1;i>0;i--){
            const j=rand(i+1);
            [perm[i],perm[j]]=[perm[j],perm[i]];
        }
        if(items[perm[0]].includes('0'))continue;
        const rs=[0,0];
        for(let i=0;i<w-2;i++)for(let k=0;k<2;k++)
             rs[k]=(rs[k]*10+ns[perm[i]][k])%d;
        for(let a=w-2;a<L;a++) for(let b=w-2;b<L;b++){
            if(a===b)continue;
            if((rs[0]*100+ns[perm[a]][0]*10+ns[perm[b]][0])%d)continue;
            if((rs[1]*100+ns[perm[a]][1]*10+ns[perm[b]][1])%d)continue;
            const ids=perm.slice(0,w-2).concat([perm[a],perm[b]]);
            const sol=[0,1,2].map(i=>ids.map(j=>items[j][i]).join(''));
            if(new Set(sol).size===3)return sol;
        }
    }
    throw Error('No witness generated for 3x'+w+' at d='+d);
}
for(let w=11;w<=900;w++){
    const d=upper(w);
    assert(d>0);
    const rows=witness(w,d);
    assert.equal(rows.length,3);
    assert(rows.every(r=>r.length===w && /^[1-9][0-9]*$/.test(r)));
    const cols=[...rows[0]].map((_,j)=>rows.map(s=>s[j]).join(''));
    assert(cols.every(s=>s[0]!=='0'));
    const lines=cols.concat(rows);
    assert.equal(new Set(lines).size,w+3);
    assert.equal(lines.reduce((g,s)=>gcd(g,BigInt(s)),0n),BigInt(d));
    if(process.argv.includes('--show'))console.log(w,d,...rows);
    else if(process.argv.includes('--maxima'))console.log(w,d);
}
assert.equal(upper(901),0);
console.log('Verified all 890 three-row maxima from width 11 through 900.');
