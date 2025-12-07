import random
from ursina import Audio, Button, Color, Entity, LitDirectionalLight, Text, Ursina, Vec3, camera, color, held_keys, mouse, time


class Player(Entity):
    def __init__(self, speed: float = 5, **kwargs):
        super().__init__(model='cube', color=color.azure, scale=(1, 2, 1), collider='box', **kwargs)
        self.speed = speed
        self.shoot_cooldown = 0.2
        self.cooldown_timer = 0

    def update(self):
        self.cooldown_timer = max(0, self.cooldown_timer - time.dt)
        forward = self.forward * (held_keys['w'] - held_keys['s'])
        strafe = self.right * (held_keys['d'] - held_keys['a'])
        move = (forward + strafe) * self.speed * time.dt
        self.position += move
        camera.position = self.position + Vec3(0, 1.5, 0)

    def can_shoot(self) -> bool:
        return self.cooldown_timer <= 0

    def reset_cooldown(self):
        self.cooldown_timer = self.shoot_cooldown


class Bullet(Entity):
    def __init__(self, origin: Vec3, direction: Vec3, **kwargs):
        super().__init__(model='cube', color=color.yellow, scale=0.1, position=origin, collider='box', **kwargs)
        self.direction = direction.normalized()
        self.speed = 12
        self.life = 2

    def update(self):
        self.position += self.direction * self.speed * time.dt
        self.life -= time.dt
        if self.life <= 0:
            self.disable()


class Enemy(Entity):
    def __init__(self, **kwargs):
        super().__init__(model='cube', color=color.red, collider='box', **kwargs)
        self.health = 3
        self.speed = 1.5

    def update(self):
        if player:
            direction = (player.position - self.position)
            direction.y = 0
            self.position += direction.normalized() * self.speed * time.dt

    def take_damage(self, amount=1):
        self.health -= amount
        if self.health <= 0:
            spawn_explosion(self.position)
            self.disable()
            return True
        return False


def spawn_enemy():
    x = random.uniform(-10, 10)
    z = random.uniform(-10, 10)
    enemy = Enemy(position=Vec3(x, 0, z))
    enemies.append(enemy)


def spawn_explosion(position):
    Button(position=position + Vec3(0, 0.5, 0), color=color.orange, scale=0.3, enabled=False, text='*')
    Audio('sword_hit', loop=False, autoplay=True)


def shoot():
    if not player.can_shoot():
        return
    origin = camera.position
    direction = camera.forward
    bullet = Bullet(origin=origin, direction=direction)
    bullets.append(bullet)
    player.reset_cooldown()


def process_collisions():
    for bullet in bullets:
        for enemy in enemies:
            if bullet.intersects(enemy).hit:
                if enemy.take_damage():
                    score_tracker.increment()
                bullet.disable()
                break


def setup_world():
    Entity(model='plane', texture='white_cube', texture_scale=(10, 10), color=color.gray, collider='box', scale=Vec3(30, 1, 30))
    for _ in range(8):
        spawn_enemy()
    LitDirectionalLight(direction=Vec3(0.5, -1, -0.5))


class Score(Text):
    def __init__(self, **kwargs):
        super().__init__(text='Score: 0', scale=1.5, x=-0.85, y=0.45, origin=(0, 0), **kwargs)
        self.score = 0

    def increment(self):
        self.score += 1
        self.text = f'Score: {self.score}'


app = Ursina(borderless=False, title='Minimal 3D Shooter')
player = Player(position=(0, 0, 0))
enemies = []
bullets = []
score_tracker = Score()
setup_world()


camera.rotation_x = -10
camera.fov = 80
mouse.locked = False
mouse.enabled = True


def update():
    process_collisions()
    if held_keys['escape']:
        mouse.locked = False
    if mouse.left:
        shoot()


info = Text(
    text='WASD to move, Mouse to shoot, ESC to release cursor',
    position=(-0.85, 0.4),
    origin=(0, 0),
    scale=0.8,
    color=Color(1, 1, 1, 0.8),
)


app.run()
