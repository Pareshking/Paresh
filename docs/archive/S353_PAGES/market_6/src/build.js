// node build.js: writes market.body.html from the words below and puts the one page together (../market.html)
const fs=require('fs'),path=require('path'),{theme,script,named}=require('./one_page.js'),at=f=>path.join(__dirname,f),txt=f=>fs.readFileSync(at(f),'utf8');
const old=fs.readFileSync(at('../../theme/src/sample.body.html'),'utf8'),icons=/<svg width="0"[\s\S]*?<\/svg>\n(?=<noscript)/.exec(old)[0],legal=/<p class="fine legal">[\s\S]*?<\/p>/.exec(old)[0];
const p=(c,t)=>`<p class="${c}">${t}</p>`,say=t=>p('say',t),fine=t=>p('fine',t),one=t=>p('say one',t),sure=t=>p('sure','<b>How sure?</b> '+t),fig=(id,o='')=>`<figure id="${id}" class="viz${o}"></figure>`,ic=n=>`<svg class="ic"><use href="#i-${n}"/></svg>`,EX='<span class="ex day" hidden>Example</span>';
const page=(name,t)=>`<p class="out"><a href="#${name.toLowerCase()}-page" data-page="${name}">${t} ${ic('right')}</a></p>`;
/* a question folded on every screen: f the claims its figures come from (K3: the third pair of clashes), q the question, a its answer, w words, v what is seen */
const ask=(f,q,a,w,v,id='')=>`<details class="ask" data-f="${f}"${id?` id="${id}"`:''}><summary><b>${q}</b> <span>${a}</span></summary><div class="inside"><div class="words">${w}</div><div class="shown">${v}</div></div></details>`;
const asks=(name,...a)=>`<div class="asks" role="group" aria-label="${name}">${a.join('\n')}</div>`;
/* txt: the last column holds words; a row of one cell is the head of a group */
const table=(head,rows,cls='')=>{const last=cls.includes('txt');return`<table class="tbl num mini ${cls}"><thead><tr>${head.map((h,i)=>i?`<th scope="col"${last&&i===head.length-1?' class="t"':''}>${h}</th>`:h?`<th scope="col" class="t">${h}</th>`:'<td></td>').join('')}</tr></thead><tbody>${rows.map(r=>r.length===1?`<tr class="grp"><th scope="rowgroup" colspan="${head.length}">${r[0]}</th></tr>`:`<tr>${r.map((c,i)=>i?`<td${last&&i===r.length-1?' class="t"':''}>${c}</td>`:`<th scope="row">${c}</th>`).join('')}</tr>`).join('')}</tbody></table>`};
const part=(id,f,q,h,words,pic,cls='')=>`<div class="part mp ${cls}" id="${id}" data-f="${f}"><p class="q asked">${q}</p><h2 class="big2">${h}</h2>${words[0]}${pic}${words.slice(1).join('')}</div>`;
const chips=(name,legend,a,on)=>`<fieldset class="chips ${name}"><legend class="vh">${legend}</legend>${a.map(([v,t])=>`<label><input type="radio" name="${name}" value="${v}"${v===on?' checked':''}><span>${t}</span></label>`).join('')}</fieldset>`;
const kase=(id,f,h,big,small,words,to,link)=>`<div class="case" data-f="${f}"><h2>${h}</h2><p class="fig"><b>${big}</b><span>${small}</span></p>${fig(id)}${say(words)}<p class="out"><a href="#${to}">${link} ${ic('down')}</a></p></div>`;

