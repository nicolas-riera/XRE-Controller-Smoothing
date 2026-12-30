#!/system/bin/sh
# Interface de contrôle (root). Voir README.md.
#   ctl.sh get | set <0-3> | status | reset
# Codes de sortie : 0 ok, 2 argument invalide, 3 module inactif, 4 écriture impossible
MODDIR=${0%/*}
. "$MODDIR/common.sh"

# Niveau utilisateur (lissage croissant) <-> valeur de la propriété
to_prop()  { case "$1" in 0) echo 3 ;; 1) echo 0 ;; 2) echo 1 ;; 3) echo 2 ;; *) return 1 ;; esac; }
to_level() { case "$1" in 3) echo 0 ;; ''|0) echo 1 ;; 1) echo 2 ;; 2) echo 3 ;; *) echo -1 ;; esac; }
state() {
  s=$(cat "$MODDIR/state" 2>/dev/null)
  [ -e "$MODDIR/disable" ] || [ -e "$MODDIR/remove" ] && s=disabled
  if [ "$s" = active ] && [ "$(sha_of "$LIB")" != "$PATCHED_SHA" ]; then s=not_mounted; fi
  echo "${s:-reboot_needed}"
}

case "$1" in
  get)
    to_level "$(getprop $PROP)"
    ;;
  set)
    v=$(to_prop "$2") || { echo "error=bad_level"; exit 2; }
    s=$(state)
    # Module inactif : seul le retour au niveau d'origine est accepté.
    if [ "$s" != active ] && [ "$2" != 1 ]; then echo "error=inactive"; echo "state=$s"; exit 3; fi
    setprop $PROP "$v"
    [ "$(getprop $PROP)" = "$v" ] || { echo "error=write_failed"; exit 4; }
    echo "level=$2"
    echo "applies=next_app_switch_or_controller_reconnect"
    ;;
  status)
    echo "level=$(to_level "$(getprop $PROP)")"
    echo "min=0"; echo "max=3"; echo "default=1"
    echo "state=$(state)"
    ;;
  reset)
    setprop $PROP 0
    if [ "$(cat "$MODDIR/state" 2>/dev/null)" = safety ]; then
      echo 0 > "$MODDIR/boot_count"; echo reboot_needed > "$MODDIR/state"
    fi
    echo "level=1"; echo "state=$(state)"
    ;;
  *)
    echo "usage: ctl.sh get | set <0-3> | status | reset"; exit 2
    ;;
esac
