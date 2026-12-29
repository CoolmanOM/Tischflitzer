cd /home/claude/kart
for i in sandburg baumhaus gartenteich laube; do python3 bl/garten.py $i voll > /tmp/voll_$i.log 2>&1 && python3 bl/gartenfertig.py $i > /tmp/fertig_$i.log 2>&1; date >> /tmp/voll_$i.log; done; echo ENDE > /tmp/voll_ende