const today=`
<section id="today" class="zone z1 tab-a" tabindex="-1" aria-labelledby="h1">
  <div class="lead-band"><div class="wrap" data-f="R1 L1 M20 M7">
    <p class="kick what"><b>Market</b>${EX}<span class="about">The Nifty 500, an index of 500 Indian companies, stood 3.4% below its record at the close of 24 December.</span></p>
    <h1 id="h1">The <em class="mk">Nifty 500’s</em> last record is 27 months old. <br class="wide">Only two waits since 1999 were longer.</h1>
    <p class="intro evening"><span><b>On 24 December the Nifty 500 fell 0.9%: 124 of its shares rose, 376 fell.</b></span> <span data-t="above">Of the 500, 39 in 100 are above their 200-day average; 55 is usual.</span> <span>Of a wider list of 750, 14 closed at a one-year high and 47 at a one-year low; on a usual day it is 24 and 6.</span></p>
    <div class="box" id="fallbox" data-f="R8c" hidden>${ic('care')}<div><p><span class="ex">Example</span> <b>The Nifty 500 fell 4.1% in four trading days.</b> After falls of 3% or more in four trading days since 1999 it fell another 5% within three months in 59 of 100 cases (after any day: 46); a year later it was higher in 77 of 100 (any day: 75). There were 70 such falls.</p></div></div>
  </div></div>
  <div class="wrap">
    <p class="real from-here" id="real" data-f="R1" hidden><b>From here on the figures are real ones,</b> of 24 December. Only the lines above marked Example are made up.</p>
    <div class="three" id="three" role="group" aria-label="Three cases">
      ${kase('c-you1','C1 K1','My share fell 25% in the last 12 months','21 of 100','shares fell further','<b>About one share in five did worse, four in five did better.</b> That does not say whether it comes back.','mine','Find your percentage')}
      ${kase('c-you2','R9','I save the same sum every month','+6.3%','after three years','<b>Less than usual.</b> The usual three years of monthly saving gave 24%; 18 in 100 gave less than now.','saver','Find your savings')}
      ${kase('c-you3','R8b K3','How deep was this year’s fall?','−14.8%','at its worst, on 30 March','<b>A usual depth.</b> In a usual year the index falls about 15% from a high at some point. Since 1 January it is 0.9% down.','year','See every year')}
    </div>
    ${part('wait','R1 K2 K3','How old is that record, and is such a wait usual?','A long wait. The two longer ones went far deeper.',[
      one('At the lowest point of this wait, on 28 February 2025, the Nifty 500 was 18.8% below its record. In the two longer waits, from 2000 and from 2008, it was 68% and 64% below.'),
      say('Others have set a record since: the 50 largest on 2 January 2026, the 150 middle-sized last on 13 August 2026, the 250 micro companies on 23 September 2026. The 250 small ones have waited since 23 September 2024.'),
      sure('Six waits of a year or more are too few to call any length usual. Levels before 2012 are not from the exchange.')],fig('c-wait',' pic'))}
    ${part('profit','R2 R2b K8','Prices stood still. Did profits?','The price stood still. Profit grew by about 23%.',[
      one('Since the record of September 2024 the Nifty 500 is down 3.4%. It cost 28 times its yearly profit then and costs 22.1 times now.'),
      say('In three earlier waits of over a year since 2012, profits grew in two and fell in one.'),
      sure('The count starts on the record day, when prices were dear. Profit is by the index’s own count. It says nothing about what comes next.')],fig('c-profit',' pic'))}
    ${asks('More about today',
      ask('R18 M7 M28 K12 K9 K15','What changed in a month, in a year?','<span data-t="changedLine">Of 100 shares 39 are above their 200-day average; a month ago it was 47, a year ago 45.</span>',say('The Nifty 500 is 3.9% above its average of the last ten months, but no higher than a year ago.')+say('The index of the 250 small companies rose 9.5 points more than the 100 largest over the last 12 months. A year ago it was 14.4 behind.')+fine('Foreign money: exchange and new shares together, by trading day; the last 21 trading days begin on 26 November. The ten-month average is read at month ends.'),
        table(['','Now<small>24 Dec</small>','A month ago<small>23 Nov</small>','A year ago<small>24 Dec 2025</small>'],[['Above their 200-day average<small>of 100 shares of the 500</small>','<span data-t="changed200">39</span>','47','45'],['Nifty 500 above its average of ten months','+3.9%','+7.3%<small>end of November</small>','+4.1%<small>end of 2025</small>'],['Price for ₹1 of yearly profit<small>rupees</small>','22.1','22.2','24.3'],['Profit behind the Nifty 500<small>over 12 months</small>','+9.3%','+9.4%','+11.3%'],['250 small less 100 largest<small>over 12 months, points</small>','+9.5','+7.0','−14.4'],['Foreign money, net<small>21 trading days, ₹ thousand Cr</small>','+42','+153','−10'],['Gold<small>over 12 months</small>','−9.2%','+1.0%','+77.8%']]),'changed'),
      ask('R14 S2 R14b R2d K8','Are most companies earning more?','76 of 100 are, the most in the nine quarters we can compare.',say('Of the Nifty 500’s companies, 76 in 100 earned more last quarter than in the same quarter a year before; the middle one earned 21% more.')+say('The more a company’s profit grew since September 2024, the better its price held: the weakest fifth lost 38%, the strongest gained 10%.')+fine('Profit leaves out other income, such as interest and one-off gains; banks as reported.')+fine('One period: it explains, it does not predict. The next results come on 12 January; last year half the companies had reported by 31 January.'),fig('c-earn')+fig('c-fifths')),
      ask('R2c','Are shares dear against their own past?','Only the 250 small companies cost more than usual for a rupee of profit.',say('Against their own usual since April 2021, large, middle-sized and micro companies cost less for a rupee of profit.')+fine('Under six years. Below usual is not the same as cheap.'),fig('c-dear')))}
  </div>
</section>
<aside class="stop" aria-label="End of the first part"><div class="wrap"><p><b>That is where the index stands.</b></p><a class="on-link" href="#money">Who bought, who sold ${ic('down')}</a></div></aside>`;

