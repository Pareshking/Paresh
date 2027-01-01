. ../venv/bin/activate; export NODE_PATH=$(npm root -g); D=$(realpath ../build19/docs/archive); B=http://127.0.0.1:8673
live(){ node shot.cjs "$B/$2" l/$1$3 $3 light "$4"; }
draw(){ node shot.cjs "file://$D/S353_PAGES/$2" d/$1$3 $3 light "$4"; }
live dash '' 1280; node shot.cjs "file://$D/S350_PANEL_2026-12-28/design_d/dashboard.html" d/dash1280 1280
for p in market stock screener portfolio actions sectors indices watchlist data guide; do
 u=$p; [ $p = stock ] && u='stock?stock=SAILIFE'
 for w in 390 1280; do live $p "$u" $w; draw $p ${p}_6/$p.html $w; done
done
live itc 'stock?stock=ITC' 390; live itc 'stock?stock=ITC' 1280
for p in '' market stock?stock=SAILIFE screener portfolio actions sectors indices watchlist data guide; do n=${p%%\?*}; n=${n:-dash}; 
 for w in 390 1280; do node shot.cjs "$B/$p" l/${n}open$w $w light open; done; done
echo ALLDONE
