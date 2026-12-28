. v3/pr.sh 2>/dev/null; TRx="$TR"; TSx="$TS2"; . v4/pr.sh; s=v4/stills
./v4/v.sh kl PR 4 $s/P_35.png v3/stills/k_K1.png "$GL$TRx" &
./v4/v.sh kl PS 5 $s/P_35.png - "$GL The hand slowly tilts the phone by a few degrees and back. $TSx" &
./v4/g.sh nb RF "$PT" & wait
