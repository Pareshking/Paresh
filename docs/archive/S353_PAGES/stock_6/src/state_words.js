// the words of every state, as the page puts them together: node state_words.js [query of the missing state]
const fs=require('fs'),T=f=>fs.readFileSync(__dirname+'/'+f,'utf8');global.location={search:process.argv[2]||''};
const src=T('theme.js').match(/^.*$/gm).join('\n');
const body='const and=a=>a.length>1?a.slice(0,-1).join(", ")+" and "+a.at(-1):a[0]||"";const DATA='+T('data.json')+';'+T('words.js')+';const STATES='+T('states.json')+';'+T('states.js')+';return{DATA,W,HUNDRED,PAID,MONEY,MIDDLE,RULES,STATE}';
console.log(JSON.stringify(new Function(body)()));
