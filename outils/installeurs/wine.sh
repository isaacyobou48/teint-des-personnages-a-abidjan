#!/bin/bash
ICI=$(cd "$(dirname "$0")" && pwd); DEPOT=$(cd "$ICI/../.." && pwd); S=${BABI_TRAVAIL:-$DEPOT/travail}; INSTALLEURS=${INSTALLEURS:-$DEPOT/installeurs}; exec env -i HOME=$S/wh PATH=/usr/bin:/bin LANG=C.UTF-8 LC_ALL=C.UTF-8 DISPLAY=$DISPLAY XAUTHORITY=$XAUTHORITY WINEPREFIX=$S/wi WINEDEBUG=${WD:--all} WINEDLLOVERRIDES="mscoree,mshtml=" wine "$@"
