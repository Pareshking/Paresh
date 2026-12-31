// Builds dashboard.html: one file, no network. Every figure comes from the facts files; none is typed here.
// Order of trust: facts_e.json, facts_d.json, facts_v2.json, round two, round one. Later spread wins.
const fs=require('fs'),path=require('path');
const here=__dirname,out=path.join(here,'..','dashboard.html'),W=path.join(here,'../../..');
const read=p=>{const own=path.join(here,'../facts',path.basename(p));return JSON.parse(fs.readFileSync(fs.existsSync(own)?own:path.join(W,p),'utf8'))};
const A=read('work/statistician/approved_facts.json'),B=read('work/statistician2/approved_facts_round2.json'),C=read('work/coordinator/facts_v2.json'),N=read('stage4/facts_d.json'),E=read('stage6/facts_e.json'),G=read('stage6/facts_f.json'),H=read('stage6/facts_h.json'),X=read('stage6/facts_i.json'),J=read('stage6/facts_j.json'),K=read('facts/facts_k.json'),DEPTH=read('stage4/depth_rows.json'),FIX=JSON.parse(fs.readFileSync(path.join(here,'fixes.json'),'utf8')),SEC=JSON.parse(fs.readFileSync(path.join(here,'sectors.json'),'utf8'));
const F=Object.fromEntries([...A.facts,...B.facts,...C.facts,...N.facts,...E.facts,...G.facts,...H.facts,...X.facts,...J.facts,...K.facts].map(f=>[f.id,f]));
/* facts_j.json (31 December, count_next.py): the figures brought in line with the other pages; read last */
/* facts_k.json (31 December, count_profit.py): what a share costs, by the one count of the whole site (S387); read after it */
/* facts_i.json: every figure that depends on the index, counted again on the Nifty Total Market (the smaller companies: the Nifty Microcap 250) */
const IL=X.facts.find(f=>f.id==='i_live'),LIM=X.facts.find(f=>f.id==='i_at_the_limit');
const S=(id,k)=>k?F[id].series[k]:F[id].series, V=id=>F[id].values;
const col=(s,names)=>{const ix=names.map(n=>{const i=s.columns.indexOf(n);if(i<0)throw Error('no column '+n);return i});return s.rows.map(r=>ix.map(i=>r[i]))};
const by=(s,names)=>Object.fromEntries(col(s,names).map(r=>[r[0],r.slice(1)]));
const NAMES={SIGMAADV:'Sigma Advanced Systems',SBC:'SBC Exports',GCSL:'Gretex Corporate Services',SHUKRAMED:'Shukra Medtech',AEROPLANE:'Amir Chand Jagdish Kumar Exports',KABRAEXTRU:'Kabra Extrusion',ALIVUS:'Alivus Life Sciences',HMAAGRO:'HMA Agro Industries',SPECTRUM:'Spectrum Electrical Industries',RATNAVEER:'Ratnaveer Precision Engineering',WELSPUNLIV:'Welspun Living',SONACOMS:'Sona BLW Precision Forgings',THELEELA:'Leela Palaces Hotels & Resorts',MBAPL:'Madhya Bharat Agro Products',ABDL:'Allied Blenders and Distillers',TFCILTD:'Tourism Finance Corporation of India',PVRINOX:'PVR Inox'};
/* short names for the pictures */
const SHORT={SAILIFE:'Sai Life',LAURUSLABS:'Laurus',PGIL:'Pearl Global',SANSERA:'Sansera',ATHERENERG:'Ather',DIVISLAB:'Divi\u2019s',SONACOMS:'Sona BLW',THELEELA:'Leela',GREAVESCOT:'Greaves',SHREEJISPG:'Shreeji',ANANDRATHI:'Anand Rathi',MBAPL:'Madhya Bharat',PVRINOX:'PVR Inox',KOTAKBANK:'Kotak',ABDL:'Allied Blenders',GLAND:'Gland',CUPID:'Cupid',SIGMAADV:'Sigma',WELSPUNLIV:'Welspun',SHYAMMETL:'Shyam Metalics',KRISHANA:'Krishana',KPL:'Kwality Pharma',SSWL:'Steel Strips',TFCILTD:'Tourism Finance',FILATEX:'Filatex',RAYMOND:'Raymond',SETL:'Standard Eng.',SBC:'SBC Exports',BLISSGVS:'Bliss GVS',AEROPLANE:'Amir Chand',KABRAEXTRU:'Kabra',ALIVUS:'Alivus',NITINSPIN:'Nitin Spinners',GCSL:'Gretex',RPEL:'Raghav',SHUKRAMED:'Shukra',ORIENTHOT:'Oriental Hotels',HMAAGRO:'HMA Agro',KDDL:'KDDL',SPECTRUM:'Spectrum',RATNAVEER:'Ratnaveer'};
const tidy=(s,n)=>(NAMES[s]||n.replace(/\s+(Ltd\.?|Limited)$/i,'')).replace(/'/g,'\u2019');
/* the sectors by the short names every page uses: the whole set of the Sectors page (fin_sectors/src/common.js); check.js compares */
const SECT={'Healthcare':'Healthcare','Automobile and Auto Components':'Automobiles','Consumer Services':'Consumer services','Realty':'Property','Textiles':'Textiles','Oil Gas & Consumable Fuels':'Oil and gas','Services':'Services','Information Technology':'Technology','Fast Moving Consumer Goods':'Everyday goods','Consumer Durables':'Household goods','Financial Services':'Finance','Capital Goods':'Capital goods','Chemicals':'Chemicals','Telecommunication':'Telecom','Power':'Power','Metals & Mining':'Metals and mining','Construction Materials':'Building materials','Construction':'Construction','Media Entertainment & Publication':'Media','Forest Materials':'Forest products','Diversified':'Diversified','Utilities':'Utilities'};
const RULE={'\u221220% line':'price','rank buffer':'place','200D EMA':'average'};
const shape=V('other_lists_shape'),use=N.rulings.find(r=>r.id==='a_this_month').use;
/* growth of one share counted anew, other income left out as in the others (facts_k.json) */
const GREW=V('k_growth');
const holdings=k=>{
  const chk=by(S('selling_check',k),['symbol','name','industry','below_52w_high_pct','weight_now_pct']);
  const bead=by(S('twenty_beads_three_questions',k),['symbol','move_pct','bought_1_december','traded_a_day_rs_crore']),lim=by(LIM.series[k],['symbol','days_at_one_price','days_only_closed_at_its_limit']);
  const co=by(S('behind_the_20_prices',k),['symbol','across_profit_vs_year_ago_pct','draw','profit_year_ago_rs_crore','profit_latest_quarter_rs_crore','without_other_income_year_ago_rs_crore','without_other_income_latest_rs_crore']);
  /* what a share costs, without other income as the part says; null: a loss over the four quarters */
  const times=by(S('j_behind',k),['symbol','times_of_yearly_profit']);
  /* the room with the record's own 200-day average, and the order it gives */
  const pl=by(S('places_and_nearest_rule',k),['symbol','place_24_sep','place_23_nov','place_24_dec','status']);
  return F.i_room.series[k].rows.map(([s,near])=>{const[a,b,c,st]=pl[s];
    const m=/^(.+?) \u00b7 ([\u2212-]?)([\d.]+)(%| places)$/.exec(near);if(!m||!RULE[m[1]])throw Error('rule '+near);
    const q=chk[s],own=k==='smaller_companies'?SEC.of_each_share[s]:q[1];if(!own||!SHORT[s])throw Error('name or sector '+s);
    if(!SECT[own])throw Error('no short name for '+own);
    return{s,n:tidy(s,q[0]),z:SHORT[s],i:SECT[own],hi:q[2],w:q[3],c:bead[s][0],nw:bead[s][1],t:bead[s][2],k:lim[s][0],kc:lim[s][1],g:GREW[s]?GREW[s].growth_pct:co[s][0],dr:co[s][1],pe:times[s][0],pa:co[s][2],pq:co[s][3],xa:co[s][4],xq:co[s][5],p:[a,b,c],rule:RULE[m[1]],room:(m[2]?-1:1)*Number(m[3]),st}});
};
const five=V('five_momentum_indices'),yard=V('fair_yardstick_other_lists');
const M50='Nifty500 Momentum 50';
const row=(k,l,a,b,f,from,done)=>({k,l,a,b,r:f.range,m:f[M50],...(from&&{from}),...(done&&{done:1})});
const U=k=>({...Object.fromEntries(Object.entries(use[k]).filter(e=>!/nifty_500|widest/.test(e[0]))),index_since_start_pct:IL.values[k].since_start_pct,index_december_pct:IL.values[k].december_pct}),dec=k=>row('month','December so far',U(k).list_december_pct,U(k).index_december_pct,five.december_from_30_nov),since=(k,f,from)=>row('since','',U(k).list_since_start_pct,U(k).index_since_start_pct,f,from);
/* a finished month: the list's own index first; q is the figure as recorded against the Nifty 500 */
const mon=(k,m)=>{const q=IL.values[k].months[m];return[q.list_pct,q.index_pct]},was=k=>Object.entries(IL.values[k].months).map(([m,q])=>[m[0].toUpperCase()+m.slice(1),q.recorded_against_nifty_500_pct]);
const RES={
  total_market:[since('total_market',five.since_30_september,'2026-09-30'),dec('total_market'),row('month','November',...mon('total_market','november'),five.november,null,1),row('month','October',...mon('total_market','october'),five.october,null,1)],
  nifty_1000:[since('nifty_1000',five.since_2_november,'2026-11-02'),dec('nifty_1000'),row('month','November',...mon('nifty_1000','november'),five.november_from_2_nov_close,'2026-11-02',1)],
  smaller_companies:[since('smaller_companies',five.since_1_october,'2026-10-01'),dec('smaller_companies'),row('month','November',...mon('smaller_companies','november'),five.november,null,1),row('month','October',...mon('smaller_companies','october'),five.october_from_1_oct_close,'2026-10-01',1)]
};
const small=V('list_is_small_companies'),SZ={'Nifty 50':'50 largest','Next 50':'Next 50','Midcap 150':'150 middle-sized','Smallcap 250':'250 small','Microcap 250':'250 micro'};
const nowW={total_market:Object.fromEntries(S('list_is_small_companies','by_size').rows.map(r=>[SZ[r[0]].toLowerCase(),r[1]])),nifty_1000:Object.fromEntries(Object.entries(shape.nifty_1000.size_pct).map(([k,v])=>[k.toLowerCase().replace('250 smaller still','smaller still'),v]))};
/* sizes: both sides from the day the list's live record starts: the close of 30 September, or the young lists' own first trades; never one side from each start. The market's money by the shares that trade */
const SAME=S('j_sizes'),SZT=Object.fromEntries(Object.entries(V('j_sizes').since).map(([k,d])=>[k,[SAME[k],d]]));
/* '50 largest' in the older facts is NSE's index, and is called by its name (S377) */
const nm=n=>n==='50 largest'?'Nifty 50':n;
const part100=n=>{if(n==='smaller still')return null;const p=V('j_market_money').whole_numbers[n];if(p==null)throw Error('size '+n);return p};/* whole numbers that add up to 100 */
const sizes=k=>{const[t,since]=SZT[k];if(k==='smaller_companies')return{since,rows:col(t,['size','market_money_pct_24_dec','size_index_move_pct']).map(([n,m,i])=>({n:nm(n),m,p:part100(n),i}))};
  return{since,rows:col(t,['size','market_money_pct_24_dec','size_index_move_pct','list_shares_now','list_money_pct_average','list_own_shares_move_pct','points_added_to_list','single_share']).map(([n,m,i,c,avg,own,pts,one])=>({n:nm(n),m,p:part100(n),i,c,avg,own,pts,one:one&&one.replace(/'/g,'\u2019'),now:nowW[k][n]??(()=>{throw Error('size '+n)})()}))}};
const health=V('healthcare_weight');
const list=k=>({index:IL.values[k].index,was:was(k),start:RES[k][0].from,line:col(IL.series[k],['date','list','index','market']),use:U(k),res:RES[k],avg:yard[k].average_share_in_its_pool,fails:V('selling_check')[k],h:holdings(k),
  steps:col(S('december_in_steps',k),['symbol','points','from','to']),stepv:{...V('december_in_steps')[k],rest_say:/Everything else added (\d+\.\d)/.exec(V('december_in_steps')[k].sentence||'')?.[1]},soldn:+/^(\d+) shares sold/.exec(col(S('december_in_steps',k),['symbol','name']).find(r=>r[0]==='SOLD')[1])[1],
  bead:{...V('twenty_beads_three_questions')[k],expensive:undefined,how_did_they_do:{...V('twenty_beads_three_questions')[k].how_did_they_do,nifty_500_pct:undefined,index_pct:LIM.values[k].index_pct,beat_the_index:LIM.values[k].beat_the_index},easy_to_sell:{...V('twenty_beads_three_questions')[k].easy_to_sell,stuck_since_1_december:LIM.values[k].stuck,closed_at_limit_since_1_december:LIM.values[k].only_closed_at_its_limit}},back:{...V('behind_the_20_prices')[k],...Object.fromEntries(['cost_over_100_times','cost_less_than_middle_of_range'].map(q=>[q,V('j_behind')[k][q]])),middle_of_range_times:undefined,list_middle_times:undefined},dear:{list_middle:V('j_behind')[k].list_middle,range_middle:V('j_behind')[k].range_middle},sizes:sizes(k),ways:V('i_ways')[k],
  sector:k==='total_market'?['Healthcare',health.list_pct,health.market_pct]:k==='smaller_companies'?[SEC.sector,SEC.list_pct,SEC.range_pct]:shape[k].largest_sector});
const swap=(s,a,z)=>{if(!s.includes(a))throw Error('wording not found: '+a);return s.replace(a,z)};
/* the rule's depth as before, the index's from the new count, day for day */
const withIndex=(rows,k)=>{const q=F.i_deep_fall.series[k].rows;return rows.map((r,i)=>{if(q[i][0]!==r[0])throw Error('week '+r[0]);return[r[0],r[1],q[i][1]]})};
const say2=Object.fromEntries(['four_days','one_day'].map(q=>[q,V('how_bad_is_this_fall')[q].map(b=>({...b,sentence:V('i_falls').sentences[q][b.label]}))]));
const P2P=V('i_price_to_profit'),DEP=F.i_depth,A2=V('i_above200'),rd=Math.round;
/* "usual range" is 8 in 10 (owner, 31 December): the 10th to the 90th of a hundred, counted here, never typed */
const AC22=read('work/ac_statistician/approved.json').entries.find(e=>e.id==='AC22_new_on_30_december');
const eightInTen=a=>{const s=[...a].sort((x,y)=>x-y);return[.1,.9].map(p=>{const i=p*(s.length-1),l=Math.floor(i);return Math.round(s[l]+(s[Math.min(l+1,s.length-1)]-s[l])*(i-l))})};
const D={
  as_of:A.prices_to,index:V('i_market'),bad:{...V('how_bad_is_this_fall'),...say2,today:undefined},act:V('must_i_act'),limit:health.limit_pct,
  lists:Object.fromEntries(['total_market','nifty_1000','smaller_companies'].map(k=>[k,list(k)])),
  stepUsual:V('december_in_steps').usual,two:V('two_shares_make_the_year'),
  twins:V('two_lists_one_bet'),growers:V('j_growers'),fix:Object.fromEntries(['bad_month','october','recovered','after','list_fall','invest_23_dec'].map(k=>[k,Object.fromEntries(Object.entries(FIX[k]).filter(e=>e[0]!=='no'))])),depth:DEP.series.each_share_pct,middle:[DEP.values.middle,DEP.values.usual_middle],above200:[A2.now,A2.usual],back_on:V('expect_a_deep_fall').recovered,stuck:S('stuck_shares').rows.map(r=>{const q=LIM.series.ratnaveer.rows.find(z=>z[0]===r[0]);return[...r.slice(0,4),q[4]?'stuck':q[5]?'at its limit':'']}),pashupati:LIM.values.pashupati_next_20.stuck,stuckv:V('stuck_shares'),change:{...V('how_many_change'),new_rule_middle_half:undefined,new_rule_eight_in_ten:eightInTen(AC22.series.left)},
  cal:S('data_calendar').rows,hol:V('data_calendar').next_holiday,jolt:V('results_day_jolt'),
  lead:col(S('leaders_month_by_month','of_50'),['date','financial','capital_goods','healthcare']),leadv:V('leaders_month_by_month'),
  usual:col(S('new_lows_site_count','five'),['measure','today','usual','unit','one_day_in_ten_below','one_day_in_ten_above','since']).map(r=>/^Price/.test(r[0])?[r[0],P2P.now,P2P.usual,r[3],P2P.lo,P2P.hi,'October 2021']:/^Middle/.test(r[0])?[r[0],rd(DEP.values.middle),rd(DEP.values.usual_middle),r[3],rd(DEP.values.lo),rd(DEP.values.hi),'October 2021']:/200-day/.test(r[0])?[r[0],rd(A2.now),rd(A2.usual),r[3],rd(A2.lo),rd(A2.hi),'October 2021']:r),lows:V('new_lows_site_count'),fear:V('fear_index_range'),
  dots:{v:DEP.values,rows:DEP.series.shares_by_distance_from_own_high.rows},again:{...V('recovered_index_picture'),eight_in_ten:eightInTen(S('recovered_index_picture','recoveries').rows.filter(r=>r[2]).map(r=>r[3]))},bargain:V('beaten_down_shares'),
  ways12:V('i_ways')['12_months'],liveFall:{...V('live_fall'),index_same_days_pct:IL.values.live_fall_index_same_days_pct,index_worst_fall_since_30_september_pct:undefined},micro_year:V('giants_carried_the_rise')['250 micro'].one_year,smallPct:[small.small_and_micro_pct_of_list,V('j_market_money').small_and_micro_pct],
  pe:F.i_price_to_profit.series.weekly.rows,pev:P2P,
  foreign:V('foreign_money_by_trading_day'),foreignNew:V('foreign_december_split'),noguide:F.foreign_buying_no_guide.sentence,
  dim:{...V('k_why'),grew:V('k_growth').GREAVESCOT},gap500:V('k_gap').nifty_500_since_2010.one_day_in,
  deep:withIndex(S('expect_a_deep_fall','below_high_weekly').rows,'replay_weeks'),deepv:{...V('deep_fall_points'),index_change_between_those_two_dates_pct:V('i_deep_fall').index_fall_pct,index_below_its_own_record_that_day_pct:V('i_deep_fall').that_day_pct,index_worst_below_its_record:V('i_deep_fall').worst},deepLive:withIndex(S('deep_fall_points','live_below_high_weekly').rows,'live_weeks'),rupees:{...V('deep_fall_in_rupees'),nifty_500_rs:undefined,index_rs:V('i_deep_fall').index_rs,index_fall_pct:V('i_deep_fall').index_fall_pct},
  bet:V('one_bet_in_a_bad_month'),
  waits:col(S('long_waits','behind_best_lead_month_ends'),['month','total_market_new_rule_pct','strongest_50_pct']).filter(r=>(r[2]!=null||r[1]!=null)&&r[0]<='2026-09'),wv:{...V('long_waits'),months_behind:V('j_waits').total_market.months,caught_up:V('j_waits').total_market.to,same_rule_in_nifty_500:V('j_waits').nifty_500_since_2010.map(q=>q.months)},falls:V('j_falls'),
  lately:swap(F.strong_shares_lately.sentence,FIX.lately.from,FIX.lately.to),trend:swap(F.trend_line.sentence,/Moving to cash.*?without\./.exec(F.trend_line.sentence)[0],`For the site\u2019s own rule the difference is ${V('j_weak').clear?'clear, though that is no promise':'too small to tell'}. ${swap(FIX.trend.say,'in a replay on Nifty 500 shares','on past prices, with Nifty 500 shares')}`),
  rebuilt:{...V('list_2026_rebuilt_and_live'),index_jan_sep:V('i_rebuilt').jan_sep_index_pct},done:V('live_months_done'),
  jumpy:V('jumpy_shares'),invest:V('day_you_invest'),investSay:F.day_you_invest.sentence,after:F.after_a_four_day_fall.sentence,
  halved:{...V('halved_shares'),early:+/2010-15, (\d+)%/.exec(F.halved_shares.uncertainty)[1],late:+/later ones, (\d+)%/.exec(F.halved_shares.uncertainty)[1]},many:V('how_many_shares'),turn:V('ranking_turns_over'),slice:V('more_shares_smaller_slice')
};
const b64=f=>fs.readFileSync(path.join(here,f)).toString('base64'),txt=f=>fs.readFileSync(path.join(here,f),'utf8');
const css=txt('style.css').replace('%%ANEK%%',b64('anek.woff2')).replace('%%ANEKRS%%',b64('anek-rs.woff2'));
const js='(()=>{\'use strict\';\n'+['base.js','today.js','list.js','market.js','deep.js','wire.js'].map(txt).join('\n')+'\n})();';
const html=txt('body.html').replace('/*CSS*/',()=>css).replace('/*DATA*/',()=>JSON.stringify(D).replace(/</g,'\\u003c')).replace('/*JS*/',()=>js);
fs.writeFileSync(out,html);console.log('dashboard.html',(Buffer.byteLength(html)/1024).toFixed(0)+' KB');
