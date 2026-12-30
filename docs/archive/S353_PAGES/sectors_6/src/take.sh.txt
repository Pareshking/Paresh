# takes over the parts shared with Indices (theme.css, common.js, page.css), without the rules only its table of six uses
cd "$(dirname "$0")";I=../../fin_indices/src;cp $I/common.js $I/theme.css .;grep -v '^\.ce' $I/page.css > page.css;cmp $I/theme.js theme.js
