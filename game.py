from direct.showbase.ShowBase import ShowBase
from mapmanager import Mapmanager
from hero import Hero
from enemy import EnemyManager
from hud import Hud

START_LIVES = 3
key_restart = 'r'


class Game(ShowBase):
    def __init__(self):
        ShowBase.__init__(self)
        self.land = Mapmanager()
        self.land.loadLand("land.txt")

        self.hero = Hero((1, 1, 2), self.land)
        self.lives = START_LIVES
        self.hud = Hud(self.lives)
        self.enemies = EnemyManager(self.land, self.hero, count=4,
                                    on_catch=self.playerCaught)
        self.game_over = False
        base.camLens.setFov(60)

    def playerCaught(self):
        if self.game_over:
            return
        self.lives -= 1
        self.hud.setLives(self.lives)
        if self.lives <= 0:
            self.showGameOver()
        else:
            self.hero.respawn()
            self.enemies.respawnAll()

    def showGameOver(self):
        self.game_over = True
        self.enemies.pause()
        self.hero.freeze()
        self.hud.showGameOver()
        base.accept(key_restart, self.restartGame)

    def restartGame(self):
        
        if not self.game_over:
            return
        base.ignore(key_restart)
        self.hud.hideGameOver()
        self.lives = START_LIVES
        self.hud.setLives(self.lives)
        self.hero.respawn()
        self.hero.unfreeze()
        self.enemies.respawnAll()
        self.enemies.resume()
        self.game_over = False


if __name__ == '__main__':
    game = Game()
    game.run()
