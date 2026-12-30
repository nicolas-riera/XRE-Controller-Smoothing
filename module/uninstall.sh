#!/system/bin/sh
# Retire le réglage persistant (absent d'origine). Le montage disparaît avec le module.
PROP=persist.tracking.feature.cr.hwlpf
resetprop -p --delete $PROP 2>/dev/null
(
  i=0
  while [ "$(getprop sys.boot_completed)" != 1 ] && [ $i -lt 150 ]; do sleep 2; i=$((i + 1)); done
  resetprop -p --delete $PROP 2>/dev/null
) &
exit 0
