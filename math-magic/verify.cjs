/*
  Exact finite checks for the June 2003 Math Magic problem
  https://erich-friedman.github.io/mathmagic/0603.html

  Node.js 18 or newer. Keep this script in the same folder as results.json.
  node verify.cjs               check each witness and prove optimality
  node verify.cjs --witnesses   just check the listed grids
  node verify.cjs 4x5 4x6       restrict either mode to specified dimensions

  Upper bound: for h<w, w distinct h-digit columns are positive multiples
  of d, so w*d <= 10^h-1. For h=w use 2*w since all lines have h digits.
  A multiple of 10 forces a zero last column and is always excluded.
  Each search tries all remaining d in descending order, stopping at the
  first witness. If no witness matches or a search limit is reached, an
  exception is raised. See page 2 of the accompanying note for the search methods.
*/
'use strict';
const assert=require('node:assert/strict');
// Search by row multiples. The test for the existence of a valid column
// extending prefix x is ceil(x*10^k/d)*d < (x+1)*10^k.
// The boolean table for 2-digit prefixes avoids most of those divisions.
function searchRows(h,w,low=1,high=Math.floor((10**h-1)/(h===w?2*w:w))){
    assert(w===h+1||w===h);
    let ok2=new Uint8Array(100), prefix=Array.from({length:h+1},()=>new Int32Array(w));
    for(let d=high;d>=low;d--){
        if(d%10===0)continue;
        const cr=10**(h-1), c0=Math.ceil(cr/d), c1=Math.ceil(10*cr/d);
        if(c1-c0<(h===w?2*w:w))continue;
        ok2.fill(0);
        for(let k=c0;k<c1;k++)ok2[Math.floor(k*d/(cr/10))]=1;
        const rr=10**(w-1), r0=Math.ceil(rr/d), r1=Math.ceil(10*rr/d);
        const rows=new Int32Array(r1-r0), dig=new Uint8Array(w*rows.length),first=[];
        for(let i=0;i<rows.length;i++){
            let x=rows[i]=(i+r0)*d,leading=true;
            for(let j=w-1;j>=0;j--){
                let digit=x%10;dig[i*w+j]=digit;
                if(!digit)leading=false;
                x=(x-digit)/10;
            }
            if(leading)first.push(i);
        }
        const used=new Uint8Array(rows.length), choice=[];
        function rec(depth){
            if(depth===h){
                const rs=choice.map(i=>rows[i]);
                if(new Set(rs.concat([...prefix[h]])).size===w+h)return rs;
                return;
            }
            const prev=prefix[depth], curr=prefix[depth+1], mult=10**(h-depth-1);
            outer:for(let i=0;i<rows.length;i++){
                if(used[i])continue;
                for(let j=0;j<w;j++){
                    const x=curr[j]=prev[j]*10+dig[i*w+j];
                    if(depth===1 ? !ok2[x] : Math.ceil(x*mult/d)*d>=(x+1)*mult)continue outer;
                }
                used[i]=1;choice.push(i);
                let sol=rec(depth+1);
                if(sol)return sol;
                used[i]=0;choice.pop();
            }
        }
        for(let i of first){
            for(let j=0;j<w;j++)prefix[1][j]=dig[i*w+j];
            used[i]=1;choice[0]=i;
            let sol=rec(1);
            if(sol)return {h,w,d,sol};
            used[i]=0;
        }
    }
}

// For wider cases, match disjoint partial column sequences on row residues.


function searchColumns(h,w,minD=1){
    if(!(h<w && w<=15 && h<=7)) throw Error('Unexpected dimensions');
    const high=10**h, low=high/10;
    for (let d=Math.floor((high-1)/w);d>=minD;d--){
       if(d%10===0)continue;
       let columns=[];
       for(let c=Math.ceil(low/d)*d;c<high;c+=d)columns.push(String(c));
       const k=columns.length;
       if(k<w || !columns.some(x=>!x.includes('0')))continue;
       if(k>30)throw Error('Too many columns d='+d);
       const cut=w>>1, scale=10**(w-cut);
       const groups=new Map(), stack=Array(w),rows=Array.from({length:w+1},()=>new Int32Array(h));
       let dig=columns.map(s=>Array.from(s,Number)), leading=columns.map(s=>!s.includes('0'));
       function rec(pos,mask,head){
           if(pos===(head?cut:w)){
              let key=0;
              for(let i=0;i<h-1;i++){
                 const residue=head ? rows[pos][i]*scale%d : (d-rows[pos][i]%d)%d;
                 key=(key*15731+residue)|0;
              }
              let slot=groups.get(key);
              if(head){
                 groups.set(key,{mask,head:stack.slice(0,cut),next:slot});
              }else{
                 while(slot){
                     if(!(slot.mask&mask)){
                        let cs=slot.head.concat(stack.slice(cut)), rs=[];
                        for(let i=0;i<h;i++){
                           let r=cs.map(c=>columns[c][i]).join('');
                           if(Number(r)%d || rs.includes(r))break;
                           rs.push(r);
                        }
                        if(rs.length===h && new Set(rs.concat(cs.map(c=>columns[c]))).size===h+w)return rs;
                     }
                     slot=slot.next;
                 }
              }
              return null;
           }
           const prev=(pos===cut?rows[0]:rows[pos]), curr=rows[pos+1];
           for(let j=0;j<k;j++){
              if((mask&(1<<j))||(!pos&&!leading[j]))continue;
              for(let i=0;i<h-1;i++)curr[i]=prev[i]*10+dig[j][i];
              stack[pos]=j;
              let sol=rec(pos+1,mask|(1<<j),head);
              if(sol)return sol;
           }
       }
       rec(0,0,true);
       let sol=rec(cut,0,false);
       if(sol)return {h,w,d,sol};
    }
}

const cases = require('./results.json');
const args = process.argv.slice(2);
const selected = args.filter(s=>s!=='--witnesses');
const gcd = (a,b) => { while (b) [a,b]=[b,a%b]; return a; };
function check({h,w,d,sol}) {
    const rows=sol.map(String);
    assert.equal(rows.length,h);
    assert(rows.every(s=>s.length===w && /^[1-9][0-9]*$/.test(s)));
    const cols=[...rows[0]].map((_,j)=>rows.map(s=>s[j]).join(''));
    assert(cols.every(s=>s[0]!=='0'));
    assert.equal(new Set(rows.concat(cols)).size,h+w);
    assert.equal(rows.concat(cols).reduce((g,s)=>gcd(g,BigInt(s)),0n),BigInt(d));
}
for (const name of selected) assert(cases.some(({h,w})=>name===h+'x'+w),'Unknown dimensions '+name);
for (const c of cases) {
    const {h,w,d}=c, name=h+'x'+w;
    if (selected.length && !selected.includes(name)) continue;
    assert(2<=h && h<=7 && h<=w && w<=10);
    check(c);
    if (args.includes('--witnesses')) {
        console.log('Valid witness',name,d);
        continue;
    }
    const search=w===h || (h>=5 && w===h+1)?searchRows:searchColumns;
    const result=search(h,w,d);
    assert(result, 'Search did not recover a witness for '+name);
    assert.equal(result.d,d);
    check(result);
    console.log('Proved maximum',name,d);
}
