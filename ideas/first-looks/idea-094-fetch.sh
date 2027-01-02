#!/bin/bash
# idea-094-fetch.sh [folder]: fetches what idea 94's count reads, from one fixed commit. It prints how many files came, nothing about what is in them.
set -u; D=${1:-/tmp/i94}; B=https://raw.githubusercontent.com/openai/math/a2bbc6fd79ca59f967fa6599169d1e688ca75185
mkdir -p $D/docs $D/lean; cd $D
[ -s CONTENTS.md ] || curl -s -o CONTENTS.md $B/CONTENTS.md
grep -o "lean/docs/[0-9]*\.md" CONTENTS.md | sort -u | sed 's#lean/docs/##' > pages.txt
xargs -P 6 -I{} sh -c "[ -s docs/{} ] || curl -s -f -o docs/{} $B/lean/docs/{} || echo {} >> failed-pages.txt" < pages.txt
grep -oh "\.\./ComparatorChallenges/[^)# ]*\.lean" docs/*.md | sed 's#\.\./ComparatorChallenges/##' | sort -u > leanfiles.txt
while read f; do echo "$f $(echo "$f" | sed 's#/#__#g')"; done < leanfiles.txt > leanmap.txt
xargs -P 6 -L 1 sh -c "[ -s lean/\$1 ] || curl -s -f -o lean/\$1 $B/lean/ComparatorChallenges/\$0 || echo \$0 >> failed-lean.txt" < leanmap.txt
curl -s -f -o comparator-README.md $B/lean/ComparatorChallenges/README.md || true
echo "pages listed $(wc -l < pages.txt), fetched $(ls docs | wc -l); lean files listed $(wc -l < leanfiles.txt), fetched $(ls lean | wc -l); failed pages $(cat failed-pages.txt 2>/dev/null | wc -l), failed lean files $(cat failed-lean.txt 2>/dev/null | wc -l)"
