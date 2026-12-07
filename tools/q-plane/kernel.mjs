// E07 internal kernel. Canonical rational pairs [BigInt numerator, positive BigInt denominator].
// Public modules retain their own input limits and status contracts.
export const own=(x,k)=>Object.prototype.hasOwnProperty.call(x,k);
export const plain=x=>x!==null&&typeof x==="object"&&(Object.getPrototypeOf(x)===Object.prototype||Object.getPrototypeOf(x)===null);
export const exact=(x,k)=>plain(x)&&Object.keys(x).length===k.length&&k.every(y=>own(x,y));
export function arr(x){
 if(!Array.isArray(x)||Object.keys(x).length!==x.length)return false;
 for(let i=0;i<x.length;i++)if(!own(x,i))return false;
 return true;
}
export const label=x=>typeof x==="string"&&x.length>0&&x.length<=256&&x.trim()===x;
export const labels=x=>arr(x)&&x.length>0&&x.every(label)&&new Set(x).size===x.length;
export const integer=(x,a,b)=>Number.isSafeInteger(x)&&x>=a&&x<=b;
export const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
export function freeze(x){if(x&&typeof x==="object"){Object.values(x).forEach(freeze);Object.freeze(x)}return x}
export const R=(status,body={})=>freeze({status,...body});
export const bad=(code,status="invalid")=>R(status,{code});
const abs=n=>n<0n?-n:n;
export function gcd(a,b){a=abs(a);b=abs(b);while(b)[a,b]=[b,a%b];return a}
export function rat(n,d=1n){if(d===0n)throw Error("zero denominator");if(d<0n){n=-n;d=-d}const g=gcd(n,d);return [n/g,d/g]}
export function parseRational(s,maxLength=Infinity){
 if(typeof s!=="string"||s.length>maxLength||! /^-?\d+(?:\/-?\d+)?$/.test(s))return null;
 const [a,b="1"]=s.split("/");if(BigInt(b)===0n)return null;return rat(BigInt(a),BigInt(b));
}
export const fmt=([n,d])=>d===1n?String(n):`${n}/${d}`;
export const add=(a,b)=>rat(a[0]*b[1]+b[0]*a[1],a[1]*b[1]);
export const neg=a=>[-a[0],a[1]];
export const sub=(a,b)=>add(a,neg(b));
export const mul=(a,b)=>rat(a[0]*b[0],a[1]*b[1]);
export const div=(a,b)=>rat(a[0]*b[1],a[1]*b[0]);
export const cmp=(a,b)=>{const z=a[0]*b[1]-b[0]*a[1];return z<0n?-1:z>0n?1:0};
export const min=(a,b)=>cmp(a,b)<=0?a:b;
export const max=(a,b)=>cmp(a,b)>=0?a:b;
export const sq=a=>mul(a,a);
export const floor=([n,d])=>n/d-(n<0n&&n%d!==0n?1n:0n);
export const ceil=([n,d])=>n/d+(n>0n&&n%d!==0n?1n:0n);
