#!/bin/bash
# render queue: processes episode dirs listed in /tmp/q.txt in order; done list in /tmp/qdone.txt
cd /home/claude/apt13; touch /tmp/q.txt /tmp/qdone.txt
while true; do
  d=$(grep -vxF -f /tmp/qdone.txt /tmp/q.txt | head -1)
  if [ -z "$d" ]; then sleep 20; continue; fi
  bash make.sh $d >> /tmp/q.log 2>&1 && echo $d >> /tmp/qdone.txt || { echo "FAIL $d" >> /tmp/q.log; echo $d >> /tmp/qdone.txt; }
done
