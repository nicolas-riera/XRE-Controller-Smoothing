# Copie la bibliothèque de l'appareil, y applique 3 petites modifications et
# vérifie le SHA-256 avant et après. Toute différence annule l'installation.
. "$MODPATH/common.sh"

[ "$ARCH" = arm64 ] || abort "! Architecture $ARCH non prise en charge (arm64 requis)"
[ "$API" = 32 ] || abort "! API $API non prise en charge (32 requis)"
[ -f "$LIB" ] || abort "! $LIB introuvable"

NEW="$MODPATH/system/vendor/lib64/libcrtracking.so"
mkdir -p "${NEW%/*}" || abort "! Création du dossier impossible"

CUR=$(sha_of "$LIB")
case "$CUR" in
  "$ORIG_SHA")
    ui_print "- libcrtracking.so d'origine reconnue"
    cp "$LIB" "$NEW" || abort "! Copie impossible"
    # Adresses en décimal : 0x18a4bc, 0x21bd70, 0x19d238
    for p in cave.bin:1615036 hook_appchange.bin:2211184 hook_blend.bin:1692216; do
      dd if="$MODPATH/patch/${p%%:*}" of="$NEW" bs=1 seek="${p##*:}" conv=notrunc 2>/dev/null ||
        abort "! Échec de la modification ${p%%:*}"
    done
    ;;
  "$PATCHED_SHA")
    ui_print "- Mise à jour du module : bibliothèque déjà modifiée, reprise"
    cp "$LIB" "$NEW" || abort "! Copie impossible"
    ;;
  *)
    ui_print "! libcrtracking.so inconnue : $CUR"
    abort "! Version du système non prise en charge, rien n'a été installé"
    ;;
esac

[ "$(sha_of "$NEW")" = "$PATCHED_SHA" ] || abort "! SHA-256 final incorrect, rien n'a été installé"

rm -rf "$MODPATH/patch"
set_perm_recursive "$MODPATH" 0 0 0755 0644
set_perm "$NEW" 0 0 0644 u:object_r:vendor_file:s0
for s in ctl.sh post-fs-data.sh service.sh uninstall.sh; do set_perm "$MODPATH/$s" 0 0 0755; done

ui_print "- Niveau actuel conservé (1 = origine par défaut)"
ui_print "- Redémarrez, puis : su -c 'sh /data/adb/modules/$MODID/ctl.sh status'"
