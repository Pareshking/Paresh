// the settings of the built page, read outside the browser, and the raw step 2 files
const fs=require('fs'),vm=require('vm'),B=__dirname+'/../../bt_step2/data2/',rd=n=>JSON.parse(fs.readFileSync(B+n));
exports.f5=rd('5_sets_tries_luck.json');exports.f6=rd('6_settings.json');exports.f4=rd('4_rolling_and_days.json');exports.f2=rd('2_periods.json');exports.f1=rd('1_growth.json');exports.f7=rd('7_dividends_and_index_tax.json');
const src=fs.readFileSync(__dirname+'/own_settings.js','utf8'),MW={'1':'one month','3':'three months','6':'six months','9':'nine months','12':'twelve months','1-3':'1-3','3-6':'3-6','3-6-9':'3-6-9','6-12':'6-12','all equal':'all'};
const c={MW,MON:[],num:n=>n,cap:s=>s[0].toUpperCase()+s.slice(1),ord:n=>n+'th',monOf:i=>''+i,setName:s=>s};vm.createContext(c);vm.runInContext(src+';this.M={SX,RS,TESTED,GR}',c);Object.assign(exports,c.M);
