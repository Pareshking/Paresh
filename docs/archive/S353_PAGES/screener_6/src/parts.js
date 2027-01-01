// parts.js : check_figures.js in its four parts, two side by side; used by spoil.js and otherday.js. Gives back the sums and every line that differs.
// PARTS=1,3 or PARTS=2,4 in the environment runs one pair only and keeps it: the second call adds both up (each call under two minutes).
const {spawn}=require('child_process'),path=require('path'),fs=require('fs');
module.exports=async(page,rows,out)=>{const one=i=>new Promise(done=>{fs.writeFileSync(out+i,'');const c=spawn('node',[path.join(__dirname,'check_figures.js'),page,...(rows?[rows]:[])],{env:{...process.env,PART:''+i,OUT:out,SHOW:'0'}});let t='';c.stdout.on('data',d=>t+=d);c.stderr.on('data',d=>t+=d);c.on('close',()=>{fs.writeFileSync(out+i+'.log',t);done()})});
  for(const pair of (process.env.PARTS||'1,3;2,4').split(';'))await Promise.all(pair.split(',').map(one));
  const rd=f=>fs.existsSync(f)?fs.readFileSync(f,'utf8'):'',a=[1,2,3,4].map(i=>rd(out+i+'.log')),n=a.map(t=>t.match(/(\d+) figures compared, (\d+) differ/)),sum=k=>n.reduce((s,m)=>s+(m?+m[k]:0),0);
  return{ran:n.every(Boolean),n:sum(1),bad:sum(2),lines:[1,2,3,4].map(i=>rd(out+i)).join('\n'),err:a.filter((t,i)=>!n[i]).join('\n').slice(0,600)}};
