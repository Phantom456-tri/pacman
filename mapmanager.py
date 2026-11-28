
class Mapmanager:
    def __init__(self):
        self.model = "block.egg"
        self.texture = "block.png"
        self.colors = [(0.5, 0.3, 0.0, 1), (0.2, 0.2, 0.3, 1), (0.5, 0.5, 0.2, 1), (0.0, 0.6, 0.0, 1),]
        self.startNew()
        self.addBlock((0, 10, 0))


    def startNew(self):
        self.land = render.attachNewNode("Land")
        self.columns = {}
        self.sizeX = 0
        self.sizeY = 0
    def getColor(self, z):
        if z < len(self.colors):
            return self.colors[z]
        else:
            return self.colors[len(self.colors) - 1]

    def findBlocks(self, pos):
        return self.land.findAllMatches('=Aether=' + str(pos))

    def isEmpty(self, pos):
        blocks = self.findBlocks(pos)
        if blocks:
            return False
        else:
            return True
    def findHighestEmpty(self, pos):
        x, y, z = pos
        z = 1
        while not self.isEmpty((x, y, z)):
            z += 1
        return (x, y, z)

    

    def addBlock(self, position):
        self.block = loader.loadModel(self.model)
        self.block.setTexture(loader.loadTexture(self.texture))
        self.block.setPos(position)
        self.color = self.getColor(int(position[2]))
        self.block.setColor(self.color)
        self.block.setTag('Aether', str(position))
        self.block.reparentTo(self.land)
        x, y, z = position
        self.columns.setdefault((int(x), int(y)), set()).add(int(z))

    def buildBlock(self, pos):
        x, y, z = pos
        new = self.findHighestEmpty(pos)
        if new[2] <= z + 1:
            self.addBlock(new)

    def delBlock(self, position):
        blocks = self.findBlocks(position)
        for block in blocks:
            block.removeNode()
        x, y, z = position
        self.columns.get((int(x), int(y)), set()).discard(int(z))

    def delBlockFrom(self, position):
        x, y, z = self.findHighestEmpty(position)
        self.delBlock((x, y, z - 1))

    def getHeight(self, x, y):
        """Altura de la columna en (x, y): z del bloque mas alto, o -1 si no hay nada."""
        column = self.columns.get((int(x), int(y)))
        if not column:
            return -1
        return max(column)

    def isWalkable(self, x, y):
        """True si es un pasillo del laberinto (suelo a ras, sin muro encima)."""
        return self.getHeight(x, y) == 0

    def getWalkableCells(self):
        return [cell for cell in self.columns if self.isWalkable(*cell)]

    def loadLand(self, filename):
        with open (filename) as file:
            y = 0
            for line in file:
                x = 0
                line = line.split()
                for z in line:
                    for z0 in range (int(z)+1):
                        block = self.addBlock((x, y, z0))
                    x += 1
                y += 1
                self.sizeX = max(self.sizeX, x)
            self.sizeY = y
    