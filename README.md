# Guardianes del Agua

Prototipo educativo 2D creado con Python y Pygame. En el primer nivel, el
jugador pilota un dron submarino recuperador y recoge residuos para mejorar la
calidad del agua de una laguna.

## Requisitos

- Python 3.10 o posterior.
- pip, incluido normalmente con Python.

## Instalación

Abre una terminal en la carpeta `33_Proyecto Guardianes del Agua` y crea un
entorno virtual:

```powershell
py -m venv .venv
```

Actívalo en Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

En macOS o Linux, actívalo con:

```sh
source .venv/bin/activate
```

Instala las dependencias del proyecto:

```sh
python -m pip install -r requirements.txt
```

## Ejecución

Desde la carpeta del proyecto, con el entorno virtual activado, ejecuta:

```sh
python -m src.main
```

Se abrirá una ventana de 1280 × 720 píxeles.

## Controles

### Menú

- **Enter** o **barra espaciadora**: comenzar.
- **Clic izquierdo** en el botón **Comenzar**: comenzar.

### Nivel

- **Flechas** o **W/A/S/D**: mover al personaje.
- Recoge los diez residuos, que flotan suavemente con la corriente, para
  aumentar la calidad del agua.
- Al recoger el último residuo se completa el nivel y aparece una pantalla de
  victoria con confeti, peces felices, burbujas ascendentes y medalla.
- La pantalla de victoria incluye residuos recuperados, salud restante, calidad
  del agua y una breve enseñanza sobre el cuidado del agua, con emojis como
  incentivos visuales.
- Al completar el nivel se reproduce `assets/audio/sonido_de_victoria.wav`
  una sola vez por partida.
- La música `assets/audio/sonido_aventura_loop.wav` suena en bucle mientras
  se juega a volumen moderado y se detiene al completar o salir del nivel.
- Cada residuo recuperado reproduce `assets/audio/recoleccion_residuo1.wav`
  como efecto independiente, sin interrumpir la música de aventura.
- Al recibir daño de una burbuja o al tocar un volcán se reproduce
  `assets/audio/danio_burbuja_maligna.wav` en otro canal independiente. Este
  efecto puede coincidir con el sonido de recolección.
- Los peces son aliados: tocarlos no resta salud. El mensaje del juego invita a
  respetar su espacio.
- La contaminación que limpias proviene de residuos humanos. Las burbujas de
  los volcanes son un fenómeno natural, no basura ni contaminación.
- Si la salud llega a cero, el dron recupera automáticamente parte de su
  energía y obtiene unos segundos de protección para poder continuar.
- En la pantalla de victoria puedes hacer clic en **Jugar otra vez** o
  **Volver al inicio**. También puedes usar **Enter** para reiniciar y
  **Escape** para volver al menú.
- A medida que mejora la calidad del agua, crecen plantas acuáticas en el fondo
  y los peces recuperan colores vivos; el suelo submarino pasa gradualmente de
  un tono oscuro a verde musgo.
- Respeta a los peces móviles y evita el contacto con los tres volcanes y sus
  burbujas naturales. Los peligros del volcán pueden reducir la salud; el
  contacto con un volcán separa al dron y lo impulsa brevemente en dirección
  opuesta, con ondas visuales en el punto de impacto, antes de devolverle el
  control.
- Las burbujas volcánicas suben en línea recta, tienen tamaños variables y
  desaparecen al llegar a la superficie; no son residuos humanos.
- Tras recibir daño, tienes un segundo de invulnerabilidad. Al recuperarse de
  salud cero, la protección dura tres segundos.
- Al recuperarse de salud cero, el dron vuelve con energía y puedes seguir
  limpiando sin perder el progreso.
- **Comenzar** inicia una partida nueva desde el menú.
- **Escape**: volver al menú.
- Cerrar la ventana: salir del juego.

El medidor y el color del agua muestran su estado: contaminada, en recuperación
y saludable. A medida que se limpia, brotan plantas acuáticas de distintos
tamaños y los peces recuperan sus colores. Los mensajes dan retroalimentación
al recoger residuos o recibir daño; puedes seguir limpiando después de un error.

## Ejecutar las pruebas

Desde la carpeta del proyecto, ejecuta:

```sh
python -m unittest discover -s tests -v
```

Las pruebas incluyen recuperación al llegar a salud cero, fauna sin daño,
retorno al menú y una partida nueva completa.
