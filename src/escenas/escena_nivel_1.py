"""Primera escena jugable del proyecto Guardianes del Agua."""

import logging
import math
from pathlib import Path

import pygame

from Entidades import EnemigoVolcan, Jugador, Pez, PlantaAcuatica, ResiduoFlotante
from ..config import ALTO_VENTANA, ANCHO_VENTANA, COLOR_FONDO, COLOR_TEXTO
from ..gestor_escenas import EstadoEscena, GestorEscenas
from .escena_base import EscenaBase

_LOGGER = logging.getLogger(__name__)


class _OndaImpacto:
    """Efecto visual breve de ondas expansivas en el punto de contacto."""

    DURACION = 0.42
    RADIO_INICIAL = 5
    RADIO_MAXIMO = 38
    COLOR = (122, 229, 244)

    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y
        self.tiempo = 0.0

    def actualizar(self, delta_time: float) -> bool:
        self.tiempo += delta_time
        return self.tiempo < self.DURACION

    def dibujar(self, pantalla: pygame.Surface) -> None:
        progreso = min(self.tiempo / self.DURACION, 1.0)
        radio = round(
            self.RADIO_INICIAL
            + (self.RADIO_MAXIMO - self.RADIO_INICIAL) * progreso
        )
        alpha = round(210 * (1.0 - progreso))
        diametro = radio * 2 + 6
        centro = (diametro // 2, diametro // 2)
        capa = pygame.Surface((diametro, diametro), pygame.SRCALPHA)
        pygame.draw.circle(capa, (*self.COLOR, alpha), centro, radio, width=3)
        pygame.draw.circle(
            capa,
            (*self.COLOR, alpha // 2),
            centro,
            max(1, radio - 8),
            width=1,
        )
        pantalla.blit(capa, (self.x - centro[0], self.y - centro[1]))


class _OndaBurbuja:
    """Onda acuática pequeña y suave al contacto con una burbuja."""

    DURACION = 0.3
    RADIO_INICIAL = 2
    RADIO_MAXIMO = 15
    COLOR = (165, 235, 239)

    def __init__(self, x: int, y: int) -> None:
        self.x = x
        self.y = y
        self.tiempo = 0.0

    def actualizar(self, delta_time: float) -> bool:
        self.tiempo += delta_time
        return self.tiempo < self.DURACION

    def dibujar(self, pantalla: pygame.Surface) -> None:
        progreso = min(self.tiempo / self.DURACION, 1.0)
        radio = round(
            self.RADIO_INICIAL
            + (self.RADIO_MAXIMO - self.RADIO_INICIAL) * progreso
        )
        alpha = round(125 * (1.0 - progreso))
        diametro = radio * 2 + 4
        centro = (diametro // 2, diametro // 2)
        capa = pygame.Surface((diametro, diametro), pygame.SRCALPHA)
        pygame.draw.circle(capa, (*self.COLOR, alpha), centro, radio, width=2)
        pygame.draw.circle(
            capa,
            (*self.COLOR, alpha // 2),
            centro,
            max(1, radio - 5),
            width=1,
        )
        pantalla.blit(capa, (self.x - centro[0], self.y - centro[1]))


class EscenaNivel1(EscenaBase):
    """Nivel inicial con una actividad breve de limpieza del agua."""

    TECLAS_MOVIMIENTO = frozenset(
        (
            pygame.K_LEFT,
            pygame.K_RIGHT,
            pygame.K_UP,
            pygame.K_DOWN,
            pygame.K_a,
            pygame.K_d,
            pygame.K_w,
            pygame.K_s,
        )
    )
    CALIDAD_INICIAL = 25
    CALIDAD_MAXIMA = 100
    LIMITE_SUPERIOR_LAGUNA = 148
    COLOR_AGUA_CONTAMINADA = (89, 107, 78)
    COLOR_AGUA_LIMPIA = (29, 164, 203)
    COLOR_SUELO_CONTAMINADO = EnemigoVolcan.COLOR_CUERPO
    COLOR_SUELO_MUSGO = (104, 139, 71)
    VOLUMEN_MUSICA_AVENTURA = 0.35
    VELOCIDAD_EMPUJE_VOLCAN = 210.0
    DURACION_EMPUJE_VOLCAN = 0.22

    def __init__(self, gestor_escenas: GestorEscenas) -> None:
        self._gestor_escenas = gestor_escenas
        self.reiniciar()

    def reiniciar(self) -> None:
        """Recrea el estado inicial del nivel para comenzar una partida nueva."""
        self._jugador = Jugador(x=120, y=165)
        self._teclas_movimiento: set[int] = set()
        self._fuente = pygame.font.Font(None, 32)
        self._fuente_ui = pygame.font.Font(None, 25)
        self._fuente_mensaje = pygame.font.Font(None, 28)
        self._fuente_titulo_resultado = pygame.font.Font(None, 60)
        self._fuente_subtitulo_resultado = pygame.font.Font(None, 34)
        self._fuente_dato_resultado = pygame.font.Font(None, 30)
        self._fuente_boton = pygame.font.Font(None, 31)
        self._suelo = pygame.Rect(0, ALTO_VENTANA - 80, ANCHO_VENTANA, 80)
        self._area_juego = pygame.Rect(
            0,
            self.LIMITE_SUPERIOR_LAGUNA,
            ANCHO_VENTANA,
            self._suelo.top - self.LIMITE_SUPERIOR_LAGUNA,
        )
        self._residuos = [
            ResiduoFlotante(pygame.Rect(350, 205, 22, 38), "Botella"),
            ResiduoFlotante(pygame.Rect(820, 240, 36, 28), "Lata", 0.6),
            ResiduoFlotante(pygame.Rect(1080, 350, 38, 30), "Bolsa", 1.2),
            ResiduoFlotante(pygame.Rect(840, 500, 24, 40), "Botella", 1.8),
            ResiduoFlotante(pygame.Rect(360, 560, 38, 28), "Lata", 2.4),
            ResiduoFlotante(pygame.Rect(150, 300, 38, 30), "Bolsa", 3.0),
            ResiduoFlotante(pygame.Rect(520, 390, 22, 38), "Botella", 3.6),
            ResiduoFlotante(pygame.Rect(1020, 215, 38, 30), "Bolsa", 4.2),
            ResiduoFlotante(pygame.Rect(670, 550, 36, 28), "Lata", 4.8),
            ResiduoFlotante(pygame.Rect(100, 500, 22, 38), "Botella", 5.4),
        ]
        self._total_residuos = len(self._residuos)
        limite_pez_izquierdo = 13
        limite_pez_derecho = ANCHO_VENTANA - 13 - Pez.ANCHO
        self._peces = [
            Pez(610, 205, 72.0, limite_pez_izquierdo, limite_pez_derecho, (55, 207, 183)),
            Pez(155, 390, -88.0, limite_pez_izquierdo, limite_pez_derecho, (255, 139, 90)),
            Pez(650, 435, 104.0, limite_pez_izquierdo, limite_pez_derecho, (113, 168, 255)),
            Pez(980, 510, -76.0, limite_pez_izquierdo, limite_pez_derecho, (226, 115, 190)),
        ]
        self._flora: list[tuple[int, PlantaAcuatica]] = [
            (35, PlantaAcuatica(95, self._suelo.top, 42, 18, (37, 91, 67))),
            (40, PlantaAcuatica(270, self._suelo.top, 74, 24, (42, 105, 72))),
            (55, PlantaAcuatica(445, self._suelo.top, 118, 30, (35, 91, 63))),
            (65, PlantaAcuatica(615, self._suelo.top, 58, 22, (48, 113, 74))),
            (75, PlantaAcuatica(790, self._suelo.top, 132, 32, (37, 98, 68))),
            (85, PlantaAcuatica(970, self._suelo.top, 88, 27, (44, 108, 72))),
            (95, PlantaAcuatica(1155, self._suelo.top, 49, 20, (39, 93, 65))),
        ]
        limite_volcan_izquierdo = 8
        limite_volcan_derecho = ANCHO_VENTANA - limite_volcan_izquierdo - EnemigoVolcan.ANCHO
        self._volcanes = [
            EnemigoVolcan(
                150,
                575,
                64.0,
                limite_volcan_izquierdo,
                limite_volcan_derecho,
                self.LIMITE_SUPERIOR_LAGUNA,
            ),
            EnemigoVolcan(
                600,
                575,
                -82.0,
                limite_volcan_izquierdo,
                limite_volcan_derecho,
                self.LIMITE_SUPERIOR_LAGUNA,
            ),
            EnemigoVolcan(
                1050,
                575,
                96.0,
                limite_volcan_izquierdo,
                limite_volcan_derecho,
                self.LIMITE_SUPERIOR_LAGUNA,
            ),
        ]
        self._calidad_agua = self.CALIDAD_INICIAL
        self._actualizar_colores_peces()
        self._mensaje = ""
        self._tiempo_mensaje = 0.0
        self._partida_terminada = False
        self._nivel_completado = False
        self._tiempo_resultado = 0.0
        self._ondas_impacto: list[_OndaImpacto | _OndaBurbuja] = []
        self._musica_aventura_cargada = False
        self._sonido_victoria_reproducido = False
        self._boton_jugar_otra_vez = pygame.Rect(360, 545, 260, 58)
        self._boton_volver_menu = pygame.Rect(660, 545, 260, 58)
        self._hover_boton_resultado: pygame.Rect | None = None
        self._sonido_victoria: pygame.mixer.Sound | None = None
        self._sonido_recoleccion: pygame.mixer.Sound | None = None
        self._sonido_aviso: pygame.mixer.Sound | None = None
        self._cargar_sonido_victoria()
        self._cargar_sonido_recoleccion()
        self._cargar_sonido_aviso()

    def al_activar(self) -> None:
        """Inicia la música ambiental al entrar en una partida activa."""
        self._iniciar_musica_aventura()

    def al_desactivar(self) -> None:
        """Detiene los sonidos del nivel al salir de la escena."""
        self._teclas_movimiento.clear()
        self._detener_musica_aventura()
        self._detener_sonido_victoria()
        self._detener_sonido_recoleccion()
        self._detener_sonido_aviso()

    @property
    def calidad_agua(self) -> int:
        """Porcentaje actual de calidad del agua."""
        return self._calidad_agua

    def manejar_evento(self, evento: pygame.event.Event) -> None:
        """Procesa entrada para el prototipo del nivel inicial."""
        if self._partida_terminada:
            if evento.type == pygame.MOUSEMOTION:
                self._hover_boton_resultado = None
                for boton in (
                    self._boton_jugar_otra_vez,
                    self._boton_volver_menu,
                ):
                    if boton.collidepoint(evento.pos):
                        self._hover_boton_resultado = boton
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if self._boton_jugar_otra_vez.collidepoint(evento.pos):
                    self._detener_sonido_victoria()
                    self._detener_sonido_recoleccion()
                    self._detener_sonido_aviso()
                    self.reiniciar()
                    self._iniciar_musica_aventura()
                elif self._boton_volver_menu.collidepoint(evento.pos):
                    self._gestor_escenas.cambiar_escena(EstadoEscena.MENU)
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_RETURN:
                    self._detener_sonido_victoria()
                    self._detener_sonido_recoleccion()
                    self._detener_sonido_aviso()
                    self.reiniciar()
                    self._iniciar_musica_aventura()
                elif evento.key == pygame.K_ESCAPE:
                    self._gestor_escenas.cambiar_escena(EstadoEscena.MENU)
            return

        if evento.type == pygame.WINDOWFOCUSLOST:
            self._teclas_movimiento.clear()
        elif evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_ESCAPE:
                self._gestor_escenas.cambiar_escena(EstadoEscena.MENU)
            elif evento.key in self.TECLAS_MOVIMIENTO:
                self._teclas_movimiento.add(evento.key)
        elif evento.type == pygame.KEYUP:
            self._teclas_movimiento.discard(evento.key)

    def actualizar(self, delta_time: float) -> None:
        """Actualiza el estado del nivel con soporte completo para delta_time."""
        self._ondas_impacto = [
            onda
            for onda in self._ondas_impacto
            if onda.actualizar(delta_time)
        ]
        if self._partida_terminada:
            if self._nivel_completado:
                self._tiempo_resultado += delta_time
            return

        teclas = {
            tecla: tecla in self._teclas_movimiento
            for tecla in self.TECLAS_MOVIMIENTO
        }
        self._jugador.actualizar_con_teclas(teclas, delta_time)
        self._jugador.limitar_en_rect(self._area_juego)

        if self._jugador.hitbox.bottom >= self._suelo.top:
            self._jugador.y = self._suelo.top - self._jugador.alto
            self._jugador.vy = 0.0
            self._jugador.actualizar_hitbox()

        for pez in self._peces:
            pez.actualizar(delta_time)
        for volcan in self._volcanes:
            volcan.actualizar(delta_time)
        for residuo in self._residuos:
            residuo.actualizar(delta_time)

        self._actualizar_interacciones(delta_time)
        if not self._partida_terminada:
            self._actualizar_ataques_volcanes()

    def _actualizar_ataques_volcanes(self) -> None:
        for volcan in self._volcanes:
            direccion_empuje = self._separar_jugador_del_volcan(volcan)
            if direccion_empuje is not None:
                self._jugador.aplicar_empuje(
                    *direccion_empuje,
                    self.VELOCIDAD_EMPUJE_VOLCAN,
                    self.DURACION_EMPUJE_VOLCAN,
                )
                self._crear_onda_impacto(volcan, direccion_empuje)
                self._registrar_contacto(
                    "El volcán es natural; toma distancia con calma."
                )

            for burbuja in volcan.burbujas[:]:
                if burbuja.hurtbox.colliderect(self._jugador.hurtbox):
                    centro = burbuja.hurtbox.center
                    volcan.quitar_burbuja(burbuja)
                    self._ondas_impacto.append(_OndaBurbuja(*centro))
                    self._registrar_contacto(
                        "Las burbujas volcánicas son naturales, no son residuos.",
                    )

    def _separar_jugador_del_volcan(
        self,
        volcan: EnemigoVolcan,
    ) -> tuple[int, int] | None:
        """Resuelve el solapamiento por el eje de menor penetración."""
        jugador = self._jugador
        interseccion = jugador.hitbox.clip(volcan.hitbox)
        if interseccion.width == 0 or interseccion.height == 0:
            return None

        if interseccion.width <= interseccion.height:
            ejes = ("x", "y")
        else:
            ejes = ("y", "x")

        for eje in ejes:
            if eje == "x":
                signo = -1 if jugador.hitbox.centerx <= volcan.hitbox.centerx else 1
                if signo < 0:
                    opciones = (
                        (volcan.hitbox.left - jugador.ancho, jugador.y, -1, 0),
                        (volcan.hitbox.right, jugador.y, 1, 0),
                    )
                else:
                    opciones = (
                        (volcan.hitbox.right, jugador.y, 1, 0),
                        (volcan.hitbox.left - jugador.ancho, jugador.y, -1, 0),
                    )
            else:
                signo = -1 if jugador.hitbox.centery <= volcan.hitbox.centery else 1
                if signo < 0:
                    opciones = (
                        (jugador.x, volcan.hitbox.top - jugador.alto, 0, -1),
                        (jugador.x, volcan.hitbox.bottom, 0, 1),
                    )
                else:
                    opciones = (
                        (jugador.x, volcan.hitbox.bottom, 0, 1),
                        (jugador.x, volcan.hitbox.top - jugador.alto, 0, -1),
                    )

            for x, y, direccion_x, direccion_y in opciones:
                posicion = pygame.Rect(
                    round(x),
                    round(y),
                    jugador.ancho,
                    jugador.alto,
                )
                posicion.clamp_ip(self._area_juego)
                if not posicion.colliderect(volcan.hitbox):
                    jugador.x = float(posicion.x)
                    jugador.y = float(posicion.y)
                    jugador.actualizar_hitbox()
                    return direccion_x, direccion_y

        return None

    def _crear_onda_impacto(
        self,
        volcan: EnemigoVolcan,
        direccion: tuple[int, int],
    ) -> None:
        direccion_x, direccion_y = direccion
        if direccion_x:
            x = volcan.hitbox.left if direccion_x < 0 else volcan.hitbox.right
            y = self._jugador.hitbox.centery
        else:
            x = self._jugador.hitbox.centerx
            y = volcan.hitbox.top if direccion_y < 0 else volcan.hitbox.bottom
        self._ondas_impacto.append(_OndaImpacto(x, y))

    def _registrar_contacto(self, mensaje: str) -> None:
        if self._partida_terminada:
            return
        self._reproducir_sonido_aviso()
        self._mostrar_mensaje(mensaje)

    def dibujar(self, pantalla: pygame.Surface) -> None:
        """Dibuja el agua, los objetos interactivos, el jugador y la guía visual."""
        pantalla.fill(COLOR_FONDO)
        pygame.draw.rect(pantalla, self._color_agua(), self._area_juego)
        pygame.draw.rect(pantalla, self._color_suelo(), self._suelo)

        for calidad_minima, planta in self._flora:
            if self._calidad_agua >= calidad_minima:
                planta.dibujar(pantalla)

        for volcan in self._volcanes:
            volcan.dibujar(pantalla)

        for residuo in self._residuos:
            self._dibujar_residuo(
                pantalla,
                residuo.rectangulo,
                residuo.tipo,
            )

        for pez in self._peces:
            pez.dibujar(pantalla)
        self._jugador.dibujar(pantalla)
        for onda in self._ondas_impacto:
            onda.dibujar(pantalla)
        self._dibujar_hud(pantalla)
        self._dibujar_mensaje(pantalla)
        if self._partida_terminada:
            self._dibujar_pantalla_victoria(pantalla)

    def _actualizar_interacciones(self, delta_time: float) -> None:
        if self._partida_terminada:
            return

        if self._tiempo_mensaje > 0:
            self._tiempo_mensaje = max(0.0, self._tiempo_mensaje - delta_time)

        for pez in self._peces:
            if self._jugador.hurtbox.colliderect(pez.hurtbox):
                self._mostrar_mensaje(
                    "Los peces son aliados: obsérvalos y cuida su espacio."
                )

        for residuo in self._residuos[:]:
            if self._jugador.hitbox.colliderect(residuo.rectangulo):
                self._residuos.remove(residuo)
                self._reproducir_sonido_recoleccion()
                calidad_anterior = self._calidad_agua
                residuos_recogidos = self._total_residuos - len(self._residuos)
                self._calidad_agua = self.CALIDAD_INICIAL + (
                    (self.CALIDAD_MAXIMA - self.CALIDAD_INICIAL)
                    * residuos_recogidos
                    // self._total_residuos
                )
                mejora = self._calidad_agua - calidad_anterior
                self._actualizar_colores_peces()
                if not self._residuos:
                    self._completar_nivel()
                    continue
                self._mostrar_mensaje(
                    f"¡Bien! {residuo.tipo} recogida. "
                    f"La calidad del agua mejora +{mejora}%."
                )

    def _completar_nivel(self) -> None:
        """Congela el nivel y activa la celebración de victoria."""
        if self._partida_terminada:
            return

        self._calidad_agua = self.CALIDAD_MAXIMA
        self._nivel_completado = True
        self._partida_terminada = True
        for volcan in self._volcanes:
            volcan.florecer()
        self._tiempo_resultado = 0.0
        self._mensaje = ""
        self._tiempo_mensaje = 0.0
        self._actualizar_colores_peces()
        self._detener_musica_aventura()
        self._reproducir_sonido_victoria()

    def _iniciar_musica_aventura(self) -> None:
        """Carga y reproduce en bucle la música de la partida."""
        if self._partida_terminada or pygame.mixer.get_init() is None:
            return

        ruta = (
            Path(__file__).resolve().parents[2]
            / "assets"
            / "audio"
            / "sonido_aventura_loop.wav"
        )
        if not ruta.is_file():
            _LOGGER.warning("No se encontró la música de aventura: %s", ruta)
            return

        try:
            if not self._musica_aventura_cargada:
                pygame.mixer.music.load(str(ruta))
                self._musica_aventura_cargada = True
            pygame.mixer.music.set_volume(self.VOLUMEN_MUSICA_AVENTURA)
            pygame.mixer.music.play(loops=-1)
        except pygame.error:
            _LOGGER.exception("No se pudo reproducir la música de aventura.")

    @staticmethod
    def _detener_musica_aventura() -> None:
        """Detiene la música de fondo si el mezclador de audio está activo."""
        if pygame.mixer.get_init() is None:
            return
        try:
            pygame.mixer.music.stop()
        except pygame.error:
            _LOGGER.exception("No se pudo detener la música de aventura.")

    def _detener_sonido_victoria(self) -> None:
        """Detiene la felicitación al reiniciar o salir de la pantalla final."""
        if self._sonido_victoria is None or pygame.mixer.get_init() is None:
            return
        try:
            self._sonido_victoria.stop()
        except pygame.error:
            _LOGGER.exception("No se pudo detener el sonido de victoria.")

    def _cargar_sonido_victoria(self) -> None:
        """Carga el recurso de victoria si el mezclador y el archivo están disponibles."""
        ruta = (
            Path(__file__).resolve().parents[2]
            / "assets"
            / "audio"
            / "sonido_de_victoria.wav"
        )
        if not ruta.is_file():
            return

        try:
            if pygame.mixer.get_init() is not None:
                self._sonido_victoria = pygame.mixer.Sound(str(ruta))
        except (pygame.error, OSError):
            self._sonido_victoria = None

    def _reproducir_sonido_victoria(self) -> None:
        """Reproduce la celebración una sola vez por partida completada."""
        if (
            self._sonido_victoria_reproducido
            or self._sonido_victoria is None
        ):
            return

        try:
            self._sonido_victoria.play()
            self._sonido_victoria_reproducido = True
        except pygame.error:
            self._sonido_victoria_reproducido = False

    def _cargar_sonido_recoleccion(self) -> None:
        """Carga el efecto breve que confirma la recuperación de un residuo."""
        ruta = (
            Path(__file__).resolve().parents[2]
            / "assets"
            / "audio"
            / "recoleccion_residuo1.wav"
        )
        if not ruta.is_file():
            return

        try:
            if pygame.mixer.get_init() is not None:
                self._sonido_recoleccion = pygame.mixer.Sound(str(ruta))
        except (pygame.error, OSError):
            self._sonido_recoleccion = None

    def _reproducir_sonido_recoleccion(self) -> None:
        """Reproduce el efecto de recolección en un canal independiente."""
        if self._sonido_recoleccion is None:
            return
        try:
            self._sonido_recoleccion.play()
        except pygame.error:
            _LOGGER.exception("No se pudo reproducir el sonido de recolección.")

    def _detener_sonido_recoleccion(self) -> None:
        """Detiene los efectos de recolección al abandonar o reiniciar el nivel."""
        if self._sonido_recoleccion is None or pygame.mixer.get_init() is None:
            return
        try:
            self._sonido_recoleccion.stop()
        except pygame.error:
            _LOGGER.exception("No se pudo detener el sonido de recolección.")

    def _cargar_sonido_aviso(self) -> None:
        """Carga el efecto breve que avisa de un contacto con un peligro natural."""
        ruta = (
            Path(__file__).resolve().parents[2]
            / "assets"
            / "audio"
            / "danio_burbuja_maligna.wav"
        )
        if not ruta.is_file():
            return

        try:
            if pygame.mixer.get_init() is not None:
                self._sonido_aviso = pygame.mixer.Sound(str(ruta))
        except (pygame.error, OSError):
            self._sonido_aviso = None

    def _reproducir_sonido_aviso(self) -> None:
        """Reproduce un aviso sin penalizar el progreso de la partida."""
        if self._sonido_aviso is None:
            return
        try:
            self._sonido_aviso.play()
        except pygame.error:
            _LOGGER.exception("No se pudo reproducir el sonido de aviso.")

    def _detener_sonido_aviso(self) -> None:
        """Detiene el sonido de aviso al abandonar o reiniciar el nivel."""
        if self._sonido_aviso is None or pygame.mixer.get_init() is None:
            return
        try:
            self._sonido_aviso.stop()
        except pygame.error:
            _LOGGER.exception("No se pudo detener el sonido de aviso.")

    def _actualizar_colores_peces(self) -> None:
        for pez in self._peces:
            pez.actualizar_color(self._calidad_agua)

    def _mostrar_mensaje(self, texto: str) -> None:
        self._mensaje = texto
        self._tiempo_mensaje = 4.0

    def _color_agua(self) -> tuple[int, int, int]:
        return self._interpolar_color(
            self.COLOR_AGUA_CONTAMINADA,
            self.COLOR_AGUA_LIMPIA,
            self._progreso_recuperacion(),
        )

    def _color_suelo(self) -> tuple[int, int, int]:
        return self._interpolar_color(
            self.COLOR_SUELO_CONTAMINADO,
            self.COLOR_SUELO_MUSGO,
            self._progreso_recuperacion(),
        )

    def _progreso_recuperacion(self) -> float:
        rango_calidad = self.CALIDAD_MAXIMA - self.CALIDAD_INICIAL
        return (self._calidad_agua - self.CALIDAD_INICIAL) / rango_calidad

    @staticmethod
    def _interpolar_color(
        color_inicial: tuple[int, int, int],
        color_final: tuple[int, int, int],
        progreso: float,
    ) -> tuple[int, int, int]:
        rojo = round(
            color_inicial[0]
            + (color_final[0] - color_inicial[0]) * progreso
        )
        verde = round(
            color_inicial[1]
            + (color_final[1] - color_inicial[1]) * progreso
        )
        azul = round(
            color_inicial[2]
            + (color_final[2] - color_inicial[2]) * progreso
        )
        return rojo, verde, azul

    @staticmethod
    def _dibujar_residuo(
        pantalla: pygame.Surface,
        rectangulo: pygame.Rect,
        tipo: str,
    ) -> None:
        colores = {
            "Botella": (47, 91, 77),
            "Lata": (91, 84, 57),
            "Bolsa": (79, 63, 76),
        }
        resaltados = {
            "Botella": (104, 139, 112),
            "Lata": (139, 127, 82),
            "Bolsa": (119, 96, 111),
        }
        color = colores[tipo]
        resaltado = resaltados[tipo]
        if tipo == "Botella":
            botella = [
                (rectangulo.left + 6, rectangulo.top),
                (rectangulo.right - 6, rectangulo.top),
                (rectangulo.right - 6, rectangulo.top + 8),
                (rectangulo.right - 2, rectangulo.top + 13),
                (rectangulo.right - 2, rectangulo.bottom - 3),
                (rectangulo.left + 2, rectangulo.bottom - 3),
                (rectangulo.left + 2, rectangulo.top + 13),
                (rectangulo.left + 6, rectangulo.top + 8),
            ]
            pygame.draw.polygon(pantalla, color, botella)
            pygame.draw.rect(
                pantalla,
                resaltado,
                (rectangulo.left + 8, rectangulo.top + 2, 6, 4),
                border_radius=2,
            )
            pygame.draw.line(
                pantalla,
                resaltado,
                (rectangulo.left + 6, rectangulo.top + 18),
                (rectangulo.left + 6, rectangulo.bottom - 7),
                2,
            )
        elif tipo == "Lata":
            pygame.draw.rect(
                pantalla,
                color,
                (rectangulo.left, rectangulo.top + 4, rectangulo.width, rectangulo.height - 8),
            )
            pygame.draw.ellipse(
                pantalla,
                resaltado,
                (rectangulo.left, rectangulo.top, rectangulo.width, 9),
            )
            pygame.draw.ellipse(
                pantalla,
                color,
                (rectangulo.left, rectangulo.bottom - 9, rectangulo.width, 9),
            )
            pygame.draw.line(
                pantalla,
                resaltado,
                (rectangulo.left + 5, rectangulo.top + 8),
                (rectangulo.left + 5, rectangulo.bottom - 8),
                2,
            )
        else:
            bolsa = [
                (rectangulo.left + 9, rectangulo.top + 7),
                (rectangulo.left + 13, rectangulo.top + 2),
                (rectangulo.left + 17, rectangulo.top + 7),
                (rectangulo.right - 4, rectangulo.top + 4),
                (rectangulo.right - 1, rectangulo.bottom - 3),
                (rectangulo.left + 3, rectangulo.bottom - 3),
                (rectangulo.left + 1, rectangulo.top + 5),
            ]
            pygame.draw.polygon(pantalla, color, bolsa)
            pygame.draw.line(
                pantalla,
                resaltado,
                (rectangulo.left + 7, rectangulo.top + 11),
                (rectangulo.left + 11, rectangulo.bottom - 7),
                2,
            )
            pygame.draw.line(
                pantalla,
                resaltado,
                (rectangulo.right - 8, rectangulo.top + 9),
                (rectangulo.right - 5, rectangulo.bottom - 8),
                2,
            )

    def _dibujar_hud(self, pantalla: pygame.Surface) -> None:
        panel = pygame.Rect(14, 12, 770, 118)
        pygame.draw.rect(pantalla, (5, 33, 48), panel, border_radius=12)

        titulo = self._fuente.render("Misión: recuperar la laguna", True, COLOR_TEXTO)
        pantalla.blit(titulo, (28, 19))

        if self._calidad_agua < 40:
            estado_agua = "Muy contaminada"
        elif self._calidad_agua < 80:
            estado_agua = "En recuperación"
        else:
            estado_agua = "Saludable"

        estado = self._fuente_ui.render(
            f"Calidad del agua: {self._calidad_agua}% - {estado_agua}",
            True,
            COLOR_TEXTO,
        )
        pantalla.blit(estado, (28, 55))

        barra = pygame.Rect(365, 60, 220, 18)
        pygame.draw.rect(pantalla, (38, 55, 63), barra, border_radius=8)
        ancho_progreso = round(barra.width * self._calidad_agua / 100)
        if ancho_progreso:
            relleno = pygame.Rect(barra.x, barra.y, ancho_progreso, barra.height)
            pygame.draw.rect(pantalla, self._color_agua(), relleno, border_radius=8)
        pygame.draw.rect(pantalla, (203, 229, 232), barra, width=2, border_radius=8)

        recogidos = self._total_residuos - len(self._residuos)
        contador = self._fuente_ui.render(
            f"Residuos: {recogidos}/{self._total_residuos}",
            True,
            COLOR_TEXTO,
        )
        pantalla.blit(contador, (610, 55))
        indicacion = self._fuente_ui.render(
            "Retira residuos humanos para limpiar la laguna; respeta a los peces.",
            True,
            COLOR_TEXTO,
        )
        pantalla.blit(indicacion, (28, 91))

    def _dibujar_mensaje(self, pantalla: pygame.Surface) -> None:
        if self._tiempo_mensaje <= 0:
            return

        texto = self._fuente_mensaje.render(self._mensaje, True, COLOR_TEXTO)
        panel = texto.get_rect(center=(ANCHO_VENTANA // 2, ALTO_VENTANA - 130))
        panel.inflate_ip(36, 24)
        pygame.draw.rect(pantalla, (5, 33, 48), panel, border_radius=10)
        pantalla.blit(texto, texto.get_rect(center=panel.center))

    def _dibujar_pantalla_victoria(self, pantalla: pygame.Surface) -> None:
        capa = pygame.Surface((ANCHO_VENTANA, ALTO_VENTANA), pygame.SRCALPHA)
        capa.fill((4, 22, 32, 205))
        pantalla.blit(capa, (0, 0))
        self._dibujar_victoria(pantalla)

    def _dibujar_victoria(self, pantalla: pygame.Surface) -> None:
        """Dibuja la celebración final y el resumen educativo del nivel."""
        tarjeta = pygame.Rect(250, 78, 780, 548)
        pygame.draw.rect(pantalla, (8, 67, 82), tarjeta, border_radius=24)
        pygame.draw.rect(
            pantalla,
            (112, 227, 216),
            tarjeta,
            width=3,
            border_radius=24,
        )

        self._dibujar_confeti(pantalla)

        titulo = self._fuente_titulo_resultado.render(
            "¡Nivel completado!",
            True,
            (255, 232, 126),
        )
        pantalla.blit(titulo, titulo.get_rect(center=(640, 122)))

        subtitulo = self._fuente_subtitulo_resultado.render(
            "¡La laguna vuelve a estar saludable gracias a ti!",
            True,
            COLOR_TEXTO,
        )
        pantalla.blit(subtitulo, subtitulo.get_rect(center=(640, 170)))

        self._dibujar_peces_alegres(pantalla)
        self._dibujar_burbujas_felicitacion(pantalla)

        centro_medalla = (640, 250)
        pygame.draw.circle(pantalla, (255, 196, 61), centro_medalla, 58)
        pygame.draw.circle(pantalla, (255, 232, 126), centro_medalla, 43)
        medalla = self._fuente_titulo_resultado.render("★", True, (20, 123, 118))
        pantalla.blit(medalla, medalla.get_rect(center=centro_medalla))

        etiqueta_medalla = self._fuente_dato_resultado.render(
            "Protector/a de la Laguna",
            True,
            (255, 232, 126),
        )
        pantalla.blit(
            etiqueta_medalla,
            etiqueta_medalla.get_rect(center=(640, 327)),
        )

        datos = (
            f"🗑️ Residuos recogidos: {self._total_residuos}/{self._total_residuos}",
            "⭐ Calidad del agua: 100% - Saludable",
            "✨ Los tropiezos no borran tu progreso",
        )
        for indice, dato in enumerate(datos):
            texto = self._fuente_dato_resultado.render(dato, True, COLOR_TEXTO)
            pantalla.blit(texto, texto.get_rect(center=(640, 372 + indice * 34)))

        aprendizaje = self._fuente_ui.render(
            "Aprendizaje: limpiar y cuidar el agua protege a peces y plantas.",
            True,
            (203, 229, 232),
        )
        pantalla.blit(aprendizaje, aprendizaje.get_rect(center=(640, 502)))

        self._dibujar_boton_resultado(
            pantalla,
            self._boton_jugar_otra_vez,
            "Jugar otra vez",
        )
        self._dibujar_boton_resultado(
            pantalla,
            self._boton_volver_menu,
            "Volver al inicio",
        )

        instrucciones = self._fuente_ui.render(
            "Enter: jugar otra vez    Escape: volver al menú",
            True,
            (203, 229, 232),
        )
        pantalla.blit(instrucciones, instrucciones.get_rect(center=(640, 614)))

    def _dibujar_confeti(self, pantalla: pygame.Surface) -> None:
        colores = (
            (255, 196, 61),
            (255, 232, 126),
            (75, 210, 184),
            (113, 168, 255),
            (226, 115, 190),
        )
        for indice in range(24):
            semilla = indice * 73
            x = 300 + (semilla * 7) % 680
            y_base = 115 + (semilla * 13) % 390
            desplazamiento = math.sin(
                self._tiempo_resultado * 2.2 + indice * 0.8
            ) * 12
            rectangulo = pygame.Rect(
                round(x + desplazamiento),
                round(y_base),
                8,
                18,
            )
            pygame.draw.rect(
                pantalla,
                colores[indice % len(colores)],
                rectangulo,
                border_radius=3,
            )

    def _dibujar_peces_alegres(self, pantalla: pygame.Surface) -> None:
        """Añade una animación sencilla de tres peces celebrando."""
        posiciones = (330, 950)
        for indice, centro_x in enumerate(posiciones):
            altura = round(
                252
                + math.sin(self._tiempo_resultado * 3.0 + indice * 1.5) * 7
            )
            color = (55, 207, 183) if indice == 0 else (255, 139, 90)
            cuerpo = pygame.Rect(centro_x - 34, altura - 20, 68, 40)
            pygame.draw.ellipse(pantalla, color, cuerpo)
            cola = [
                (centro_x - 30 if indice == 0 else centro_x + 30, altura),
                (centro_x - 58 if indice == 0 else centro_x + 58, altura - 20),
                (centro_x - 58 if indice == 0 else centro_x + 58, altura + 20),
            ]
            pygame.draw.polygon(pantalla, color, cola)

            ojo_x = centro_x + 18 if indice == 0 else centro_x - 18
            pygame.draw.circle(pantalla, (23, 40, 48), (ojo_x, altura - 7), 4)
            pygame.draw.arc(
                pantalla,
                (23, 40, 48),
                pygame.Rect(centro_x - 12, altura - 2, 24, 14),
                math.pi,
                2 * math.pi,
                2,
            )

    def _dibujar_burbujas_felicitacion(self, pantalla: pygame.Surface) -> None:
        """Genera burbujas ascendentes decorativas alrededor del premio."""
        for indice in range(16):
            semilla = indice * 67
            x = 270 + (semilla * 11) % 740
            y = 520 - int((self._tiempo_resultado * (18 + indice % 5) + indice * 29) % 390)
            radio = 5 + indice % 4
            pygame.draw.circle(
                pantalla,
                (168, 234, 237),
                (round(x + math.sin(indice + self._tiempo_resultado * 2) * 8), y),
                radio,
                width=2,
            )

    def _dibujar_boton_resultado(
        self,
        pantalla: pygame.Surface,
        boton: pygame.Rect,
        texto_boton: str,
    ) -> None:
        hover = boton is self._hover_boton_resultado
        color = (24, 174, 184) if hover else (19, 145, 164)
        pygame.draw.rect(pantalla, color, boton, border_radius=12)
        pygame.draw.rect(
            pantalla,
            (112, 227, 216),
            boton,
            width=2,
            border_radius=12,
        )
        texto = self._fuente_boton.render(texto_boton, True, COLOR_TEXTO)
        pantalla.blit(texto, texto.get_rect(center=boton.center))
