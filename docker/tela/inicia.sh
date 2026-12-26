rm -f /tmp/.X11-unix/X1 /tmp/.X1-lock          # restos de uma parada forçada

# Monitor :1. Sem senha, porque só escuta dentro do container
Xtigervnc :1 -geometry "${TELA:-1600x900}" -depth 24 -ac \
    -SecurityTypes None -localhost -extension MIT-SHM &
until [ -S /tmp/.X11-unix/X1 ]; do sleep 0.2; done

DISPLAY=:1 openbox &
exec websockify --web /usr/share/novnc 6080 localhost:5901
