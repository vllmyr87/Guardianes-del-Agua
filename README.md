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
- Como celebración visual, los volcanes se convierten en jardines submarinos
  de roca, algas y pequeños corales; siguen siendo elementos naturales, no
  contaminación.
- La pantalla de victoria celebra los residuos recuperados, la calidad del agua
  y una breve enseñanza sobre su cuidado.
- Al completar el nivel se reproduce `assets/audio/sonido_de_victoria.wav`
  una sola vez por partida.
- La música `assets/audio/sonido_aventura_loop.wav` suena en bucle mientras
  se juega a volumen moderado y se detiene al completar o salir del nivel.
- Cada residuo recuperado reproduce `assets/audio/recoleccion_residuo1.wav`
  como efecto independiente, sin interrumpir la música de aventura.
- Al tocar un peligro natural se reproduce
  `assets/audio/danio_burbuja_maligna.wav` como aviso. El sonido puede coincidir
  con el de recolección y no representa una pérdida de puntos.
- Los peces son aliados: puedes acercarte para observarlos. El mensaje invita a
  respetar su espacio.
- La contaminación que limpias proviene de residuos humanos. Las burbujas de
  los volcanes son un fenómeno natural, no basura ni contaminación.
- Los peligros son avisos de exploración, no castigos: no hay puntos de salud ni
  se pierde el progreso. El contacto con un volcán separa e impulsa brevemente
  al dron; al tocar una burbuja, esta desaparece y muestra una pista amable.
- En la pantalla de victoria puedes hacer clic en **Jugar otra vez** o
  **Volver al inicio**. También puedes usar **Enter** para reiniciar y
  **Escape** para volver al menú.
- A medida que mejora la calidad del agua, crecen plantas acuáticas en el fondo
  y los peces recuperan colores vivos; el suelo submarino pasa gradualmente de
  un tono oscuro a verde musgo.
- Respeta a los peces móviles y explora alrededor de los tres volcanes y sus
  burbujas naturales. El contacto con un volcán muestra ondas visuales en el
  punto de impacto antes de devolver el control al jugador.
- Las burbujas volcánicas suben en línea recta, tienen tamaños variables y
  desaparecen al llegar a la superficie; no son residuos humanos.
- **Comenzar** inicia una partida nueva desde el menú.
- **Escape**: volver al menú.
- Cerrar la ventana: salir del juego.

El medidor y el color del agua muestran su estado: contaminada, en recuperación
y saludable. A medida que se limpia, brotan plantas acuáticas de distintos
tamaños y los peces recuperan sus colores. Los mensajes dan pistas al recoger
residuos o acercarse a un peligro, sin interrumpir la misión.

## Ejecutar las pruebas

Desde la carpeta del proyecto, ejecuta:

```sh
python -m unittest discover -s tests -v
```

Las pruebas incluyen contactos sin penalización, fauna aliada, retorno al menú
y una partida nueva completa.
