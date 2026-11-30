"""Menú inicial animado para la aventura Guardianes del Agua."""

import math

import pygame

from ..config import ALTO_VENTANA, ANCHO_VENTANA
from ..gestor_escenas import EstadoEscena, GestorEscenas
from .escena_base import EscenaBase


class EscenaMenu(EscenaBase):
    """Presenta la aventura y una llamada a la acción clara y accesible."""

    ESCALA_BOTON_HOVER = 1.05
    VELOCIDAD_ANIMACION_BOTON = 0.65
    COLOR_TEXTO = (239, 255, 255)
    COLOR_TEXTO_SECUNDARIO = (190, 237, 241)
    COLOR_AGUA_OSCURA = (4, 29, 68)
    COLOR_AGUA_CLARA = (5, 130, 157)
    COLOR_BOTON = (75, 226, 173)
    COLOR_BOTON_HOVER = (121, 245, 188)
    COLOR_BORDE_BOTON = (212, 255, 220)
    COLOR_TEXTO_BOTON = (5, 57, 75)
    COLOR_SOMBRA_BOTON = (3, 92, 111)

    BURBUJAS = (
        (72, 636, 8, 22.0),
        (160, 560, 5, 15.0),
        (282, 666, 10, 20.0),
        (420, 618, 6, 18.0),
        (532, 680, 7, 24.0),
        (744, 642, 9, 17.0),
        (870, 594, 6, 21.0),
        (1002, 674, 11, 20.0),
        (1124, 608, 7, 16.0),
        (1215, 652, 5, 23.0),
        (336, 474, 5, 14.0),
        (938, 450, 4, 12.0),
    )
    PECES = (
        (120.0, 582, 43.0, 1, (255, 167, 103), 0.2),
        (820.0, 620, 35.0, -1, (255, 221, 110), 1.7),
        (1130.0, 555, 28.0, 1, (190, 163, 255), 3.0),
    )

    def __init__(self, gestor_escenas: GestorEscenas) -> None:
        self._gestor_escenas = gestor_escenas
        self._fuente_titulo = pygame.font.Font(None, 80)
        self._fuente_titulo.set_bold(True)
        self._fuente_kicker = pygame.font.Font(None, 24)
        self._fuente_kicker.set_bold(True)
        self._fuente_subtitulo = pygame.font.Font(None, 32)
        self._fuente_boton = pygame.font.Font(None, 40)
        self._fuente_boton.set_bold(True)
        self._fuente_ayuda = pygame.font.Font(None, 24)
        self._boton_comenzar = pygame.Rect(0, 0, 280, 80)
        self._boton_comenzar.center = (ANCHO_VENTANA // 2, 430)
        self._mouse_sobre_boton = False
        self._escala_boton = 1.0
        self._tiempo = 0.0

    def manejar_evento(self, evento: pygame.event.Event) -> None:
        if evento.type == pygame.MOUSEMOTION:
            self._actualizar_hover(evento.pos)
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            self._actualizar_hover(evento.pos)
            if self._mouse_sobre_boton:
                self._comenzar()
        elif evento.type == pygame.KEYDOWN and evento.key in (
            pygame.K_RETURN,
            pygame.K_SPACE,
        ):
            self._comenzar()

    def actualizar(self, delta_time: float) -> None:
        delta_time = max(0.0, delta_time)
        self._tiempo += delta_time
        escala_objetivo = (
            self.ESCALA_BOTON_HOVER if self._mouse_sobre_boton else 1.0
        )
        paso = self.VELOCIDAD_ANIMACION_BOTON * delta_time
        diferencia = escala_objetivo - self._escala_boton
        if abs(diferencia) <= paso:
            self._escala_boton = escala_objetivo
        else:
            self._escala_boton += math.copysign(paso, diferencia)

    def dibujar(self, pantalla: pygame.Surface) -> None:
        self._dibujar_fondo(pantalla)
        self._dibujar_burbujas(pantalla)
        self._dibujar_peces(pantalla)
        self._dibujar_plantas(pantalla)
        self._dibujar_panel_principal(pantalla)
        self._dibujar_contenido(pantalla)
        self._dibujar_boton(pantalla)

    def _dibujar_fondo(self, pantalla: pygame.Surface) -> None:
        for y in range(0, ALTO_VENTANA, 4):
            progreso = y / ALTO_VENTANA
            color = self._interpolar_color(
                self.COLOR_AGUA_OSCURA,
                self.COLOR_AGUA_CLARA,
                progreso,
            )
            pygame.draw.rect(
                pantalla,
                color,
                pygame.Rect(0, y, ANCHO_VENTANA, min(4, ALTO_VENTANA - y)),
            )

        rayos = pygame.Surface(
            (ANCHO_VENTANA, ALTO_VENTANA),
            pygame.SRCALPHA,
        )
        pygame.draw.polygon(
            rayos,
            (100, 235, 231, 22),
            ((390, 0), (500, 0), (790, ALTO_VENTANA), (700, ALTO_VENTANA)),
        )
        pygame.draw.polygon(
            rayos,
            (100, 235, 231, 16),
            ((740, 0), (820, 0), (1050, ALTO_VENTANA), (970, ALTO_VENTANA)),
        )
        pantalla.blit(rayos, (0, 0))

    def _dibujar_burbujas(self, pantalla: pygame.Surface) -> None:
        for indice, (x, y_inicial, radio, velocidad) in enumerate(self.BURBUJAS):
            periodo = ALTO_VENTANA + radio * 2
            y = (y_inicial - self._tiempo * velocidad) % periodo - radio
            deriva = math.sin(self._tiempo * 0.8 + indice) * 7
            centro = (round(x + deriva), round(y))
            alpha = 90 + indice % 4 * 18
            diametro = radio * 2 + 6
            burbuja = pygame.Surface(
                (diametro, diametro),
                pygame.SRCALPHA,
            )
            centro_local = (diametro // 2, diametro // 2)
            pygame.draw.circle(
                burbuja,
                (143, 247, 240, alpha),
                centro_local,
                radio,
                width=2,
            )
            pygame.draw.circle(
                burbuja,
                (220, 255, 246, alpha),
                (centro_local[0] - max(1, radio // 3), centro_local[1] - max(1, radio // 3)),
                max(1, radio // 4),
            )
            pantalla.blit(
                burbuja,
                (centro[0] - centro_local[0], centro[1] - centro_local[1]),
            )

    def _dibujar_peces(self, pantalla: pygame.Surface) -> None:
        recorrido = ANCHO_VENTANA + 100
        for x_inicial, y_base, velocidad, direccion, color, fase in self.PECES:
            x = (x_inicial + direccion * velocidad * self._tiempo) % recorrido - 50
            y = y_base + math.sin(self._tiempo * 1.7 + fase) * 8
            self._dibujar_pez(
                pantalla,
                round(x),
                round(y),
                color,
                direccion > 0,
            )

    def _dibujar_pez(
        self,
        pantalla: pygame.Surface,
        x: int,
        y: int,
        color: tuple[int, int, int],
        mira_derecha: bool,
    ) -> None:
        direccion = 1 if mira_derecha else -1
        cola = (
            (x - direccion * 18, y),
            (x - direccion * 34, y - 13),
            (x - direccion * 34, y + 13),
        )
        pygame.draw.polygon(pantalla, color, cola)
        cuerpo = pygame.Rect(x - 25, y - 15, 50, 30)
        pygame.draw.ellipse(pantalla, color, cuerpo)
        panza = pygame.Rect(x - 9, y + 2, 24, 10)
        pygame.draw.ellipse(pantalla, self._aclarar_color(color, 35), panza)
        ojo = (x + direccion * 15, y - 5)
        pygame.draw.circle(pantalla, (250, 255, 246), ojo, 4)
        pygame.draw.circle(pantalla, (15, 57, 76), ojo, 2)
        pygame.draw.polygon(
            pantalla,
            self._aclarar_color(color, 20),
            ((x - 3, y - 3), (x + 7, y - 14), (x + 13, y - 2)),
        )

    def _dibujar_plantas(self, pantalla: pygame.Surface) -> None:
        plantas = (
            (22, 716, 108, (49, 201, 145), -1),
            (78, 716, 152, (73, 222, 155), 1),
            (140, 716, 119, (34, 178, 137), -1),
            (ANCHO_VENTANA - 22, 716, 119, (49, 201, 145), 1),
            (ANCHO_VENTANA - 78, 716, 155, (73, 222, 155), -1),
            (ANCHO_VENTANA - 140, 716, 111, (34, 178, 137), 1),
        )
        for x, y_base, altura, color, inclinacion in plantas:
            punta_x = x + inclinacion * 12
            punta_y = y_base - altura
            pygame.draw.line(
                pantalla,
                color,
                (x, y_base),
                (punta_x, punta_y),
                width=4,
            )
            for indice, fraccion in enumerate((0.3, 0.48, 0.66, 0.82)):
                y_hoja = round(y_base - altura * fraccion)
                x_tallo = round(x + inclinacion * 12 * fraccion)
                lado = -1 if indice % 2 else 1
                hoja = pygame.Rect(
                    x_tallo + lado * 3,
                    y_hoja - 5,
                    17,
                    8,
                )
                pygame.draw.ellipse(pantalla, color, hoja)

    def _dibujar_panel_principal(self, pantalla: pygame.Surface) -> None:
        panel = pygame.Rect(220, 112, 840, 438)
        sombra = panel.move(0, 9)
        pygame.draw.rect(
            pantalla,
            (2, 41, 73),
            sombra,
            border_radius=34,
        )
        superficie = pygame.Surface(panel.size, pygame.SRCALPHA)
        pygame.draw.rect(
            superficie,
            (3, 39, 72, 204),
            superficie.get_rect(),
            border_radius=34,
        )
        pygame.draw.rect(
            superficie,
            (111, 240, 228, 150),
            superficie.get_rect(),
            width=2,
            border_radius=34,
        )
        pantalla.blit(superficie, panel)

    def _dibujar_contenido(self, pantalla: pygame.Surface) -> None:
        centro_x = ANCHO_VENTANA // 2
        gota = ((centro_x, 139), (centro_x - 17, 162), (centro_x - 12, 180))
        pygame.draw.polygon(pantalla, (77, 228, 222), gota)
        pygame.draw.circle(pantalla, (77, 228, 222), (centro_x, 166), 15)
        pygame.draw.circle(pantalla, (207, 255, 241), (centro_x - 5, 162), 4)

        kicker = self._fuente_kicker.render(
            "UNA AVENTURA PARA CUIDAR LA LAGUNA",
            True,
            (255, 223, 125),
        )
        pantalla.blit(kicker, kicker.get_rect(center=(centro_x, 207)))

        titulo = self._fuente_titulo.render(
            "Guardianes del Agua",
            True,
            self.COLOR_TEXTO,
        )
        sombra_titulo = self._fuente_titulo.render(
            "Guardianes del Agua",
            True,
            (10, 111, 137),
        )
        pantalla.blit(
            sombra_titulo,
            sombra_titulo.get_rect(center=(centro_x + 2, 263 + 3)),
        )
        pantalla.blit(titulo, titulo.get_rect(center=(centro_x, 263)))

        subtitulo = self._fuente_subtitulo.render(
            "¡Ayuda al dron a devolverle vida al agua!",
            True,
            self.COLOR_TEXTO_SECUNDARIO,
        )
        pantalla.blit(subtitulo, subtitulo.get_rect(center=(centro_x, 325)))

        ayuda = self._fuente_ayuda.render(
            "Explora, recoge residuos y descubre la vida bajo el agua.",
            True,
            self.COLOR_TEXTO_SECUNDARIO,
        )
        pantalla.blit(ayuda, ayuda.get_rect(center=(centro_x, 500)))

    def _dibujar_boton(self, pantalla: pygame.Surface) -> None:
        boton = self._obtener_rectangulo_boton(self._escala_boton)
        color = (
            self.COLOR_BOTON_HOVER
            if self._mouse_sobre_boton
            else self.COLOR_BOTON
        )
        pygame.draw.rect(
            pantalla,
            self.COLOR_SOMBRA_BOTON,
            boton.move(0, 7),
            border_radius=26,
        )
        pygame.draw.rect(pantalla, color, boton, border_radius=26)
        pygame.draw.rect(
            pantalla,
            self.COLOR_BORDE_BOTON,
            boton,
            width=3,
            border_radius=26,
        )
        pygame.draw.line(
            pantalla,
            (255, 255, 225),
            (boton.left + 28, boton.top + 10),
            (boton.right - 28, boton.top + 10),
            width=2,
        )

        etiqueta = self._fuente_boton.render(
            "¡Comenzar!",
            True,
            self.COLOR_TEXTO_BOTON,
        )
        pantalla.blit(etiqueta, etiqueta.get_rect(center=boton.center))
        pygame.draw.polygon(
            pantalla,
            self.COLOR_TEXTO_BOTON,
            (
                (boton.right - 38, boton.centery - 7),
                (boton.right - 27, boton.centery),
                (boton.right - 38, boton.centery + 7),
            ),
        )

    def _actualizar_hover(self, posicion: tuple[int, int]) -> None:
        boton_interactivo = self._obtener_rectangulo_boton(
            self.ESCALA_BOTON_HOVER
        )
        self._mouse_sobre_boton = boton_interactivo.collidepoint(posicion)

    def _obtener_rectangulo_boton(self, escala: float) -> pygame.Rect:
        boton = pygame.Rect(
            0,
            0,
            round(self._boton_comenzar.width * escala),
            round(self._boton_comenzar.height * escala),
        )
        boton.center = self._boton_comenzar.center
        return boton

    def _comenzar(self) -> None:
        self._gestor_escenas.reiniciar_escena(EstadoEscena.JUEGO)
        self._gestor_escenas.cambiar_escena(EstadoEscena.JUEGO)

    @staticmethod
    def _interpolar_color(
        inicio: tuple[int, int, int],
        fin: tuple[int, int, int],
        progreso: float,
    ) -> tuple[int, int, int]:
        return (
            round(inicio[0] + (fin[0] - inicio[0]) * progreso),
            round(inicio[1] + (fin[1] - inicio[1]) * progreso),
            round(inicio[2] + (fin[2] - inicio[2]) * progreso),
        )

    @staticmethod
    def _aclarar_color(
        color: tuple[int, int, int],
        cantidad: int,
    ) -> tuple[int, int, int]:
        return (
            min(255, color[0] + cantidad),
            min(255, color[1] + cantidad),
            min(255, color[2] + cantidad),
        )
