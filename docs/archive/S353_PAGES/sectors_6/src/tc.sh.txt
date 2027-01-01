# theme_check on this folder's files, under the names the theme's check expects
cd "$(dirname "$0")";T=../tmp/tc;mkdir -p $T;cp theme.css theme.js theme_check.js $T/;cat page.css sectors.css > $T/${1:-indices}.css;cp ${1:-indices}.html $T/${1:-indices}.body.html;cat common.js ${1:-indices}.js > $T/${1:-indices}.js;node $T/theme_check.js ${1:-indices}
