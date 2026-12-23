# from the app's folder: sh ".../argument/go.sh" check | sheet [from to step] | stills ...
D="research/kinds by skill/map story"; A="$D/remake/argument"; L=/c/Users/Quan/kinds-work/map/look/argument
(cd "$A" && python make_film.py) || exit 1
c=$1; shift
case $c in check) node "$D/tool/map.mjs" check "$A/film.json";; *) node "$D/tool/map.mjs" $c "$A/film.json" "$A/_$c.jpg" "$@"; cp "$A/_$c.jpg" $L/;; esac
