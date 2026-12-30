# Constantes partagées par les scripts du module.
PROP=persist.tracking.feature.cr.hwlpf
LIB=/vendor/lib64/libcrtracking.so
ORIG_SHA=194d9ee295894d8ba0075451a7074b5ba19d660c64d156206d58da3c530eb1e6
PATCHED_SHA=17043eece632017b16e6e2bb18dbd38eb40cd90c6b5f19b585fdf68ff641df47
PROC=com.htc.vr.device.ser

sha_of() { sha256sum "$1" 2>/dev/null | cut -d' ' -f1; }
