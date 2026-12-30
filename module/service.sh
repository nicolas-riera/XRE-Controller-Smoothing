#!/system/bin/sh
# Surveille le service de suivi après le démarrage. S'il redémarre en boucle,
# la bibliothèque d'origine est rétablie au prochain démarrage.
MODDIR=${0%/*}
. "$MODDIR/common.sh"

(
  i=0
  while [ "$(getprop sys.boot_completed)" != 1 ]; do
    i=$((i + 1)); [ $i -gt 150 ] && exit 0
    sleep 2
  done

  if [ "$(cat "$MODDIR/state" 2>/dev/null)" != active ]; then
    # Pas de bibliothèque modifiée : on revient aussi au réglage d'origine.
    case "$(getprop $PROP)" in ''|0) ;; *) setprop $PROP 0 ;; esac
    exit 0
  fi

  sleep 20
  last=$(/system/bin/pidof $PROC); bad=0; i=0
  while [ $i -lt 12 ]; do
    sleep 10
    now=$(/system/bin/pidof $PROC)
    [ -n "$now" ] && [ "$now" = "$last" ] || bad=$((bad + 1))
    last=$now; i=$((i + 1))
  done

  if [ $bad -ge 3 ]; then
    touch "$MODDIR/skip_mount"
    echo safety > "$MODDIR/state"
    setprop $PROP 0
    log -t XreSmoothing "service de suivi instable ($bad) : retour a l'origine au prochain demarrage"
  else
    echo 0 > "$MODDIR/boot_count"
  fi
) &
exit 0