const money=`
<section id="money" class="zone z2 tab-b" tabindex="-1" aria-label="Who bought, who sold"><div class="wrap">
    <div class="part mp full" id="who" data-f="R3 R3b P24 P25 P26 P27 S1 K9 K10 K11">
      <h2 class="big2">Since the record foreigners sold and Indian institutions bought. In November they swapped.</h2>
      ${one('From October 2024 to November 2026 foreign investors sold ₹3.89 lakh Cr more than they bought. Indian institutions put in ₹13.3 lakh Cr.')}
      <div class="side">${say('In November alone foreign investors bought ₹1.62 lakh Cr, net, more than twice any other month since 2016, and ₹20,500 Cr more by 24 December. Indian institutions sold in November for the first time since July 2023.')}</div>
      <div class="pic two">
        <div class="group"><h3 class="h4">Month by month since the record</h3>${fig('c-flow')}</div>
        <div class="group"><h3 class="h4">Who bought (+) and who sold (−), net</h3>
        <table class="tbl num mini money"><thead><tr><td></td><th scope="col">Foreign investors</th><th scope="col">Indian institutions</th></tr></thead><tbody>
          <tr><th scope="row">December so far</th><td>+₹20,500 Cr<small>exchange +5,900, <span>new shares +14,600</span></small></td><td>+₹25,600 Cr<small>to the 22nd</small></td></tr>
          <tr><th scope="row">November</th><td>+₹1.62 lakh Cr<small>exchange +1.52, <span>new shares +0.11</span></small></td><td>−₹0.57 lakh Cr</td></tr>
          <tr><th scope="row">12 months to November</th><td>−₹1.48 lakh Cr<small>exchange −2.35, <span>new shares +0.87</span></small></td><td>+₹5.76 lakh Cr</td></tr>
          <tr><th scope="row">Since the record<small>October 2024 to November 2026</small></th><td>−₹3.89 lakh Cr<small>exchange −5.94, <span>new shares +2.06</span></small></td><td>+₹13.3 lakh Cr</td></tr>
          <tr><th scope="row">Since January 2021<small>to November 2026</small></th><td>−₹2.20 lakh Cr</td><td>+₹20.2 lakh Cr</td></tr>
        </tbody></table>
        ${fine('Net: bought less sold. New shares: companies’ own share sales, first listings among them. Since January 2016 foreign investors: +₹1.11 lakh Cr (exchange −4.96, new shares +6.07). In the 12 months to November the two were on opposite sides in 9. Rupees of different years are added up.')}
        <p class="sure"><b>Do not take one from the other.</b> The foreign figure covers both exchanges, the Indian one only the National Stock Exchange. Counted by trading day; newspapers count by the day of the report, one day later, and show ₹32,000 Cr for December. What foreigners own, and what people buy on their own, we do not hold.</p></div>
      </div>
    </div>
</div></section>`;

