#!/system/bin/sh
# Exécuté avant le montage des modules : décide si la bibliothèque est montée.
# Le moindre doute crée skip_mount, donc comportement d'origine.
MODDIR=${0%/*}
. "$MODDIR/common.sh"

skip() { touch "$MODDIR/skip_mount"; echo "$1" > "$MODDIR/state"; exit 0; }

[ "$(cat "$MODDIR/state" 2>/dev/null)" = safety ] && skip safety

n=$(cat "$MODDIR/boot_count" 2>/dev/null)
case "$n" in ''|*[!0-9]*) n=0 ;; esac
[ "$n" -ge 3 ] && skip safety

[ "$(sha_of "$LIB")" = "$ORIG_SHA" ] || skip incompatible
[ "$(sha_of "$MODDIR/system$LIB")" = "$PATCHED_SHA" ] || skip corrupt

# Remis à 0 par service.sh quand le suivi est stable.
echo $((n + 1)) > "$MODDIR/boot_count" || skip corrupt
rm -f "$MODDIR/skip_mount"
echo active > "$MODDIR/state"
exit 0
