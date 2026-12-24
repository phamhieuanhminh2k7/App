# from the app's folder: bash ".../blocks/run.sh" check | sheet [from to step] | stills t t t
D="research/kinds by skill/map story"; (cd "$D/remake/blocks" && python make.py) || exit 1
c=$1; shift
if [ $c = check ]; then node "$D/tool/map.mjs" check "$D/remake/blocks/film.json" | grep -v '(paint)$' | grep -v '^camera' | grep -v '(paint) at' | sed -n '/^WRONG/,/^54/p;/FAULTS/,$p;/No fault/p' ; else node "$D/tool/map.mjs" $c "$D/remake/blocks/film.json" "$D/remake/blocks/$c.jpg" "$@" && cp "$D/remake/blocks/$c.jpg" C:/Users/Quan/kinds-work/map/look/blocks/; fi
