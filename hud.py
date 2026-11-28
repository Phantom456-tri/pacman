from direct.gui.OnscreenText import OnscreenText
from direct.gui.DirectGui import DirectFrame
from panda3d.core import TextNode


class Hud:
    """Contador de vidas en pantalla y cartel de game over."""

    def __init__(self, lives):
        self.lives_text = OnscreenText(
            text='',
            pos=(0.08, -0.14),
            scale=0.08,
            fg=(1, 1, 1, 1),
            shadow=(0, 0, 0, 0.8),
            align=TextNode.ALeft,
            parent=base.a2dTopLeft,
            mayChange=True,
        )
        self.setLives(lives)
        self.overlay = None

    def setLives(self, lives):
        self.lives_text.setText('Vidas: %d' % lives)
        # Blanco con vidas de sobra, rojo en la ultima.
        self.lives_text.setFg((1, 0.3, 0.3, 1) if lives <= 1 else (1, 1, 1, 1))

    def showGameOver(self):
        if self.overlay:
            return
        self.overlay = DirectFrame(
            frameColor=(0, 0, 0, 0.75),
            frameSize=(-2, 2, -1.2, 1.2),
            parent=base.aspect2d,
        )
        OnscreenText(
            text='GAME OVER',
            pos=(0, 0.15),
            scale=0.25,
            fg=(1, 0.2, 0.2, 1),
            shadow=(0, 0, 0, 1),
            align=TextNode.ACenter,
            parent=self.overlay,
        )
        OnscreenText(
            text='Los enemigos te alcanzaron 3 veces',
            pos=(0, -0.05),
            scale=0.08,
            fg=(1, 1, 1, 1),
            align=TextNode.ACenter,
            parent=self.overlay,
        )
        OnscreenText(
            text='Pulsa R para reiniciar',
            pos=(0, -0.25),
            scale=0.07,
            fg=(0.8, 0.8, 0.8, 1),
            align=TextNode.ACenter,
            parent=self.overlay,
        )

    def hideGameOver(self):
        if self.overlay:
            self.overlay.destroy()
            self.overlay = None