const turn=(a,b)=>`<div class="turns"><div data-avg="200">${a}</div><div data-avg="50" class="off" aria-hidden="true">${b}</div></div>`;
const shares=`
<section id="shares" class="zone z3 tab-c" tabindex="-1" aria-label="The shares inside the index"><div class="wrap">
    <div class="part" id="breadth" data-f="M7 M18 M33 R5c"><p class="q asked">How many shares rise with the index?</p>
      <h2 class="big2 turns"><span data-avg="200" data-t="breadthHead">39 of 100 shares are above their <span class="nb">200-day</span> average. On the record day it was 84.</span><span data-avg="50" data-t="fiftyHead" class="off" aria-hidden="true">36 of 100 shares are above their <span class="nb">50-day</span> average. On the record day it was 63.</span></h2>
      ${turn(one('<span data-t="breadthSay">Of the Nifty 500’s shares 39 in 100 are above their 200-day average; 55 is usual. It was 47 a month ago and 45 a year ago.</span>'),one('<span data-t="fiftySay">Of the Nifty 500’s shares 36 in 100 are above their 50-day average; 54 is usual. It was 52 a month ago and 44 a year ago.</span>'))}
      <div class="pic stack">${chips('avg','Which average',[['200','200-day average'],['50','50-day average']],'200')}${fig('c-breadth')}${chips('per','How far back',[['6m','6 months'],['12m','12 months'],['3y','3 years'],['all','Since 2009']],'3y')}</div>
      ${turn(say('<span data-t="breadthSpell">It fell below 40 on 28 September and has not been back at 55 since: 61 trading days so far. In 19 earlier spells since 2010 that took 14 to 215 trading days, in the middle case 64.</span>'),say('It moves about twice as fast as the 200-day count, so one day says little.<span data-t="fiftyMore"> It was 40 the day before.</span>'))}
      ${turn(fine('The 200-day average: a share’s average price over the last 200 trading days, where recent days count more. A rising index with few rising shares was followed by falls and by rises.'),fine('The 50-day average: a share’s average price over the last 50 trading days, where recent days count more. A rising index with few rising shares was followed by falls and by rises.'))}
    </div>
    ${part('mine','C1 R6 K4 K5','My share is down 25% over the last 12 months. Is it only mine?','No: 21 of 100 shares fell further, 79 did better.',[
      one('The Nifty 500 fell 0.8% over the same 12 months, its middle share 9%: half of the 500 did better, half worse. About one in five gained 20% or more.'),
      say('This says how common such a fall is, not whether the share comes back.'),
      sure('The 12 months are exact: the 498 companies in the index on 24 December 2025 that still have a price. In earlier years in which the index moved by less than 5%, 26 of 100 fell further than 25%, on average.')],fig('c-mine',' pic'))}
    ${asks('More about a fallen share',
      ask('R6b R5b K5 K19','Do fallen shares come back?','Of those 20 to 30% below their one-year high, 40 of 100 within a year.',say('Of shares 20 to 30% below their one-year high, 40 in 100 were back at it within a year and 71 within three; of those 30 to 50% below, 23 and 56.')+say('Of the shares in the index on its record day, 26 September 2024, 34 in 100 now stand at or above their price of that day; the middle one is 17% lower.')+fine('In the first picture back means touched once; in the second it is where the shares stand now. It depends on the times. The second picture counts members of the record day, not of today.'),fig('c-come')+fig('c-back'),'back'))}
    ${part('gap','R5 D1 K5','The index is far ahead of its middle share. How does that end?','Five such gaps have closed. In two the middle share caught up.',[
      one('The middle share stands 21% below its own highest close of the past year, the index 3% below its own: 18 points apart, where 11.7 is usual. In the other three cases the middle share did worse than the index.'),
      sure('Five cases since 2010: no percentage, no forecast. In one of the two both fell. The gap can also close without shares rising, because a high drops out after a year.')],
      `<div class="pic stack">${table(['The gap lasted','Nifty 500','Middle share','Against the index'],[['1. Mar 2013 to Mar 2014','+12.5%','+2.9%','did worse'],['2. Jul 2018 to Jan 2020','+5.3%','−14.4%','did worse'],['3. Nov 2020','+9.8%','+11.1%','<b>caught up</b>'],['4. Aug 2022 to Apr 2023','−0.7%','−1.6%','did worse'],['5. Dec 2025 to Apr 2026','−4.3%','−2.2%','<b>caught up</b>'],['Now, since 20 Nov 2026','−1.8%','−2.9%','still open']],'txt')}${fig('c-gap')}</div>`)}
    ${asks('More about how many shares rise',
      ask('M19 M20','Do more shares make new highs or new lows?','New lows, in the week to 24 December: 2.4 of 100 shares more.',say('In the week to 24 December more shares made a one-year low than a one-year high: 2.4 in 100 of the 750, net. In a usual week highs lead by 5.')+say('The most highs on one day since October 2021 were 158, on 31 July 2023; the most lows 272, on 23 March 2026.')+fine('Shares of the 750 on each date. A share counts within 0.1% of its high or low of a year. Most of this is told by the averages above already.')+page('Screener','Which shares they are, on the Screener'),fig('c-net')+fig('c-hilo'),'highs'))}
    <div class="part mp pair" id="bysize" data-f="BS"><p class="q asked">Are smaller shares doing better than the large ones?</p>
      <h2 class="big2" data-f="Y1">In 2026 so far only the 100 largest held up.</h2>
      <p class="say one" data-f="Y1 Y3">To 24 December the middle share of the 100 largest rose 0.3%, that of the other 400 fell 11.2%. The index hides it: that of the 250 small companies rose 7.1%, while their middle share fell 11.2%.</p>
      <div class="pic group"><h3 class="h4"><span data-t="bysizeYear">2026 so far</span>, by size</h3>${fig('c-bysize')}</div>
      <div class="pic group years"><h3 class="h4">Smaller shares against large, every year since 2010</h3><p class="q">By the middle share, in points. Choose a year to see it above.</p>${fig('c-byyear')}</div>
      <div class="side lines" data-f="Y1 Y2"><p class="say" data-f="Y1"><b>Smaller shares did better in 7 of 17 years, worse in&nbsp;10:</b> no more than chance would give.</p><p class="say" data-f="Y2">They did better in 6 of the 7 years in which the Nifty 500 rose 15% or more, and worse in 9 of the other 10.</p>
      ${sure('Nine of the 17 years are too close to call. The line at 15% was drawn after seeing the years, and what a year brings is known only at its end: this describes, it does not predict.')}</div>
      ${fine('Smaller: the companies of the Nifty 500 after its 100 largest. Each year counts the members of the last trading day before it. Dividends are not in. All 500, up to 2021, and all 750, from 2022, are two different sets. “Which sizes led?” below counts by index, not middle share.')}
    </div>
    ${asks('More about the middle share',
      ask('P32 R13 K5 K6 K16','And from one month to five years?','40 of 100 shares beat the index over the last 12 months; 44 is usual.',say('Over the last 12 months the Nifty 500 fell 0.8%, the middle one of its shares 9.1%. A middle share behind the index is the usual case: usually 44 of 100 beat it.')+say('Held for five years, in the middle case of 48 starting quarters since 2010, a third of the shares were below their buying price; the middle share gained 47%, the index 87%.')+fine('Overlapping starts, fewer than three separate five-year stretches. No dividends. The table counts the members of the starting day.'),fig('c-usual')+table(['To 24 December 2026','Nifty 500','Middle share','Beat the index'],[['1 month<small>from 23 November</small>','−0.4%','−2.1%','41 of 100'],['3 months<small>from 24 September</small>','+4.9%','−3.8%','29 of 100'],['6 months<small>from 24 June</small>','+2.3%','−7.3%','34 of 100'],['12 months<small>from 24 December 2025</small>','−0.8%','−9.1%','40 of 100']]),'usual'))}
    <div class="part mp full" id="large" data-f="P32 R13 R4 R4b P33 P30 K13 K8">
      <p class="q asked">Large companies did the lifting. Did they earn it?</p><h2 class="big2">Only in part. Most of their rise is a higher price for the same profit.</h2>
      ${one('Since 1 October the 50 largest rose 12.7%, the yearly profit behind them 5.1%. In the four other sizes profit rose more than the price.')}
      <div class="side">${say('Since the end of September ten companies made more than half of the 500’s net gain in value.')}</div>
      <div class="pic three3">
        <div class="group"><h3 class="h4">Only among the largest did price outrun profit.</h3><p class="q">Since 1 October</p>${fig('c-size1')}${sure('58 trading days and one season of results.')}</div>
        <div class="group"><h3 class="h4">Over three months the largest led, over twelve the micro companies.</h3><p class="q">Points against the 750</p>${fig('c-size2')}</div>
        <div class="group"><h3 class="h4">In every size fewer are above their 200-day average than a month ago.</h3><p class="q"><span data-t="sizes3">Of 100 companies, now and on 23 November</span></p>${fig('c-size3')}</div>
      </div>
    </div>
    ${asks('More about sizes, industries and the strongest shares',
      ask('M29 R4 R4d K15','Which sizes led, and does a lead last?','Over 12 months the micro companies led; since 1 October the 50 largest.',say('Over the last 12 months the 250 micro companies did best against the 750, about 10% ahead; the 50 largest worst, about 3% behind.')+say('The index of the 250 small companies rose 7.4%, 9.5 points more than the 100 largest. Its middle share fell 11%: ten companies made all of the gain.')+say('The lead changes hands: 100 small companies beat the 100 largest in 8 of 14 years since 2013 (2026 to 24 December); neither led more than two years running.'),fig('c-against')),
      ask('R15 R15b M36 K14','Which industries lead: by profit or by price?','Medicines, by price. Their index’s profit fell because of two large companies.',say('The medicine index is up 38% over the last 12 months. The profit behind it fell 8%, because of two large companies; the middle medicine company earned 15% more.')+say('The middle share rose in 2 of 17 industries: among the 51 healthcare companies in the Nifty 500 by 21%, in services by 2%.')+say('In the last 20 trading days 31 of 68 healthcare companies of the 750 made a one-year high and none a low; of 23 power companies none made a high and 8 a low.')+fine('By today’s industry labels.'),fig('c-med')+fig('c-ind')),
      ask('P20b K18 P21 P33 K16','Do the 100 strongest shares still lead?','Against the average share their lead is at its best now. Against the Nifty 500 it is 2% below its best.',say('The 100 strongest: at each month end the 500 are ranked by how strongly and steadily they rose; the first 100 are held to the next month end. In 64 of 100 months since 2010 they beat the average share; in the middle month the difference was +1.1 points. They beat the Nifty 500 in 60 of 100.')+say('Against the average share the deepest fall of their lead was 12.0%, and it took 24 months to come back. Against the Nifty 500 the lead was best in December 2024 and 15% below that in November 2025.')+say('Within the 50 largest companies the ten strongest beat the average of the 50 in only 50 of 100 months since 2016. Within the other sizes the strongest fifth did in 57 to 64 (micro companies since 2021).')+sure('The new best rests on 18 trading days of December; at the end of November it was 1.1% short. Before costs: about 35 of 100 names change each month.'),
        `<div>${fig('c-strong')}<p class="fine">The Dashboard’s line follows the 50 strongest against the Nifty 500 and ends in September 2026, at their best lead. By 24 December they were 3.4% below it.</p></div>`+table(['','100 strongest','Average share','Nifty 500'],[['12 months to November','+12.4%','+2.6%','+1.9%'],['3 months to November','+0.1%','−2.5%','+4.0%'],['November<small>30 October to 30 November</small>','+8.4%','+8.1%','+11.4%'],['December to the 24th','+1.7%','−2.4%','−3.0%']])
        +table(['12 months to November, points','Now','Usual','8 in 10'],[['50 strongest less places 51 to 100','+6.8','+4.7','−2.8 to +18.2'],['50 strongest less the 100 strongest','+3.4','+2.4','−1.5 to +9.2'],['100 strongest less 100 weakest','+8.7','+17.1','−2.9 to +35.0']]),'strong'))}
    ${part('small','R12 R12b R11 R11c R11d K2 K15','How deep do small companies fall, and can I sell?','In the fall of 2020 smaller companies fell deeper, and were harder to sell.',[
      one('Small companies fell 61% to March 2020, the 100 largest 38%. On 23 March 2020 about one small company in four closed stuck at its lowest allowed price.'),
      say('Over the last 12 months 62 of 100 small companies fell, though their index rose 7.4%.'),
      sure('Since April 2016: ten years, one deep fall. Large companies with futures have no fixed limit.')],fig('c-small',' pic'))}
    ${asks('More about selling',
      ask('R11 R11b R11d','And if my share is stuck?','Usually free the next day: 66 of 100 stuck spells lasted one day.',say('A share stuck at its lowest allowed price is usually free the next day: 66 in 100. 17 in 100 stay stuck for three trading days or more; a year after that the share was 8% lower in the middle case, while the middle share of its size was level.')+say('The way out also narrows slowly: the money traded in the middle share of the 250 small fell by 54 to 81% in the two years after each of its three peaks (2018, 2021, 2024).')+fine('Stuck: many want to sell and nobody buys at the lowest price allowed that day. Middle, small and micro companies, worked out from closing prices, not the exchange’s own list. Milder since 2021.'),fig('c-stuck'),'stuck'))}
</div></section>`;

