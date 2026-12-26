'use strict';
// Self-contained exact checks of all two-row grids of widths 11 through 90.
// Original question: https://erich-friedman.github.io/mathmagic/0603.html
const assert=require('node:assert/strict');
const gcd=(a,b)=>{while(b)[a,b]=[b,a%b];return a;};
function upper(w) {
    for (let d=Math.floor(99/w);d>=1;d--)
        if (Math.floor(99/d)-Math.floor(9/d)>=w) return d;
    return 0;
}
function grid(w,d) {
    if (d===7) return w===12
        ? [91,35,56,21,14,84,42,28,63,70,77,98]
        : [56,63,21,70,91,42,35,84,77,98,14,28,49];
    const [start,...end]={
        1:[12],2:[12,20],3:[12],4:[32,16,20],
        5:[15,50],6:[12,42],8:[32,16,24,80]
    }[d];
    const omit=d===3?[30,33,36,60,63,66,90].slice(0,30-w):
               d===6&&w===14?[30]:[];
    const a=[start];
    for(let k=10;k<=99 && a.length+end.length<w;k++)
        if(k%d===0 && k!==start && !end.includes(k) && !omit.includes(k))a.push(k);
    return a.concat(end);
}
for(let w=11;w<=90;w++){
    const d=upper(w), cols=grid(w,d).map(String);
    assert.equal(cols.length,w);
    assert(cols.every(c=>/^[1-9][0-9]$/.test(c)));
    const rows=[0,1].map(i=>cols.map(c=>c[i]).join(''));
    assert(rows.every(r=>r[0]!=='0'));
    const lines=cols.concat(rows);
    assert.equal(new Set(lines).size,w+2);
    assert.equal(lines.reduce((g,s)=>gcd(g,BigInt(s)),0n),BigInt(d));
    if(process.argv.includes('--show'))console.log(w,d,...rows);
}
assert.equal(upper(91),0);
console.log('Verified all 80 two-row maxima from width 11 through 90.');
