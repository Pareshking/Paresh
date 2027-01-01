// what the line of the card must say, from the second count (ahead5.py -> tmp/ever.json); used by check_figures.js and check_ever.js. Gives back the pairs [what, page, right]
const fs=require('fs'),path=require('path'),E=JSON.parse(fs.readFileSync(path.join(__dirname,'../tmp/ever.json'),'utf8')),WHY=JSON.parse(fs.readFileSync(path.join(__dirname,'highs.json'),'utf8')),MO='January February March April May June July August September October November December'.split(' ');
module.exports=(s,text,sess)=>{const [n1,n3,T,d,m,day]=E[s],t=(text||'').replace(/\u00a0/g,' '),a=/^New one-year highs: (.*?)\. Highest ever: (.*)$/.exec(t)||[,'',''],out=[],p=(w,x,y)=>out.push([w,String(x),String(y)]);
  const c=/^(none|\d+) in the last month, (\d+) in three$/.exec(a[1]);
  if(n3==null)p('new highs, too young',a[1],`counted once it has 126 closes; it has ${sess}`);else if(n3===0)p('new highs, none',a[1],'none in the last three months');else{p('new highs in a month',c?.[1],n1||'none');p('new highs in three',c?.[2],n3)}
  if(day){const x=/^\u20b9([\d,.]+) on (\d+) (\w+) (\d{4})\.$/.exec(a[2]);const v=x?+x[1].replace(/,/g,''):NaN;p('highest ever',Math.abs(v-T)<=(T>=100?.5:.005)+.0101,true);p('its day',x?`${x[4]}-${String(MO.indexOf(x[3])+1).padStart(2,'0')}-${x[2].padStart(2,'0')}`:a[2],d)}
  else if(WHY[s][2]==='day')p('not certain, the day',a[2],'not certain, as our records do not agree on it.');else p('not certain, the beginning',a[2],`not certain. Our closes of it begin in ${MO[+m.slice(5)-1]} ${m.slice(0,4)}, and it may have stood higher before.`);
  return out};module.exports.E=E;