const long=`
<section id="years" class="zone deep tab-d" tabindex="-1" aria-label="The long run"><div class="wrap" style="padding-block-start:var(--s7)">
    ${part('kept','R7 K6 K7','If I had started then: how far under, how long?','After one year a quarter showed a loss. After seven, none so far.',[
      one('One sum, put in once: of all month-end starts since June 1999, 25 of 100 showed a loss after one year, 11 after three and 1 after five.'),
      sure('On past prices, inside one long rise. The starts overlap: four or five great falls make all the losses. No dividends.')],fig('c-kept',' pic'))}
    ${asks('More about starting',
      ask('R7b','How did it go from my own starting month?','The usual starter was once 15% under water.',say('Four in ten were once 20% or more under. In the usual case the last day under cost came about 22 months after the start.')+fine('The usual figures: 271 starts to December 2021.'),fig('c-start'),'start'),
      ask('R20 R20b','What became of the companies of 2010?','39 of 100 beat the index; 27 are below their price of then.',say('Of the 500 companies of January 2010, 39 in 100 have beaten the index since, 27 are below their price of then and 20 have lost more than half. About 100 no longer trade under that name.')+fine('One start. Companies gone are kept at their last price.'),fig('c-2010')))}
    <div id="falls" class="after-asks" tabindex="-1">
    ${part('ten','R8 R1','<span data-t="fallsAsk">When it falls, is it the start of something worse?</span>','Ten times it stood 15% below its record. Twice it then lost more than half of what was left.',[
      one('In the other eight of these ten falls since 1999 the rest of the fall was 21% or less. The two ruinous ones began at the records of 2000 and 2008.'),
      sure('Ten cases, both ruinous ones before 2010. The last bar belongs to today’s wait.')],
      fig('c-ten',' pic'))}
    <div class="part mp year" id="year" tabindex="-1" data-f="R8b K3 K4"><h3 class="h4">Every year since 2000: its deepest fall, and how it ended</h3>${one('In a usual year the index falls about 15% from a high at some point; this year it was 14.8%, on 30 March. Of the 22 full years since 2000 with a fall of 10% or more, 16 still ended higher.')}${fig('c-year',' pic')}</div>
    ${asks('More about falls',
      ask('R8c R8d','What follows a quick fall, 3% in four trading days?','The next three months were rougher than usual, the next year was not.',say('After a fall of 3% or more in four trading days the index fell another 5% within three months in 59 of 100 cases; after any day it does so in 46. A year later it was higher in 77 of 100, after any day in 75. On days when the index falls 2% or more, about nine in ten companies fall.')+fine('Falls since 1999, at least 63 trading days apart.'),
        table(['','After such a fall','After any day'],[['Another 5% lower<small>within three months</small>','59 of 100<small>41 of 70 falls</small>','46 of 100'],['Higher<small>a year later</small>','77 of 100<small>53 of 69 falls</small>','75 of 100']]),'f-four'))}
    </div>
    ${part('saver','R9 K6 K7','Three years of monthly saving, almost nothing?','Three years of monthly saving gave 6.3%. The usual three years gave 24%.',[
      one('That is the gain over the money paid in, in the Nifty 500, not a yearly return. 11 in 100 such stretches ended in a loss.'),
      table(['Monthly for','Now','Usual','Worst','Loss<small>of 100</small>'],[['1 year','+3.7%','+6.2%','−43.6%','28'],['3 years','+6.3%','+24.2%','−35.7%','11'],['5 years','+25.4%','+42.8%','−13.8%','4'],['10 years','+86.6%','+94.3%','+17.5%','0']]),
      sure('Every end month since June 2002; the stretches overlap. No dividends.')],fig('c-save',' pic'),'after-asks')}
    ${asks('More about saving, and about signs',
      ask('R9b R10 R10b K12','Would gold or bonds have done better?','Since the record, yes. From 2008 gold is ahead on price, about level once dividends are counted.',say('₹1 lakh at the start of each year since 2008, ₹19 lakh in all: about ₹67 lakh in the Nifty 500, ₹75 lakh in gold. Once dividends are counted (an estimate) the two are about level.')+say('Since the record of September 2024 gold gained 61%, five-year government bonds 14%, cash 13%; the Nifty 500 lost 3%.')+fine('Level holds for starts from 2008 to 2012; from 2014 on gold is ahead. The record day was the shares’ best day. Gold is now 30% below its own high of 29 January 2026.'),
        fig('c-gold')+table(['','One sum on the record day','36 equal monthly payments'],[['Gold','+61.2%','+29.2%'],['Five-year government bonds','+14.3%','+9.3%'],['Cash fund','+12.6%','–'],['Nifty 500','−3.4%','+6.3%']]),'gold'),
      ask('R19 P22 P28 R16 K17','Does any sign say what comes next?','No. None of eight told the same about the index in both halves of the years.',say('About the index above its 200-day average: to 2012 the month after was better than after other months, since 2013 it was weaker.')+say('Heavy foreign buying: to mid 2021 the Nifty 500 rose in 12 of 14 months after it, against 57 of 100 after other months; since then in 10 of 18, against 62 of 100.')+say('About the 100 strongest shares: after months that ended with the index above that average they led the average share by about 1 point the next month, after the others they did not. A little, not proven.')+fine('A calm month: a day of −2% or worse came in 12 of 100 months after it, in 45 after the roughest. Not shown to work is not proven useless. For the 100 strongest seven readings were tried and four of them overlap: a small effect can be luck.'),
        table(['The sign','What it told'],[['About the index'],['Index above its 200-day average','the opposite in the second half'],['50-day average above the 200-day','the opposite in the second half'],['“Sell in May”: November to April is better','the opposite in the second half'],['December is a good month','gone'],['Heavy foreign buying','the opposite in the second half'],['A very low fear index','the opposite in the second half'],['Index far ahead of its middle share','the opposite in the second half'],['The day after a fall of 2%','the opposite in the second half'],['A calm month','how rough the next one is, not which way'],['About the 100 strongest shares'],['Index above its 200-day average','a little'],['Few shares above their average, or few passing the filters','the same again, weaker'],['Heavy foreign buying, a jump in rising shares, a sharp rebound','nothing']],'txt two2'),'signs'))}
    <div class="last-line" data-f="L2">${one('<b>How often you look changes what you see.</b> A look at the index shows a loss on 44 of 100 days, over a year on 25, over five years on 1.')}</div>
</div></section>`;

