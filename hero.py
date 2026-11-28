key_switch_camera = 'c'
key_switch_mode = 'z'

key_back = 's'
key_front = 'w'
key_left = 'a'
key_right = 'd'
key_up = 'space'
key_down = 'shift'

key_turn_left = 'n'
key_turn_right = 'm'

key_build = 'b'
key_destroy = 'v'

GRAVITY = -0.05
JUMP_SPEED = 0.5
MOVE_SPEED = 0.1
SPRINT_SPEED = 0.22
TURN_SPEED = 3

key_sprint = key_down

class Hero():
    def __init__(self, pos, land):
        self.land = land
        self.mode = True
        self.z_speed = 0
        self.is_jumping = False
        self.start_pos = pos

        self.hero = loader.loadModel('smiley')
        self.hero.setColor(1, 0.5, 0)
        self.hero.setScale(0.3)
        self.hero.setPos(pos)
        self.hero.reparentTo(render)
        self.keys = {k: False for k in [key_front, key_back, key_left, key_right, key_turn_left, key_turn_right, key_sprint]}
        self.cameraBind()
        self.accept_events()
        base.taskMgr.add(self.gravity_task, 'gravity')
        base.taskMgr.add(self.movement_task, 'movement')

    def cameraBind(self):
        base.disableMouse()
        base.camera.setH(180)
        base.camera.reparentTo(self.hero)
        base.camera.setPos(0, 0, 2.5)
        self.cameraOn = True
    
    def cameraUp(self):
        pos = self.hero.getPos()
        base.mouseInterfaceNode.setPos(-pos[0], -pos[1], -pos[2] - 3)
        base.camera.reparentTo(render)
        base.enableMouse()
        self.cameraOn = False

    def changeView(self):
        if self.cameraOn:
            self.cameraUp()
        else:
            self.cameraBind()

    def turn_left(self):
        self.hero.setH((self.hero.getH() + 5) % 360)
    def turn_right(self):
        self.hero.setH((self.hero.getH() - 5) % 360)

    def look_at(self, angle):
        x_from = round(self.hero.getX())
        y_from = round(self.hero.getY())
        z_from = round(self.hero.getZ())
        dx, dy = self.check_dir(angle)
        x_to = x_from + dx
        y_to = y_from + dy
        return x_to, y_to, z_from

    def movement_task(self, task):
        if self.keys[key_turn_left]:
            self.hero.setH((self.hero.getH() + TURN_SPEED) % 360)
        if self.keys[key_turn_right]:
            self.hero.setH((self.hero.getH() - TURN_SPEED) % 360)
        if self.keys[key_front]:
            self._smooth_move((self.hero.getH()) % 360)
        if self.keys[key_back]:
            self._smooth_move((self.hero.getH() + 180) % 360)
        if self.keys[key_left]:
            self._smooth_move((self.hero.getH() + 90) % 360)
        if self.keys[key_right]:
            self._smooth_move((self.hero.getH() + 270) % 360)
        return task.cont

    def _smooth_move(self, angle):
        speed = SPRINT_SPEED if self.keys[key_sprint] else MOVE_SPEED
        dx, dy = self.check_dir(angle)
        new_x = self.hero.getX() + dx * speed
        new_y = self.hero.getY() + dy * speed
        hero_z = round(self.hero.getZ())
        if self.land.isEmpty((round(new_x), round(new_y), hero_z)):
            self.hero.setX(new_x)
            self.hero.setY(new_y)

    def just_move(self, angle, z=0):
        pos = self.look_at(angle)
        self.hero.setPos(pos)

    def try_move(self, angle):
        pos = self.look_at(angle)
        if self.land.isEmpty(pos):
            pos = self.land.findHighestEmpty(pos)
            self.hero.setPos(pos)
        else:
            pos = pos[0], pos[1], pos[2] +  1
            if self.land.isEmpty(pos):
                self.hero.setPos(pos)

    def move_to(self, angle, z=0):
        if self.mode:
            self.just_move(angle, z)
        else:
            self.try_move(angle)

    def check_dir(self, angle):
        if angle >= 0 and angle <= 20:
            return(0, -1)
        elif angle <= 65:
            return(1, -1)
        elif angle <= 110:
            return(1, 0)
        elif angle <= 155:
            return(1, 1)
        elif angle <= 200:
            return(0, 1)
        elif angle <= 245:
            return(-1, 1)
        elif angle <= 290:
            return(-1, 0)
        elif angle <= 335:
            return(-1, -1)
        else:
            return(0, -1)
    
    def forward(self):
        angle = (self.hero.getH()) % 360          
        self.move_to(angle)

    def back(self):
        angle = (self.hero.getH() + 180) % 360   
        self.move_to(angle)

    def left(self):
        angle = (self.hero.getH() + 90) % 360    
        self.move_to(angle)

    def right(self):
        angle = (self.hero.getH() + 270) % 360    
        self.move_to(angle)

    def up(self):
        if not self.is_jumping:
            self.z_speed = JUMP_SPEED
            self.is_jumping = True

    def gravity_task(self, task):
        z = self.hero.getZ()
        x = round(self.hero.getX())
        y = round(self.hero.getY())

        self.z_speed += GRAVITY
        new_z = z + self.z_speed

        floor_z = self._get_floor_z(x, y)

        if new_z <= floor_z:
            new_z = floor_z
            self.z_speed = 0
            self.is_jumping = False

        self.hero.setZ(new_z)
        return task.cont

    def _get_floor_z(self, x, y):
        z = 0
        while not self.land.isEmpty((x, y, z)):
            z += 1
        return z

    def respawn(self):
        """Devuelve al jugador al inicio (lo usan los enemigos al atraparlo)."""
        self.hero.setPos(self.start_pos)
        self.z_speed = 0
        self.is_jumping = False

    def freeze(self):
        """Detiene al jugador y deja de escuchar sus teclas (game over)."""
        base.taskMgr.remove('gravity')
        base.taskMgr.remove('movement')
        for key in self.keys:
            self.keys[key] = False
            base.ignore(key)
            base.ignore(key + '-up')
        # Solo las teclas propias: ignoreAll() borraria tambien el manejador
        # 'window-event' de ShowBase y la ventana dejaria de responder.
        for key in [key_up, key_switch_camera, key_switch_mode,
                    key_build, key_destroy]:
            base.ignore(key)

    def unfreeze(self):
        self.accept_events()
        base.taskMgr.remove('gravity')
        base.taskMgr.remove('movement')
        base.taskMgr.add(self.gravity_task, 'gravity')
        base.taskMgr.add(self.movement_task, 'movement')

    def changeMode(self):
        if self.mode == True:
            self.mode = False
        else:
            self.mode = True

    def build(self):
        angle = self.hero.getH() % 360
        pos = self.look_at(angle)
        if self.mode:
            self.land.addBlock(pos)
        else:
            self.land.buildBlock(pos)
    
    def destroy(self):
        angle = self.hero.getH() % 360
        pos = self.look_at(angle)
        if self.mode:
            self.land.delBlock(pos)
        else:
            self.land.delBlockFrom(pos)


    def _set_key(self, key, value):
        self.keys[key] = value

    def accept_events(self):
        for key in [key_front, key_back, key_left, key_right, key_turn_left, key_turn_right, key_sprint]:
            base.accept(key, self._set_key, [key, True])
            base.accept(key + '-up', self._set_key, [key, False])

        base.accept(key_up, self.up)
        base.accept(key_switch_camera, self.changeView)
        base.accept(key_switch_mode, self.changeMode)
        base.accept(key_build, self.build)
        base.accept(key_destroy, self.destroy)
