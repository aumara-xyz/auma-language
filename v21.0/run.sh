#!/bin/sh
# Write every generated page and run every test. After a change, run src/lock.py --write.
cd "$(dirname "$0")" && for s in count spec twenty hands duel holes back week offer build heart; do python3 -B src/$s.py > /dev/null || { echo "$s failed"; exit 1; }; done
python3 -B src/heart.py | tee -a /dev/stderr | grep -q '^GREEN' || { echo 'the heart is not GREEN'; exit 1; }
python3 -B truth/check.py > /dev/null || { echo 'the truth layer does not hold'; exit 1; }
# The test classes don't depend on each other, so they run side by side.
cd tests && out=$(grep '^class ' test_core.py test_edition.py | sed 's/\.py:class \([A-Za-z]*\).*/.\1/' | xargs -P 8 -I{} sh -c 'python3 -B -m unittest {} 2>&1 | sed "s/^/{}: /" | grep -E ": (OK|FAILED|FAIL|ERROR|Ran|.*Error)"')
echo "$out"
echo "$out" | grep -qE ': (FAILED|FAIL|ERROR|.*Error)' && exit 1
exit 0
