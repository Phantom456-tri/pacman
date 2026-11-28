import math
from collections import deque
from random import choice

# Cada enemigo tiene su propio color, velocidad y ritmo de recalculo de ruta.
ENEMY_TYPES = [
    {"color": (1, 0, 0),       "speed": 1.6, "think_every": 0.30},
    {"color": (0.8, 0, 0.8),   "speed": 1.9, "think_every": 0.45},
    {"color": (0, 0.8, 0.8),   "speed": 1.4, "think_every": 0.20},
    {"color": (1, 0.9, 0),     "speed": 2.2, "think_every": 0.60},
]

CATCH_DISTANCE = 0.6        # que tan cerca debe estar para atrapar al jugador
MIN_SPAWN_DISTANCE = 12     # distancia minima (en celdas) al jugador al aparecer
ENEMY_Z = 1                 # los enemigos flotan justo sobre el suelo del laberinto


class Enemy:
    def __init__(self, cell, land, target, config):
        self.land = land
        self.target = target            # NodePath del jugador
        self.speed = config["speed"]
        self.think_every = config["think_every"]
        self.think_timer = 0
        self.path = []

        self.node = loader.loadModel('smiley')
        self.node.setColor(*config["color"])
        self.node.setScale(0.3)
        self.node.setPos(cell[0], cell[1], ENEMY_Z)
        self.node.reparentTo(render)

    def getCell(self):
        return (round(self.node.getX()), round(self.node.getY()))

    def getTargetCell(self):
        return (round(self.target.getX()), round(self.target.getY()))

    def findPath(self, start, goal):
        """BFS sobre las celdas transitables del laberinto."""
        if start == goal:
            return []
        visited = {start: None}
        queue = deque([start])
        while queue:
            current = queue.popleft()
            if current == goal:
                break
            x, y = current
            for neighbour in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if neighbour in visited:
                    continue
                if not self.land.isWalkable(*neighbour):
                    continue
                visited[neighbour] = current
                queue.append(neighbour)
        if goal not in visited:
            return []
        path = []
        step = goal
        while step != start:
            path.append(step)
            step = visited[step]
        path.reverse()
        return path

    def think(self):
        start = self.getCell()
        goal = self.getTargetCell()
        # Si el jugador esta sobre un muro (modo constructor), no hay ruta posible.
        if not self.land.isWalkable(*goal):
            self.path = []
            return
        if not self.land.isWalkable(*start):
            self.path = []
            return
        self.path = self.findPath(start, goal)

    def update(self, dt):
        self.think_timer -= dt
        if self.think_timer <= 0 or not self.path:
            self.think()
            self.think_timer = self.think_every

        if not self.path:
            return

        # Avanza hacia el centro de la siguiente celda de la ruta.
        target_x, target_y = self.path[0]
        dx = target_x - self.node.getX()
        dy = target_y - self.node.getY()
        distance = (dx * dx + dy * dy) ** 0.5
        step = self.speed * dt

        if distance <= step or distance == 0:
            self.node.setPos(target_x, target_y, ENEMY_Z)
            self.path.pop(0)
        else:
            self.node.setX(self.node.getX() + dx / distance * step)
            self.node.setY(self.node.getY() + dy / distance * step)
            self.node.setH(-90 - math.degrees(math.atan2(dy, dx)))

    def touches(self, node):
        # En coordenadas de mundo: getDistance() mide en el espacio local del
        # nodo, que esta escalado a 0.3 y falsearia la distancia.
        delta = self.node.getPos(render) - node.getPos(render)
        return delta.length() < CATCH_DISTANCE

    def moveTo(self, cell):
        self.node.setPos(cell[0], cell[1], ENEMY_Z)
        self.path = []
        self.think_timer = 0


class EnemyManager:
    """Crea y actualiza los enemigos que patrullan el laberinto."""

    def __init__(self, land, hero, count=4, on_catch=None):
        self.land = land
        self.hero = hero
        self.on_catch = on_catch
        self.enemies = []

        for i in range(count):
            config = ENEMY_TYPES[i % len(ENEMY_TYPES)]
            cell = self.pickSpawnCell()
            self.enemies.append(Enemy(cell, land, hero.hero, config))

        self.resume()

    def pickSpawnCell(self):
        hero_x = round(self.hero.hero.getX())
        hero_y = round(self.hero.hero.getY())
        cells = self.land.getWalkableCells()
        far = [c for c in cells
               if abs(c[0] - hero_x) + abs(c[1] - hero_y) >= MIN_SPAWN_DISTANCE]
        return choice(far if far else cells)

    def respawnAll(self):
        for enemy in self.enemies:
            enemy.moveTo(self.pickSpawnCell())

    def pause(self):
        base.taskMgr.remove('enemies')

    def resume(self):
        self.pause()
        base.taskMgr.add(self.update_task, 'enemies')

    def update_task(self, task):
        dt = globalClock.getDt()
        for enemy in self.enemies:
            enemy.update(dt)
            if enemy.touches(self.hero.hero):
                if self.on_catch:
                    # Game decide si el jugador reaparece o si se acabo.
                    self.on_catch()
                else:
                    self.hero.respawn()
                    self.respawnAll()
                break
        return task.cont