const NAV=['Dashboard','Actions','Screener','Portfolio','Market','Indices','Sectors','Watchlist','Backtest','Configuration','Data','Guide'].map(n=>`<li><a href="#${n==='Market'?'today':n.toLowerCase()+'-page'}"${n==='Market'?' aria-current="page"':` data-page="${n}"`}>${n}</a></li>`).join('');
const look=(id,q,a,body)=>`<details class="look" id="${id}"><summary><b>${q}</b> <span>${a}</span></summary><div class="more"><h2 class="h3 deskhead">${q}</h2>${body}</div></details>`;
const body=`<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Market: how the Nifty 500 stands</title>
<meta name="description" content="How Indian shares stand: the wait for a record, profits, who bought and who sold, how many shares rise, and what past years can and cannot say.">
<meta name="theme-color" content="%%day-z1%%" media="(prefers-color-scheme: light)"><meta name="theme-color" content="%%night-z1%%" media="(prefers-color-scheme: dark)">
<style>/*CSS*/</style>
</head>
<body class="no-pick">
<a class="skip" href="#wait">Skip to the first part</a>
<p id="say" class="vh" role="status"></p>
<header class="bar" id="bar"><div class="bar-in">
  <nav class="site" id="site" aria-label="Site"><button class="menu-btn" type="button" popovertarget="menu" aria-controls="menu">${ic('menu')}Market</button><ul id="menu" class="menu" popover="auto">${NAV}</ul></nav>
  <nav class="stops" id="stops" aria-label="Parts of this page"><a href="#today" aria-current="true"><b>Today</b></a><a href="#money"><b>Money</b></a><a href="#shares"><b>Shares</b></a><a href="#years"><b>Years</b></a></nav>
  <p class="asof"><a href="#ages" id="asof"><span class="wide">Prices to the close of </span><span class="slim">Close of </span><b>Thu 24 Dec<span class="wide"> 2026</span></b></a></p>
</div></header>
<main>${today}${money}${shares}${long}</main>
<footer class="foot"><div class="wrap"><div class="ftop">
  ${look('ages','How old each figure is','Prices: 24 December 2026.',`<table class="ages"><tbody><tr><th scope="row">Prices, indices, foreign money</th><td>24 December 2026</td></tr><tr><th scope="row">Indian institutions</th><td>Days to 22 December, months to November 2026</td></tr><tr><th scope="row">Company profits</th><td>Quarter to 30 September 2026</td></tr><tr><th scope="row">Dividends</th><td>Left out of every price</td></tr><tr><th scope="row">Short histories</th><td>Micro companies: 2021. Price for profit: April 2021. Highs and lows: October 2021. Indian institutions: January 2021. Single shares: 2010. The index: June 1999, its levels before 2012 not from the exchange</td></tr></tbody></table>`)}
  <div class="foot-col">${look('whose','Whose shares are counted','Those in the list on each date.',`${say('“The 500” are the companies of the Nifty 500; “the 750” those of the Nifty Total Market, the 500 and 250 micro companies more. A past day counts the companies of that day, not of today, unless a line says otherwise.')}${say('The middle share: half did better, half worse. The average share: every share counts the same. The index: the larger a company, the more it counts.')}${page('Guide','How each figure is worked out, in the Guide')}`)}
  ${look('drawn','How this page is drawn','Blue: the market.',`<ul class="kinds"><li><span><i class="key mkt"></i><b>Blue:</b> the market, its indices and its shares</span></li><li><span><i class="key" style="background:var(--ink)"></i><b>The colour of the text:</b> what is read beside it, named where it stands</span></li><li><span><i class="key" style="background:var(--ink2)"></i><b>Grey:</b> averages, usual figures, what one compares with</span></li></ul>`)}</div>
</div>${legal}</div></footer>
${icons}<noscript><p>This page draws its figures with JavaScript. Please turn it on.</p></noscript>
<script>/*JS*/</script>
</body>
</html>`;
fs.writeFileSync(at('market.body.html'),body);
const html=named(body).replace('/*CSS*/',()=>theme()+'\n'+txt('market.css')).replace('/*JS*/',()=>script([txt('data.js'),txt('market.js')]));
fs.writeFileSync(at('../market.html'),html);console.log('market.html',(Buffer.byteLength(html)/1024).toFixed(0)+' KB');
