// Builds dashboard.html: one file, no network. Every figure comes from the facts files; none is typed here.
// Order of trust: facts_e.json, facts_d.json, facts_v2.json, round two, round one. Later spread wins.
const fs=require('fs'),path=require('path');
const here=__dirname,out=path.join(here,'..','dashboard.html'),W=path.join(here,'../../..');
const read=p=>{const own=path.join(here,'../facts',path.basename(p));return JSON.parse(fs.readFileSync(fs.existsSync(own)?own:path.join(W,p),'utf8'))};
const A=read('work/statistician/approved_facts.json'),B=read('work/statistician2/approved_facts_round2.json'),C=read('work/coordinator/facts_v2.json'),N=read('stage4/facts_d.json'),E=read('stage6/facts_e.json'),G=read('stage6/facts_f.json'),H=read('stage6/facts_h.json'),DEPTH=read('stage4/depth_rows.json'),FIX=JSON.parse(fs.readFileSync(path.join(here,'fixes.json'),'utf8')),SEC=JSON.parse(fs.readFileSync(path.join(here,'sectors.json'),'utf8'));
const F=Object.fromEntries([...A.facts,...B.facts,...C.facts,...N.facts,...E.facts,...G.facts,...H.facts].map(f=>[f.id,f]));
const S=(id,k)=>k?F[id].series[k]:F[id].series, V=id=>F[id].values;
const col=(s,names)=>{const ix=names.map(n=>{const i=s.columns.indexOf(n);if(i<0)throw Error('no column '+n);return i});return s.rows.map(r=>ix.map(i=>r[i]))};
const by=(s,names)=>Object.fromEntries(col(s,names).map(r=>[r[0],r.slice(1)]));
const NAMES={SIGMAADV:'Sigma Advanced Systems',SBC:'SBC Exports',GCSL:'Gretex Corporate Services',SHUKRAMED:'Shukra Medtech',AEROPLANE:'Amir Chand Jagdish Kumar Exports',KABRAEXTRU:'Kabra Extrusion',ALIVUS:'Alivus Life Sciences',HMAAGRO:'HMA Agro Industries',SPECTRUM:'Spectrum Electrical Industries',RATNAVEER:'Ratnaveer Precision Engineering',WELSPUNLIV:'Welspun Living',SONACOMS:'Sona BLW Precision Forgings',THELEELA:'Leela Palaces Hotels & Resorts',MBAPL:'Madhya Bharat Agro Products',ABDL:'Allied Blenders and Distillers',TFCILTD:'Tourism Finance Corporation of India',PVRINOX:'PVR Inox'};
/* short names for the pictures */
const SHORT={SAILIFE:'Sai Life',LAURUSLABS:'Laurus',PGIL:'Pearl Global',SANSERA:'Sansera',ATHERENERG:'Ather',DIVISLAB:'Divi\u2019s',SONACOMS:'Sona BLW',THELEELA:'Leela',GREAVESCOT:'Greaves',SHREEJISPG:'Shreeji',ANANDRATHI:'Anand Rathi',MBAPL:'Madhya Bharat',PVRINOX:'PVR Inox',KOTAKBANK:'Kotak',ABDL:'Allied Blenders',GLAND:'Gland',CUPID:'Cupid',SIGMAADV:'Sigma',WELSPUNLIV:'Welspun',SHYAMMETL:'Shyam Metalics',KRISHANA:'Krishana',KPL:'Kwality Pharma',SSWL:'Steel Strips',TFCILTD:'Tourism Finance',FILATEX:'Filatex',RAYMOND:'Raymond',SETL:'Standard Eng.',SBC:'SBC Exports',BLISSGVS:'Bliss GVS',AEROPLANE:'Amir Chand',KABRAEXTRU:'Kabra',ALIVUS:'Alivus',NITINSPIN:'Nitin Spinners',GCSL:'Gretex',RPEL:'Raghav',SHUKRAMED:'Shukra',ORIENTHOT:'Oriental Hotels',HMAAGRO:'HMA Agro',KDDL:'KDDL',SPECTRUM:'Spectrum',RATNAVEER:'Ratnaveer'};
const tidy=(s,n)=>(NAMES[s]||n.replace(/\s+(Ltd\.?|Limited)$/i,'')).replace(/'/g,'\u2019');
const SECT={'Automobile and Auto Components':'Automobiles','Fast Moving Consumer Goods':'Everyday consumer goods','Media Entertainment & Publication':'Media','Process Industries':'Process industries'};
const RULE={'\u221220% line':'price','rank buffer':'place','200D EMA':'average'};
const shape=V('other_lists_shape'),omon=V('other_lists_months'),use=N.rulings.find(r=>r.id==='a_this_month').use;
const holdings=k=>{
  const chk=by(S('selling_check',k),['symbol','name','industry','below_52w_high_pct','weight_now_pct']);
  const bead=by(S('twenty_beads_three_questions',k),['symbol','move_pct','bought_1_december','traded_a_day_rs_crore','days_stuck_since_1_december']);
  const co=by(S('behind_the_20_prices',k),['symbol','across_profit_vs_year_ago_pct','draw','up_price_to_yearly_profit','profit_year_ago_rs_crore','profit_latest_quarter_rs_crore','without_other_income_year_ago_rs_crore','without_other_income_latest_rs_crore']);
  return col(S('places_and_nearest_rule',k),['symbol','place_24_sep','place_23_nov','place_24_dec','nearest_rule','status']).map(([s,a,b,c,near,st])=>{
    const m=/^(.+?) \u00b7 ([\u2212-]?)([\d.]+)(%| places)$/.exec(near);if(!m||!RULE[m[1]])throw Error('rule '+near);
    const q=chk[s],own=k==='smaller_companies'?SEC.of_each_share[s]:q[1];if(!own||!SHORT[s])throw Error('name or sector '+s);
    return{s,n:tidy(s,q[0]),z:SHORT[s],i:SECT[own]||own,hi:q[2],w:q[3],c:bead[s][0],nw:bead[s][1],t:bead[s][2],k:bead[s][3],g:co[s][0],dr:co[s][1],pe:co[s][2],pa:co[s][3],pq:co[s][4],xa:co[s][5],xq:co[s][6],p:[a,b,c],rule:RULE[m[1]],room:(m[2]?-1:1)*Number(m[3]),st}});
};
const five=V('five_momentum_indices'),rec=V('record_by_month'),yard=V('fair_yardstick_other_lists');
const M50='Nifty500 Momentum 50';
const row=(k,l,a,b,f,from,done)=>({k,l,a,b,r:f.range,m:f[M50],...(from&&{from}),...(done&&{done:1})});
const U=k=>use[k],dec=k=>row('month','December so far',U(k).list_december_pct,U(k).nifty_500_december_pct,five.december_from_30_nov),since=(k,f,from)=>row('since','',U(k).list_since_start_pct,U(k).nifty_500_since_start_pct,f,from);
const RES={
  total_market:[since('total_market',five.since_30_september,'2026-09-30'),dec('total_market'),row('month','November',...rec.november,five.november,null,1),row('month','October',...rec.october,five.october,null,1)],
  nifty_1000:[since('nifty_1000',five.since_2_november,'2026-11-02'),dec('nifty_1000'),row('month','November',...omon.nifty_1000.november_from_2_nov,five.november_from_2_nov_close,'2026-11-02',1)],
  smaller_companies:[since('smaller_companies',five.since_1_october,'2026-10-01'),dec('smaller_companies'),row('month','November',...omon.smaller_companies.november,five.november,null,1),row('month','October',...omon.smaller_companies.october_from_1_oct,five.october_from_1_oct_close,'2026-10-01',1)]
};
const small=V('list_is_small_companies'),SZ={'Nifty 50':'50 largest','Next 50':'Next 50','Midcap 150':'150 middle-sized','Smallcap 250':'250 small','Microcap 250':'250 micro'};
const nowW={total_market:Object.fromEntries(S('list_is_small_companies','by_size').rows.map(r=>[SZ[r[0]].toLowerCase(),r[1]])),nifty_1000:Object.fromEntries(Object.entries(shape.nifty_1000.size_pct).map(([k,v])=>[k.toLowerCase().replace('250 smaller still','smaller still'),v]))};
/* sizes: both sides from the list's first trades, 1 October (exact), or 2 November; never one side from each start */
const SAME=S('list_by_size_same_start'),SZT={total_market:[SAME.total_market_exact_from_1_october,'2026-10-01'],nifty_1000:[SAME.nifty_1000,'2026-11-02'],smaller_companies:[SAME.smaller_companies_index_side,'2026-10-01']};
const sizes=k=>{const[t,since]=SZT[k];if(k==='smaller_companies')return{since,rows:col(t,['size','market_money_pct_24_dec','size_index_move_pct']).map(([n,m,i])=>({n,m,i}))};
  return{since,rows:col(t,['size','market_money_pct_24_dec','size_index_move_pct','list_shares_now','list_money_pct_average','list_own_shares_move_pct','points_added_to_list','single_share']).map(([n,m,i,c,avg,own,pts,one])=>({n,m,i,c,avg,own,pts,one:one&&one.replace(/'/g,'\u2019'),now:nowW[k][n]??(()=>{throw Error('size '+n)})()}))}};
const health=V('healthcare_weight');
const list=k=>({start:RES[k][0].from,line:col(S('live_after_costs',k),['date','list','nifty_500']),use:U(k),res:RES[k],avg:yard[k].average_share_in_its_pool,fails:V('selling_check')[k],h:holdings(k),
  steps:col(S('december_in_steps',k),['symbol','points','from','to']),stepv:{...V('december_in_steps')[k],rest_say:/Everything else added (\d+\.\d)/.exec(V('december_in_steps')[k].sentence||'')?.[1]},soldn:+/^(\d+) shares sold/.exec(col(S('december_in_steps',k),['symbol','name']).find(r=>r[0]==='SOLD')[1])[1],
  bead:V('twenty_beads_three_questions')[k],back:V('behind_the_20_prices')[k],dear:V('list_is_expensive_each_list')[k],sizes:sizes(k),ways:V('market_ways_same_start')[k],
  sector:k==='total_market'?['Healthcare',health.list_pct,health.market_pct]:k==='smaller_companies'?[SEC.sector,SEC.list_pct,SEC.range_pct]:shape[k].largest_sector});
const swap=(s,a,z)=>{if(!s.includes(a))throw Error('wording not found: '+a);return s.replace(a,z)};
const D={
  as_of:A.prices_to,index:V('data_main_index'),bad:V('how_bad_is_this_fall'),often:V('four_day_falls'),act:V('must_i_act'),limit:health.limit_pct,
  lists:Object.fromEntries(['total_market','nifty_1000','smaller_companies'].map(k=>[k,list(k)])),
  stepUsual:V('december_in_steps').usual,two:V('two_shares_make_the_year'),
  twins:V('two_lists_one_bet'),fix:Object.fromEntries(['above200','growers','bad_month','october','recovered','after','list_fall','invest_23_dec'].map(k=>[k,Object.fromEntries(Object.entries(FIX[k]).filter(e=>e[0]!=='no'))])),depth:DEPTH.each_share_pct,middle:DEPTH.middle,back_on:V('expect_a_deep_fall').recovered,stuck:S('stuck_shares').rows,stuckv:V('stuck_shares'),change:V('how_many_change'),
  cal:S('data_calendar').rows,hol:V('data_calendar').next_holiday,jolt:V('results_day_jolt'),
  lead:col(S('leaders_month_by_month','of_50'),['date','financial','capital_goods','healthcare']),leadv:V('leaders_month_by_month'),
  usual:col(S('new_lows_site_count','five'),['measure','today','usual','unit','one_day_in_ten_below','one_day_in_ten_above','since']).map(r=>/^Price/.test(r[0])?[r[0],FIX.pe.now,FIX.pe.usual,r[3],FIX.pe.lo,FIX.pe.hi,r[6]]:r),lows:V('new_lows_site_count'),fear:V('fear_index_range'),
  dots:{v:V('index_hides_the_middle_share'),rows:S('index_hides_the_middle_share','shares_by_distance_from_own_high').rows},hiu:V('usual_distance_from_high'),again:V('recovered_index_picture'),bargain:V('beaten_down_shares'),
  ways12:V('market_three_ways').nifty_500['12m'],liveFall:V('live_fall'),micro_year:V('giants_carried_the_rise')['250 micro'].one_year,smallPct:[small.small_and_micro_pct_of_list,small.small_and_micro_pct_of_market],
  pe:col(S('data_valuations'),['date','Nifty 500']),pev:V('data_valuations')['Nifty 500'],
  foreign:V('foreign_money_by_trading_day'),foreignNew:V('foreign_december_split'),noguide:F.foreign_buying_no_guide.sentence,
  deep:S('expect_a_deep_fall','below_high_weekly').rows,deepv:V('deep_fall_points'),deepLive:S('deep_fall_points','live_below_high_weekly').rows,rupees:V('deep_fall_in_rupees'),
  bet:V('one_bet_in_a_bad_month'),
  waits:col(S('long_waits','behind_best_lead_month_ends'),['month','total_market_new_rule_pct','strongest_50_pct']).filter(r=>(r[2]!=null||r[1]!=null)&&r[0]<='2026-09'),wv:V('long_waits'),wn:V('long_waits_note'),
  lately:swap(F.strong_shares_lately.sentence,FIX.lately.from,FIX.lately.to),trend:swap(F.trend_line.sentence,/Moving to cash.*?without\./.exec(F.trend_line.sentence)[0],FIX.trend.say),
  rebuilt:V('list_2026_rebuilt_and_live'),done:V('live_months_done'),
  jumpy:V('jumpy_shares'),invest:V('day_you_invest'),investSay:F.day_you_invest.sentence,after:F.after_a_four_day_fall.sentence,
  halved:{...V('halved_shares'),early:+/2010-15, (\d+)%/.exec(F.halved_shares.uncertainty)[1],late:+/later ones, (\d+)%/.exec(F.halved_shares.uncertainty)[1]},many:V('how_many_shares'),turn:V('ranking_turns_over'),slice:V('more_shares_smaller_slice')
};
const b64=f=>fs.readFileSync(path.join(here,f)).toString('base64'),txt=f=>fs.readFileSync(path.join(here,f),'utf8');
const css=txt('style.css').replace('%%ANEK%%',b64('anek.woff2')).replace('%%ANEKRS%%',b64('anek-rs.woff2'));
const js='(()=>{\'use strict\';\n'+['base.js','today.js','list.js','market.js','deep.js','wire.js'].map(txt).join('\n')+'\n})();';
const html=txt('body.html').replace('/*CSS*/',()=>css).replace('/*DATA*/',()=>JSON.stringify(D).replace(/</g,'\\u003c')).replace('/*JS*/',()=>js);
fs.writeFileSync(out,html);console.log('dashboard.html',(Buffer.byteLength(html)/1024).toFixed(0)+' KB');
