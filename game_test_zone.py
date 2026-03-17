from random import randint
import pygame

pygame.init()
import random

info = pygame.display.Info()
SCREEN_WIDTH = info.current_w
SCREEN_HEIGHT = info.current_h
isviewd = True
shake_timer = 0
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("shooter")
space_font = pygame.font.Font("font.otf", 20)
space_fonte = pygame.font.Font("font.otf", 80)
enemybullet_group = pygame.sprite.Group()
MAX_ENEMIES = 0
kill_counter = 0
enemyhpbar_group = pygame.sprite.Group()
enemyhpbarfill_group = pygame.sprite.Group()
BOMBER_IDLE = pygame.transform.rotate(
    pygame.transform.scale(
        pygame.image.load("bomber/idle/tile000.png").convert_alpha(), (300, 300)
    ),
    180,
)

BOMBER_DESTRUCTION = []
for i in range(8):
    img = pygame.image.load(f"bomber/destruction/tile{i:03}.png").convert_alpha()
    img = pygame.transform.scale(img, (200, 200))
    img = pygame.transform.rotate(img, 180)
    BOMBER_DESTRUCTION.append(img)

BOMBER_SHIELD_FRAMES = []
for i in range(6):
    img = pygame.image.load(f"bomber shield/tile{i:03}.png").convert_alpha()
    img = pygame.transform.scale(img, (325, 325))
    img = pygame.transform.rotate(img, 180)
    BOMBER_SHIELD_FRAMES.append(img)
PLAYER_FULL = pygame.transform.scale(pygame.image.load("player/player/Main Ship/Main Ship - Bases/PNGs/Main Ship - Base - Full health.png").convert_alpha(), (95, 95))
PLAYER_SLIGHT = pygame.transform.scale(pygame.image.load("player/player/Main Ship/Main Ship - Bases/PNGs/Main Ship - Base - Slight damage.png").convert_alpha(), (95, 95))
PLAYER_DAMAGED = pygame.transform.scale(pygame.image.load("player/player/Main Ship/Main Ship - Bases/PNGs/Main Ship - Base - Damaged.png").convert_alpha(), (95, 95))
PLAYER_VERY_DAMAGED = pygame.transform.scale(pygame.image.load("player/player/Main Ship/Main Ship - Bases/PNGs/Main Ship - Base - Very damaged.png").convert_alpha(), (95, 95))

class HealthBarBG(pygame.sprite.Sprite):
    def __init__(self, groups):
        super().__init__(groups)
        self.image = pygame.image.load("healthbar.png").convert_alpha()
        self.image = pygame.transform.scale(self.image, (320, 100))
        self.rect = self.image.get_rect(topleft=(10, 10))

    def update(self):
        pass


class EnemyHealthBarBG(pygame.sprite.Sprite):
    def __init__(self, groups, enemy):
        super().__init__(groups)
        self.image = pygame.image.load("enemy healthbar.png").convert_alpha()
        self.image = pygame.transform.scale(self.image, (140, 16))
        self.enemy = enemy
        self.rect = self.image.get_rect(
            midtop=(self.enemy.rect.centerx, self.enemy.rect.bottom - 5)
        )

    def update(self):
        if not self.enemy or not self.enemy.alive():
            self.kill()
            return
        self.rect = self.image.get_rect(
            midtop=(self.enemy.rect.centerx, self.enemy.rect.bottom - 35)
        )


class EnemyHealthBarFill(pygame.sprite.Sprite):
    def __init__(self, groups, enemy, max_hp):
        super().__init__(groups)
        self.enemy = enemy
        self.max_hp = max_hp
        self.full_image = pygame.image.load("enemy healthbarfill.png").convert_alpha()
        self.full_image = pygame.transform.scale(self.full_image, (105, 15))
        self.image = self.full_image.copy()
        self.rect = self.image.get_rect(
            topleft=(enemy.rect.centerx - 52, enemy.rect.bottom + 5)
        )

    def update(self):
        if not self.enemy or not self.enemy.alive():
            self.kill()
            return
        fill_width = min(105, int(110 * self.enemy.hp / self.max_hp))
        self.image = self.full_image.subsurface((0, 0, max(1, fill_width), 10))
        self.rect = self.image.get_rect(
            midtop=(self.enemy.rect.centerx - 5, self.enemy.rect.bottom - 33)
        )


class HealthBarFill(pygame.sprite.Sprite):
    def __init__(self, groups, player):
        super().__init__(groups)
        self.player = player
        self.bg = HealthBarBG(healthBargroup)
        self.full_image = pygame.image.load("playerhealthbarfill.png").convert_alpha()
        self.full_image = pygame.transform.scale(self.full_image, (200, 18))
        self.image = self.full_image.copy()
        self.rect = self.image.get_rect(
            topleft=(self.bg.rect.x + 10, self.bg.rect.y + 20)
        )

    def update(self):
        if not self.player or not self.player.alive():
            self.kill()
            return
        fill_width = min(200, int(200 * self.player.health / 100))
        self.image = self.full_image.subsurface((0, 0, max(1, fill_width), 18))
        self.rect = self.image.get_rect(
            topleft=(self.bg.rect.x + 100, self.bg.rect.y + 60)
        )


class Retryes(pygame.sprite.Sprite):
    def __init__(self, groups, pos):
        super().__init__(groups)
        self.image = pygame.image.load(
            "player/player/Main Ship/Main Ship - Bases/PNGs/Main Ship - Base - Full health.png"
        ).convert_alpha()
        self.image = pygame.transform.scale(self.image, (75, 75))
        self.rect = self.image.get_rect(center=pos)


class Map(pygame.sprite.Sprite):

    def __init__(self, groups):
        super().__init__(groups)
        self.import_assets()
        self.index = 0
        self.image = self.images[self.index]
        self.rect = self.image.get_rect()

    def import_assets(self):
        self.images = []
        path = "../map/"
        for frame in range(8):
            surface = pygame.image.load(f"{path}{frame}.GIF").convert_alpha()
            surface = pygame.transform.scale(surface, (SCREEN_WIDTH, SCREEN_HEIGHT))
            self.images.append(surface)

    def animate(self):
        if self.images:
            self.index += 0.15
            if self.index >= len(self.images):
                self.index = 0
            self.image = self.images[int(self.index)]

    def update(self):
        self.animate()


class Torpeedo(pygame.sprite.Sprite):

    def __init__(self, groups, pos):
        super().__init__(groups)
        self.index = 0
        self.animations = []
        self.animation_speed = 0.15
        self.load_animation()
        self.image = self.animations[self.index]
        self.rect = self.image.get_rect(center=pos)

    def load_animation(self):
        base_path = "torpeedo/"
        self.animations = []
        for i in range(3):
            img = pygame.image.load(f"{base_path}/tile{i:03}.png").convert_alpha()
            img = pygame.transform.rotate(img, 180)
            img = pygame.transform.scale(img, (25, 100))
            self.animations.append(img)

    def animate(self):
        if self.animations:
            self.index += self.animation_speed
            if self.index >= len(self.animations):
                self.index = 0
            self.image = self.animations[int(self.index)]

    def update(self):
        self.animate()
        self.rect.y += 4
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()


class Canon_Torpeedo(pygame.sprite.Sprite):

    def __init__(self, groups, pos):
        super().__init__(groups)
        self.index = 0
        self.animations = []
        self.animation_speed = 0.15
        self.load_animation()
        self.image = self.animations[self.index]
        self.rect = self.image.get_rect(center=pos)

    def load_animation(self):
        base_path = "torpeedo/"
        self.animations = []
        for i in range(3):
            img = pygame.image.load(f"{base_path}/tile{i:03}.png").convert_alpha()
            img = pygame.transform.rotate(img, 180)
            img = pygame.transform.scale(img, (25, 100))
            self.animations.append(img)

    def animate(self):
        if self.animations:
            self.index += self.animation_speed
            if self.index >= len(self.animations):
                self.index = 0
            self.image = self.animations[int(self.index)]

    def update(self):
        self.animate()
        self.rect.y += 5
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()


class Spacegundrop(pygame.sprite.Sprite):

    def __init__(self, groups, pos):
        super().__init__(groups)
        self.index = 0
        self.animations = []
        self.animation_speed = 0.15
        self.load_animation()
        self.image = self.animations[self.index]
        self.rect = self.image.get_rect(center=pos)

    def load_animation(self):
        base_path = "player/player/Main Ship/Main Ship - Weapons/PNGs/space gun ammo/"
        self.animations = []
        for i in range(15):
            img = pygame.image.load(f"{base_path}/tile{i:03}.png").convert_alpha()
            img = pygame.transform.scale(img, (50, 50))
            self.animations.append(img)

    def animate(self):
        if self.animations:
            self.index += self.animation_speed
            if self.index >= len(self.animations):
                self.index = 0
            self.image = self.animations[int(self.index)]

    def update(self):
        self.animate()
        self.rect.y += 1
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()


class Canondrop(pygame.sprite.Sprite):

    def __init__(self, groups, pos):
        super().__init__(groups)
        self.index = 0
        self.animations = []
        self.animation_speed = 0.15
        self.load_animation()
        self.image = self.animations[self.index]
        self.rect = self.image.get_rect(center=pos)

    def load_animation(self):
        base_path = (
            "player/player/Main Ship/Main Ship - Weapons/PNGs/double canon ammo/pickup/"
        )
        self.animations = []
        for i in range(15):
            img = pygame.image.load(f"{base_path}/tile{i:03}.png").convert_alpha()
            img = pygame.transform.scale(img, (50, 50))
            self.animations.append(img)

    def animate(self):
        if self.animations:
            self.index += self.animation_speed
            if self.index >= len(self.animations):
                self.index = 0
            self.image = self.animations[int(self.index)]

    def update(self):
        self.animate()
        self.rect.y += 1
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()


class Healthdrop(pygame.sprite.Sprite):

    def __init__(self, groups, pos):
        super().__init__(groups)
        self.index = 0
        self.animations = []
        self.animation_speed = 0.15
        self.load_animation()
        self.image = self.animations[self.index]
        self.rect = self.image.get_rect(center=pos)

    def load_animation(self):
        base_path = "player/health pickup"
        self.animations = []
        for i in range(15):
            img = pygame.image.load(f"{base_path}/tile{i:03}.png").convert_alpha()
            img = pygame.transform.scale(img, (50, 50))
            self.animations.append(img)

    def animate(self):
        if self.animations:
            self.index += self.animation_speed
            if self.index >= len(self.animations):
                self.index = 0
            self.image = self.animations[int(self.index)]

    def update(self):
        self.animate()
        self.rect.y += 1
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()


class Bullet(pygame.sprite.Sprite):

    def __init__(self, groups, pos):
        super().__init__(groups)
        self.index = 0
        self.animations = []
        self.animation_speed = 0.15
        self.load_animation()
        self.image = self.animations[self.index]
        self.rect = self.image.get_rect(center=pos)

    def load_animation(self):
        base_path = "Bullet/"
        self.animations = []
        for i in range(4):
            img = pygame.image.load(f"{base_path}/tile{i:03}.png").convert_alpha()
            img = pygame.transform.scale(img, (10, 50))
            self.animations.append(img)

    def animate(self):
        if self.animations:
            self.index += self.animation_speed
            if self.index >= len(self.animations):
                self.index = 0
            self.image = self.animations[int(self.index)]

    def update(self):
        self.animate()
        self.rect.y -= 8
        if (
            self.rect.bottom < 0
        ):  # FIX: was checking .top which never triggers going upward
            self.kill()


class CanonBullet(pygame.sprite.Sprite):

    def __init__(self, groups, pos):
        super().__init__(groups)
        self.index = 0
        self.animations = []
        self.animation_speed = 0.15
        self.load_animation()
        self.image = self.animations[self.index]
        self.rect = self.image.get_rect(center=pos)

    def load_animation(self):
        base_path = "player/player/Main Ship/Main Ship - Weapons/PNGs/double canon ammo"
        self.animations = []
        for i in range(4):
            img = pygame.image.load(f"{base_path}/tile{i:03}.png").convert_alpha()
            img = pygame.transform.scale(img, (20, 50))
            self.animations.append(img)

    def animate(self):
        if self.animations:
            self.index += self.animation_speed
            if self.index >= len(self.animations):
                self.index = 0
            self.image = self.animations[int(self.index)]

    def update(self):
        self.animate()
        self.rect.y -= 8
        if (
            self.rect.bottom < 0
        ):  # FIX: was checking .top which never triggers going upward
            self.kill()


class DominatorBullet(pygame.sprite.Sprite):

    def __init__(self, groups, pos):
        super().__init__(groups)
        self.index = 0
        self.animations = []
        self.animation_speed = 0.15
        self.load_animation()
        self.image = self.animations[self.index]
        self.rect = self.image.get_rect(center=pos)

    def load_animation(self):
        base_path = "player/player/Main Ship/Main Ship - Weapons/PNGs/dominator canon"
        self.animations = []
        for i in range(9):
            img = pygame.image.load(f"{base_path}/tile{i:03}.png").convert_alpha()
            img = pygame.transform.scale(img, (50, 50))
            self.animations.append(img)

    def animate(self):
        if self.animations:
            self.index += self.animation_speed
            if self.index >= len(self.animations):
                self.index = 0
            self.image = self.animations[int(self.index)]

    def update(self):
        self.animate()
        self.rect.y -= 8
        if self.rect.bottom < 0:
            self.kill()


bullet_group = pygame.sprite.Group()


class Doubleplayercanonn(pygame.sprite.Sprite):

    def __init__(self, groups):
        super().__init__(groups)
        self.index = 0
        self.can_view = True
        self.animation_speed = 0.35
        self.animations = {}
        self.load_animation()
        self.status = "shoot"
        self.image = self.animations[self.status][0]
        self.rect = self.image.get_rect(center=(800, 500))
        self.player = player_group.sprite
        self.can_shoot = True
        self.last_shot_time = 0
        self.cooldown =1000
        self.has_fired_this_frame = [False, False]

    def load_animation(self):
        self.animations = {"idle": [], "shoot": []}
        img = pygame.image.load(
            "player/player/Main Ship/Main Ship - Weapons/PNGs/double canon/idle/tile000.png"
        ).convert_alpha()
        img = pygame.transform.scale(img, (95, 95))
        self.animations["idle"].append(img)
        for i in range(7):
            img = pygame.image.load(
                f"player/player/Main Ship/Main Ship - Weapons/PNGs/double canon/tile{i:03}.png"
            ).convert_alpha()
            img = pygame.transform.scale(img, (95, 95))
            self.animations["shoot"].append(img)

    def update_shoot_timer(self):
        current_time = pygame.time.get_ticks()
        if not self.can_shoot and current_time - self.last_shot_time >= self.cooldown:
            self.can_shoot = True
            self.has_fired_this_frame = [False, False]

    def animate(self):
        if not self.player or not self.player.alive():
            retryesgroup.remove()
            self.kill()
            return
        frames = self.animations[self.status]
        self.index += self.animation_speed
        if self.index >= len(frames):
            self.index = 0
            self.has_fired_this_frame = [False, False]

        current_frame = int(self.index)
        self.image = frames[current_frame]

        if self.status == "shoot":
            if current_frame == 1 and not self.has_fired_this_frame[0]:
                CanonBullet(bullet_group, (self.rect.centerx - 18, self.rect.top + 5))
                self.has_fired_this_frame[0] = True
            if current_frame == 2 and not self.has_fired_this_frame[1]:
                CanonBullet(bullet_group, (self.rect.centerx + 18, self.rect.top + 5))
                self.has_fired_this_frame[1] = True
        self.rect.center = self.player.rect.center

    def update(self):
        key = pygame.mouse.get_pressed()
        if key[0]:
            self.status = "shoot"
        else:
            self.status = "idle"
        self.update_shoot_timer()
        self.animate()


class Dominator(pygame.sprite.Sprite):

    def __init__(self, groups):
        super().__init__(groups)
        self.player = player_group.sprite
        self.index = 0
        self.animation_speed = 0.05
        self.animations = {}
        self.load_animation()
        self.status = "shoot"
        self.image = self.animations[self.status][0]
        self.rect = self.image.get_rect(center=player_group.sprite.rect.center)
        self.can_shoot = True
        self.last_shot_time = 0
        self.cooldown = 1000
        self.bullets = 3
        self.has_fired_this_frame = False

    def load_animation(self):
        self.animations = {"idle": [], "shoot": []}
        img = pygame.image.load(
            "player/player/Main Ship/Main Ship - Weapons/PNGs/big gun/idle/tile000.png"
        ).convert_alpha()
        img = pygame.transform.scale(img, (85, 85))
        self.animations["idle"].append(img)
        for i in range(7):
            img = pygame.image.load(
                f"player/player/Main Ship/Main Ship - Weapons/PNGs/big gun/tile{i:03}.png"
            ).convert_alpha()
            img = pygame.transform.scale(img, (85, 85))
            self.animations["shoot"].append(img)

    def update_shoot_timer(self):
        current_time = pygame.time.get_ticks()
        if not self.can_shoot and current_time - self.last_shot_time >= self.cooldown:
            self.can_shoot = True
            self.has_fired_this_frame = False

    def animate(self):
        frames = self.animations[self.status]
        self.index += self.animation_speed
        if self.index >= len(frames):
            self.index = 0
            self.has_fired_this_frame = False

        current_frame_int = int(self.index)
        self.image = frames[current_frame_int]

        if self.status == "shoot":
            if (
                current_frame_int == 5
                and self.can_shoot
                and not self.has_fired_this_frame
            ):
                self.bullets -= 1
                DominatorBullet(bullet_group, (self.rect.centerx, self.rect.top + 5))
                self.has_fired_this_frame = True

        else:
            self.kill()

    def update(self):
        player = player_group.sprite
        if player and player.alive():
            self.rect.center = (player.rect.centerx, player.rect.centery + 5)

        if not self.player or not self.player.alive():
            self.kill()
            return
        if self.bullets == 0:
            self.kill()
            return
        key = pygame.mouse.get_pressed()
        if key[0]:
            self.status = "shoot"
        else:
            self.status = "idle"
        self.update_shoot_timer()
        self.animate()


class EnemyBullet(pygame.sprite.Sprite):

    def __init__(self, groups, pos):
        super().__init__(groups)
        self.index = 0
        self.animations = []
        self.animation_speed = 0.15
        self.load_animation()
        self.image = self.animations[self.index]
        self.rect = self.image.get_rect(center=pos)

    def load_animation(self):
        base_path = "Bullet/"
        self.animations = []
        for i in range(4):
            img = pygame.image.load(f"{base_path}/tile{i:03}.png").convert_alpha()
            img = pygame.transform.rotate(img, 180)
            img = pygame.transform.scale(img, (10, 50))
            self.animations.append(img)

    def animate(self):
        if self.animations:
            self.index += self.animation_speed
            if self.index >= len(self.animations):
                self.index = 0
            self.image = self.animations[int(self.index)]

    def update(self):
        self.rect.y += 9
        self.animate()
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()


class EnemyBigBullet(pygame.sprite.Sprite):

    def __init__(self, groups, pos):
        super().__init__(groups)
        self.index = 0
        self.animations = []
        self.animation_speed = 0.15
        self.load_animation()
        self.image = self.animations[self.index]
        self.rect = self.image.get_rect(center=pos)

    def load_animation(self):
        base_path = "Big bullet/"
        self.animations = []
        for i in range(4):
            img = pygame.image.load(f"{base_path}/tile{i:03}.png").convert_alpha()
            img = pygame.transform.rotate(img, 180)
            img = pygame.transform.scale(img, (20, 50))
            self.animations.append(img)

    def animate(self):
        if self.animations:
            self.index += self.animation_speed
            if self.index >= len(self.animations):
                self.index = 0
            self.image = self.animations[int(self.index)]

    def update(self):
        self.animate()
        self.rect.y += 5
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()


class Playerdeath(pygame.sprite.Sprite):

    def __init__(self, groups, pos):
        super().__init__(groups)
        self.index = 0
        self.animations = []
        self.animation_speed = 0.15
        self.load_animation()
        self.image = self.animations[self.index]
        self.rect = self.image.get_rect(center=pos)

    def load_animation(self):
        base_path = "player/player/Main Ship/Main Ship - Bases/PNGs/death/"
        self.animations = []
        for i in range(7):
            img = pygame.image.load(f"{base_path}/tile{i:03}.png").convert_alpha()
            img = pygame.transform.scale(img, (95, 95))
            self.animations.append(img)

    def animate(self):
        if self.animations:
            self.index += self.animation_speed
            if self.index >= len(self.animations):
                self.kill()
            else:
                self.image = self.animations[int(self.index)]

    def update(self):
        self.animate()


power_up_group = pygame.sprite.Group()
speed = 7


class Player(pygame.sprite.Sprite):
    def __init__(self, groups,pos):
        super().__init__(groups)
        self.health = 100
        self.dead = False
        global timer
        timer = 200
        self.timer = timer
        global dead
        dead = self.dead
        self.death_group = death_group
        self._last_health_key = None
        self.img_full = PLAYER_FULL
        self.img_slight_damage = PLAYER_SLIGHT
        self.img_damaged = PLAYER_DAMAGED
        self.img_very_damaged = PLAYER_VERY_DAMAGED
        self.image = self.img_full
        self.rect = self.image.get_rect(center=(pos))
        self.can_shoot = True
        self.last_shot_time = 0
        self.cooldown = 300
        self.already_fired = False
        self.mask = pygame.mask.from_surface(self.image)

    def shooting_timer(self):
        current_time = pygame.time.get_ticks()
        if current_time - self.last_shot_time >= self.cooldown:
            self.can_shoot = True
            self.already_fired = False

    def move(self):
        keys = pygame.key.get_pressed()
        if (keys[pygame.K_LEFT] or keys[pygame.K_a]) and self.rect.left > 0:
            self.rect.x -= speed
        if (
            keys[pygame.K_RIGHT] or keys[pygame.K_d]
        ) and self.rect.right < SCREEN_WIDTH:
            self.rect.x += speed
        if (keys[pygame.K_UP] or keys[pygame.K_w]) and self.rect.top > 0:
            self.rect.y -= speed
        if (
            keys[pygame.K_DOWN] or keys[pygame.K_s]
        ) and self.rect.bottom < SCREEN_HEIGHT:
            self.rect.y += speed

    def shoot(self):
        keys = pygame.key.get_pressed()
        mousesensor = pygame.mouse.get_pressed()
        if (
            mousesensor[0]
            and self.can_shoot
            or (keys[pygame.K_SPACE])
            and self.can_shoot
        ):
            Bullet(bullet_group, (self.rect.centerx, self.rect.top))
            self.last_shot_time = pygame.time.get_ticks()
            self.can_shoot = False

    def collide_bullet(self):
        for bullet in pygame.sprite.spritecollide(self, enemybullet_group, False):
            if pygame.sprite.collide_mask(self, bullet):
                bullet.kill()
                global shake_timer
                if isinstance(bullet, EnemyBigBullet):
                    shake_timer += 5
                    self.health -= 5
                    self.update_image()
                if isinstance(bullet, EnemyBullet):
                    shake_timer += 5
                    self.health -= 3
                    self.update_image()
                if isinstance(bullet, Torpeedo):
                    shake_timer += 6
                    self.health -= 10
                    self.update_image()
    def update_image(self):
        if self.health <= 20:
            self.image = self.img_very_damaged
        elif self.health <= 50:
            self.image = self.img_damaged
        elif self.health <= 85:
            self.image = self.img_slight_damage
        else:
            self.image = self.img_full
        self.mask = pygame.mask.from_surface(self.image)

    def collide_pwerup(self):
        for sprite in pygame.sprite.spritecollide(self, power_up_group, False):
            if pygame.sprite.collide_mask(self, sprite):
                sprite.kill()
                if isinstance(sprite, Canondrop):
                    global double_cannon
                    double_cannon = Doubleplayercanonn(torpedo_group)
                if isinstance(sprite, Spacegundrop):
                    global doublespace_cannon
                    doublespace_cannon = Dominator(torpedo_group)
                if isinstance(sprite, Healthdrop):
                    self.health += 10
                    self.update_image()
    def collide_enemies(self):
        for sprite in pygame.sprite.spritecollide(self, enemygroup, False):
            if pygame.sprite.collide_mask(self, sprite):
                self.health -= 1000
                self.update_image()
        for sprite in pygame.sprite.spritecollide(self, scout_group, False):
            if pygame.sprite.collide_mask(self, sprite):
                self.health -= 1000
                self.update_image()
        for sprite in pygame.sprite.spritecollide(self, bomber_group, False):
            if pygame.sprite.collide_mask(self, sprite):
                self.health -= 1000
                self.update_image()
    def update(self):
        for laser in pygame.sprite.spritecollide(self, laser_group, False):
            if pygame.sprite.collide_mask(self, laser):
                self.health -= 1
                self.update_image()

        global shake_timer
        if self.health >= 100:
            self.health = 100
        self.collide_enemies()
        self.collide_pwerup()
        self.collide_bullet()
        if self.health <= 0 and not self.dead:
            shake_timer += 30
            global has_respawned
            has_respawned = False
            Playerdeath(self.death_group, (self.rect.centerx, self.rect.y + 48))
            global dead
            dead = True
            self.dead = True
            self.kill()

            return
        self.shooting_timer()
        self.move()
        self.shoot()


class Core(pygame.sprite.Sprite):

    def __init__(self, groups, pos):
        super().__init__(groups)
        self.frame_index = 0
        self.animations = {
            "shield": [],
            "shieldquit": [],
            "idle": [],
            "destruction": [],
        }
        self.status = "shield"
        self.is_vunerlball = False
        for i in range(1):
            img = pygame.image.load("core end/maincore.png").convert_alpha()
            img = pygame.transform.scale(img, (150, 150))
            self.animations["idle"].append(img)
        for i in range(1):
            img = pygame.image.load("core end/core.png").convert_alpha()
            img = pygame.transform.scale(img, (150, 150))
            self.animations["shield"].append(img)
        for i in range(21):
            img = pygame.image.load(
                f"core end/shield deactivate/tile{i:03}.png"
            ).convert_alpha()
            img = pygame.transform.scale(img, (150, 150))
            self.animations["shieldquit"].append(img)
        for i in range(13):
            img = pygame.image.load(f"core end/destroy/tile{i:03}.png").convert_alpha()
            img = pygame.transform.scale(img, (150, 150))
            self.animations["destruction"].append(img)
        self.animation_speed = 0.1
        self.image = self.animations[self.status][self.frame_index]
        self.rect = self.image.get_rect(center=pos)
        self.flash_timer = 0
        self.hp = 2500
        self.killed = False

    def flash(self):
        if self.flash_timer > 0:
            self.flash_timer -= 1
            img = self.image.copy()
            img.fill((255, 255, 255), special_flags=pygame.BLEND_RGB_ADD)
            self.image = img

    def animate(self):
        if not self.killed:
            self.frame_index += self.animation_speed
        if self.status not in ["shieldquit", "destruction", "idle"]:
            if self.is_vunerlball:
                self.status = "shieldquit"
            else:
                self.status = "shield"

        if (
            self.frame_index >= len(self.animations[self.status])
            and self.status == "shield"
        ):
            self.frame_index = 0
        if (
            self.frame_index >= len(self.animations[self.status])
            and self.status == "idle"
        ):
            self.frame_index = 0
        if (
            self.frame_index >= len(self.animations[self.status])
            and self.status == "shieldquit"
        ):
            self.is_vunerlball = True
            self.status = "idle"
            self.frame_index = 0

        if (
            self.frame_index >= len(self.animations[self.status])
            and self.status == "destruction"
        ):
            self.killed = True
            self.kill()
            laser_group.empty()
            return

        self.image = self.animations[self.status][int(self.frame_index)]

    def collide_bullet(self):
        if self.is_vunerlball:
            for bullet in pygame.sprite.spritecollide(
                self, bullet_group, True, pygame.sprite.collide_mask
            ):
                if isinstance(bullet, Bullet):
                    self.hp -= 500
                    self.flash_timer = 10
                elif isinstance(bullet, CanonBullet):
                    self.hp -= 50
                    self.flash_timer = 10
                elif isinstance(bullet, DominatorBullet):
                    self.hp -= 100
                    self.flash_timer = 10

    def ignore_bullets(self):
        if not self.is_vunerlball:
            pygame.sprite.spritecollide(
                self, bullet_group, True, pygame.sprite.collide_mask
            )

    def draw_health_bar(self, surface):
        bar_width = 400
        bar_height = 20
        fill = (self.hp / 2500) * bar_width
        pygame.draw.rect(
            surface, (255, 0, 0), (SCREEN_WIDTH - 900, 20, bar_width, bar_height)
        )
        pygame.draw.rect(
            surface, (0, 255, 0), (SCREEN_WIDTH - 900, 20, fill, bar_height)
        )

    def update(self):
        self.animate()
        self.collide_bullet()
        self.ignore_bullets()
        self.flash()
        if self.hp <= 0 and self.status != "destruction":
            self.animation_speed = 0.15
            self.status = "destruction"
            self.frame_index = 0
            if self.frame_index >= len(self.animations[self.status]):
                self.killed = True
                self.kill()


class Ray(pygame.sprite.Sprite):

    def __init__(self, groups, pos):
        super().__init__(groups)
        self.pos = pos
        self.index = 0
        self.animations = []
        self.animation_speed = 0.25
        self.load_animation()
        self.image = self.animations[0]
        self.rect = self.image.get_rect(midtop=pos)
        self.timer = 720

    def load_animation(self):
        base_path = "ray/"
        for i in range(4):
            img = pygame.image.load(f"{base_path}/tile{i:03}.png").convert_alpha()
            img = pygame.transform.scale(img, (100, SCREEN_HEIGHT))
            self.animations.append(img)

    def animate(self):
        self.index += self.animation_speed
        if self.index >= len(self.animations):
            self.index = 0

        self.image = self.animations[int(self.index)]

    def update(self):
        self.timer -= 1
        if self.timer <= 0:
            self.kill()
            return
        self.animate()


coregroup = pygame.sprite.Group()


class Dreadnought(pygame.sprite.Sprite):

    def __init__(self, groups, pos):
        super().__init__(groups)
        self.size = (750, 750)
        self.direction = 1
        self.dying = False
        self.status = "idle"
        self.animations = {"weapon": [], "SHIELD": [], "destruction": [], "idle": []}
        self.canshoot = True
        self.vulnerable = False
        for i in range(59):
            img = pygame.image.load(
                f"dreadnought/weapon/tile{i:03}.png"
            ).convert_alpha()
            img = pygame.transform.rotate(img, 180)
            img = pygame.transform.scale(img, self.size)
            self.animations["weapon"].append(img)
        for i in range(1):
            img = pygame.image.load(f"dreadnought/idle/tile{i:03}.png").convert_alpha()
            img = pygame.transform.rotate(img, 180)
            img = pygame.transform.scale(img, self.size)
            self.animations["idle"].append(img)
        for i in range(12):
            img = pygame.image.load(
                f"dreadnought/destruction/tile{i:03}.png"
            ).convert_alpha()
            img = pygame.transform.rotate(img, 180)
            img = pygame.transform.scale(img, self.size)
            self.animations["destruction"].append(img)
        self.frame_index = 0
        current_frames = self.animations[self.status]
        self.image = current_frames[int(self.frame_index)]
        self.rect = self.image.get_rect(center=(800, 300))
        self.rect = self.image.get_rect(center=self.rect.center)
        self.timer = randint(250, 450)
        self.core = Core(coregroup, (self.rect.centerx, self.rect.centery - 80))
        self.isavailablethisframe = True
        self.anim_speed = 0.1

    def animate(self):
        if self.status != "destruction":
            if self.isavailablethisframe:
                if self.timer <= 250:
                    self.isavailablethisframe = False
                    self.core.status = "shieldquit"
                    self.core.frame_index = 0

            if self.status == "weapon":
                if self.frame_index >= 13 and self.canshoot:
                    Ray(laser_group, (self.rect.centerx + 20, self.rect.bottom - 90))
                    self.canshoot = False
                if self.frame_index >= 58:
                    self.core.is_vunerlball = False
                    self.core.status = "shield"
                    self.timer = randint(450, 720)
                    self.status = "idle"
                    self.frame_index = 0
                    self.isavailablethisframe = True
                    laser_group.empty()

        current_frames = self.animations[self.status]
        self.frame_index += self.anim_speed

        if self.status != "destruction":
            if self.frame_index >= len(current_frames):
                self.frame_index = 0
                self.canshoot = True
        else:
            if self.frame_index >= len(current_frames):
                self.kill()
                return

        self.image = current_frames[int(self.frame_index)]
        self.rect = self.image.get_rect(self.pos)

    def update(self):
        if not self.dying:
            self.timer -= 1
            if self.timer <= 0:
                self.status = "weapon"
        if len(coregroup) <= 0 and not self.dying:
            laser_group.empty()
            self.status = "destruction"
            self.frame_index = 0
            self.dying = True
        self.animate()


class Fighter(pygame.sprite.Sprite):

    def __init__(self, groups, pos):
        super().__init__(groups)
        self.animations = {}
        self.status = "weapon"
        self.direction = -4
        self.frame_index = 0
        self.animation_speed = 0.05
        self.load_animation()
        self.image = self.animations[self.status][self.frame_index]
        self.rect = self.image.get_rect(center=(pos))
        self.flash_timer = 0
        self.hp = 5
        self.hpbar = EnemyHealthBarBG(enemyhpbar_group, self)
        self.hpbarfill = EnemyHealthBarFill(enemyhpbarfill_group, self, self.hp)
        self.shot_count = 0
        self.has_fired_this_frame = False
        self.can_shoot = False

    def load_animation(self):
        base_path = "fighter/"
        folders = ["destruction", "shield", "weapon"]
        for folder in folders:
            frames = []
            for i in range(9):
                img = pygame.image.load(
                    f"{base_path}{folder}/tile{i:03}.png"
                ).convert_alpha()
                img = pygame.transform.scale(img, (150, 150))
                img = pygame.transform.rotate(img, 180)
                frames.append(img)
            self.animations[folder] = frames

    def animate(self):
        if self.status in self.animations:
            current_frames = self.animations[self.status]
            if current_frames:
                self.frame_index += self.animation_speed
                if self.frame_index >= len(current_frames):
                    if self.status == "destruction":
                        self.animation_speed = 0.15
                        self.kill()
                        return
                    else:
                        self.frame_index = 0

                current_frame_int = int(self.frame_index)
                self.image = current_frames[current_frame_int]

                if self.status == "weapon":
                    if (
                        current_frame_int == 1
                        and not self.has_fired_this_frame
                        and self.can_shoot
                    ):
                        EnemyBullet(
                            enemybullet_group,
                            (self.rect.centerx - 17, self.rect.centery + 25),
                        )
                        self.has_fired_this_frame = True
                    elif (
                        current_frame_int == 4
                        and not self.has_fired_this_frame
                        and self.can_shoot
                    ):
                        EnemyBullet(
                            enemybullet_group,
                            (self.rect.centerx + 17, self.rect.centery + 25),
                        )
                        self.has_fired_this_frame = True
                    elif (
                        current_frame_int == 7
                        and not self.has_fired_this_frame
                        and self.can_shoot
                    ):
                        EnemyBullet(
                            enemybullet_group,
                            (self.rect.centerx - 17, self.rect.centery + 25),
                        )
                        self.has_fired_this_frame = True
                    if current_frame_int not in [1, 4, 7]:
                        self.has_fired_this_frame = False

    def flash(self):
        if self.flash_timer > 0:
            self.flash_timer -= 1
            img = self.image.copy()
            img.fill((255, 255, 255), special_flags=pygame.BLEND_RGB_ADD)
            self.image = img

    def collide_bullet(self):
        for bullet in pygame.sprite.spritecollide(
            self, bullet_group, True, pygame.sprite.collide_mask
        ):
            if isinstance(bullet, Bullet):
                self.hp -= 5
                self.flash_timer = 10
            elif isinstance(bullet, CanonBullet):
                self.hp -= 10
                self.flash_timer = 10
            elif isinstance(bullet, DominatorBullet):
                self.hp -= 100
                self.flash_timer = 10

    def update(self):
        if pygame.sprite.spritecollide(
            self, death_group, False, pygame.sprite.collide_mask
        ):
            self.animation_speed = 0.15
            self.status = "destruction"
        global kill_counter
        if self.status != "destruction" and self.can_shoot:
            self.collide_bullet()
            if self.hp <= 0:
                kill_counter += 1
                self.animation_speed = 0.15
                self.remove(enemygroup)
                self.add(death_anim_group)
                self.status = "destruction"
                self.frame_index = 0
                if 2 > randint(1, 20):
                    Canondrop(power_up_group, (self.rect.centerx, self.rect.centery))
                if 2 > randint(1, 3):
                    Healthdrop(power_up_group, (self.rect.centerx, self.rect.centery))
        self.rect.y += 2
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()
        if self.rect.top > -20:
            self.can_shoot = True
        self.animate()
        self.flash()


laser_group = pygame.sprite.GroupSingle()


class Frigate(pygame.sprite.Sprite):

    def __init__(self, groups, pos):
        super().__init__(groups)
        self.animations = {}
        self.status = "weapon"
        self.direction = -1
        self.frame_index = 0
        self.animation_speed = 0.05
        self.load_animation()
        self.image = self.animations[self.status][self.frame_index]
        self.rect = self.image.get_rect(center=pos)
        self.has_fired_this_frame = False
        self.mask = pygame.mask.from_surface(self.image)
        self._last_mask_frame = (self.status, 0)
        self.hp = 25
        self.flash_timer = 0
        self.can_shoot = False
        self.hpbar = EnemyHealthBarBG(enemyhpbar_group, self)
        self.hpbarfill = EnemyHealthBarFill(enemyhpbarfill_group, self, self.hp)

    def load_animation(self):
        base_path = "frigate/"
        folders = {"destruction": 9, "shield": 9, "weapon": 7}
        for folder, frame_count in folders.items():
            frames = []
            for i in range(frame_count):
                img = pygame.image.load(
                    f"{base_path}{folder}/tile{i:03}.png"
                ).convert_alpha()
                img = pygame.transform.scale(img, (200, 200))
                img = pygame.transform.rotate(img, 180)
                frames.append(img)
            self.animations[folder] = frames

    def animate(self):
        if self.status in self.animations:
            current_frames = self.animations[self.status]
            self.frame_index += self.animation_speed

            if self.frame_index >= len(current_frames):
                if self.status == "destruction":
                    self.animation_speed = 0.15
                    self.kill()
                    return
                else:
                    self.frame_index = 0

            current_frame_int = int(self.frame_index)
            self.image = current_frames[current_frame_int]
            if self.status == "weapon":
                if self.can_shoot:
                    if current_frame_int == 2 and not self.has_fired_this_frame:
                        EnemyBigBullet(
                            enemybullet_group,
                            (self.rect.centerx - 40, self.rect.centery + 10),
                        )
                        EnemyBigBullet(
                            enemybullet_group,
                            (self.rect.centerx + 40, self.rect.centery + 10),
                        )
                        self.has_fired_this_frame = True
                    elif current_frame_int == 4 and not self.has_fired_this_frame:
                        EnemyBullet(
                            enemybullet_group,
                            (self.rect.centerx - 17, self.rect.centery + 30),
                        )
                        EnemyBullet(
                            enemybullet_group,
                            (self.rect.centerx + 17, self.rect.centery + 30),
                        )
                        self.has_fired_this_frame = True
                if current_frame_int not in [2, 4]:
                    self.has_fired_this_frame = False

    def flash(self):
        if self.flash_timer > 0:
            self.flash_timer -= 1
            img = self.image.copy()
            img.fill((255, 255, 255), special_flags=pygame.BLEND_RGB_ADD)
            self.image = img

    def collide_bullet(self):
        for bullet in pygame.sprite.spritecollide(
            self, bullet_group, True, pygame.sprite.collide_mask
        ):
            if isinstance(bullet, Bullet):
                self.hp -= 5
                self.flash_timer = 10
            elif isinstance(bullet, CanonBullet):
                self.hp -= 10
                self.flash_timer = 10
            elif isinstance(bullet, DominatorBullet):
                self.hp -= 200
                self.flash_timer = 10

    def update(self):
        global shake_timer
        if pygame.sprite.spritecollide(
            self, death_group, False, pygame.sprite.collide_mask
        ):
            self.hp -= 50
        global kill_counter
        if self.status != "destruction":
            self.collide_bullet()
            if self.hp <= 0:
                kill_counter += 3
                self.animation_speed = 0.15
                self.status = "destruction"
                self.remove(enemygroup)
                self.add(death_anim_group)
                self.frame_index = 0
                if 2 > randint(1, 10):
                    Canondrop(power_up_group, (self.rect.centerx, self.rect.centery))
                Healthdrop(power_up_group, (self.rect.centerx, self.rect.centery))
                shake_timer += 5
        self.rect.y += 1
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()
        if self.rect.top > -20:
            self.can_shoot = True
        self.animate()
        self.flash()


class Torpeedolauncher(pygame.sprite.Sprite):

    def __init__(self, groups, pos):
        super().__init__(groups)
        self.animations = {}
        self.status = "weapon"
        self.direction = -1
        self.frame_index = 0
        self.animation_speed = 0.05
        self.load_animation()
        self.image = self.animations[self.status][self.frame_index]
        self.rect = self.image.get_rect(center=pos)
        self.has_fired_this_frame = False
        self.mask = pygame.mask.from_surface(self.image)
        self._last_mask_frame = (self.status, 0)
        self.hp = 25
        self.flash_timer = 0
        self.can_shoot = False
        self.hpbar = EnemyHealthBarBG(enemyhpbar_group, self)
        self.hpbarfill = EnemyHealthBarFill(enemyhpbarfill_group, self, self.hp)

    def load_animation(self):
        base_path = "torpeedo launcher/"
        folders = {"destruction": 10, "weapon": 16}
        for folder, frame_count in folders.items():
            frames = []
            for i in range(frame_count):
                img = pygame.image.load(
                    f"{base_path}{folder}/tile{i:03}.png"
                ).convert_alpha()
                img = pygame.transform.scale(img, (200, 200))
                img = pygame.transform.rotate(img, 180)
                frames.append(img)
            self.animations[folder] = frames

    def animate(self):
        if self.status in self.animations:
            current_frames = self.animations[self.status]
            self.frame_index += self.animation_speed

            if self.frame_index >= len(current_frames):
                if self.status == "destruction":
                    self.kill()
                    return
                else:
                    self.frame_index = 0

            current_frame_int = int(self.frame_index)
            self.image = current_frames[current_frame_int]

            if self.status == "weapon":
                if self.can_shoot:
                    if current_frame_int == 5 and not self.has_fired_this_frame:
                        Torpeedo(
                            enemybullet_group,
                            (self.rect.centerx - 20, self.rect.bottom - 30),
                        )
                        self.has_fired_this_frame = True
                    elif current_frame_int == 7 and not self.has_fired_this_frame:
                        Torpeedo(
                            enemybullet_group,
                            (self.rect.centerx + 20, self.rect.bottom - 30),
                        )
                        self.has_fired_this_frame = True
                    elif current_frame_int == 9 and not self.has_fired_this_frame:
                        Torpeedo(
                            enemybullet_group,
                            (self.rect.centerx - 40, self.rect.bottom - 30),
                        )
                        self.has_fired_this_frame = True
                    elif current_frame_int == 11 and not self.has_fired_this_frame:
                        Torpeedo(
                            enemybullet_group,
                            (self.rect.centerx + 40, self.rect.bottom - 30),
                        )
                        self.has_fired_this_frame = True
                    elif current_frame_int == 13 and not self.has_fired_this_frame:
                        Torpeedo(
                            enemybullet_group,
                            (self.rect.centerx - 60, self.rect.bottom - 30),
                        )
                        self.has_fired_this_frame = True
                    elif current_frame_int == 15 and not self.has_fired_this_frame:
                        Torpeedo(
                            enemybullet_group,
                            (self.rect.centerx + 60, self.rect.bottom - 30),
                        )
                        self.has_fired_this_frame = True
                    if current_frame_int not in [5, 7, 9, 11, 13, 15]:
                        self.has_fired_this_frame = False

    def flash(self):
        if self.flash_timer > 0:
            self.flash_timer -= 1
            img = self.image.copy()
            img.fill((255, 255, 255), special_flags=pygame.BLEND_RGB_ADD)
            self.image = img

    def collide_bullet(self):
        for bullet in pygame.sprite.spritecollide(
            self, bullet_group, True, pygame.sprite.collide_mask
        ):
            if isinstance(bullet, Bullet):
                self.hp -= 5
                self.flash_timer = 10
            elif isinstance(bullet, CanonBullet):
                self.hp -= 10
                self.flash_timer = 10
            elif isinstance(bullet, DominatorBullet):
                self.hp -= 200
                self.flash_timer = 10

    def update(self):
        global shake_timer
        if pygame.sprite.spritecollide(
            self, death_group, False, pygame.sprite.collide_mask
        ):
            self.animation_speed = 0.15
            self.status = "destruction"
        global kill_counter
        if self.status != "destruction":
            self.collide_bullet()
            if self.hp <= 0:
                shake_timer += 6
                kill_counter += 5
                self.animation_speed = 0.15
                self.status = "destruction"
                self.remove(enemygroup)
                self.add(death_anim_group)
                self.frame_index = 0
                if 2 > randint(1, 5):
                    Canondrop(power_up_group, (self.rect.centerx, self.rect.centery))
                Healthdrop(power_up_group, (self.rect.centerx, self.rect.centery))

        self.rect.y += 1
        if self.rect.top > SCREEN_HEIGHT:
            self.kill()
        if self.rect.top > -20:
            self.can_shoot = True
        self.animate()
        self.flash()


class ScoutLeader(pygame.sprite.Sprite):

    def __init__(self, groups, pos):
        super().__init__(groups)
        self.animations = {"idle": [], "destruction": [], "shield": []}
        self.status = "idle"
        self.frame_index = 0
        self.anim_speed = 0.15
        self.speed = 1

        idle_image = pygame.image.load("scout/idle/tile000.png").convert_alpha()
        idle_image = pygame.transform.scale(idle_image, (150, 150))
        idle_image = pygame.transform.rotate(idle_image, 180)
        self.animations["idle"].append(idle_image)

        for i in range(10):
            img = pygame.image.load(f"scout/destruction/tile{i:03}.png").convert_alpha()
            img = pygame.transform.rotate(img, 180)
            img = pygame.transform.scale(img, (150, 150))
            self.animations["destruction"].append(img)

        for i in range(14):
            img = pygame.image.load(f"scout/shield/tile{i:03}.png").convert_alpha()
            img = pygame.transform.rotate(img, 180)
            img = pygame.transform.scale(img, (150, 150))
            self.animations["shield"].append(img)

        self.image = self.animations["idle"][0]
        self.rect = self.image.get_rect(center=pos)

    def animate(self):
        if self.status == "destruction":
            self.frame_index += self.anim_speed
            self.remove(enemygroup)
            self.add(death_anim_group)
            if self.frame_index >= len(self.animations["destruction"]):
                self.kill()
                return
            self.image = self.animations["destruction"][int(self.frame_index)]

        elif self.status == "shield":
            self.frame_index += self.anim_speed
            if self.frame_index >= len(self.animations["shield"]):
                self.frame_index = 0
            self.image = self.animations["shield"][int(self.frame_index)]

        elif self.status == "idle":
            self.image = self.animations["idle"][0]

    def collide_bullet(self):
        for bullet in pygame.sprite.spritecollide(
            self, bullet_group, True, pygame.sprite.collide_mask
        ):
            if self.status == "idle":
                self.status = "destruction"
                self.frame_index = 0


    def update(self):
        self.collide_bullet()
        player = player_group.sprite
        if player:
            direction = pygame.math.Vector2(
                player.rect.centerx - self.rect.centerx,
                player.rect.centery - self.rect.centery,
            )
            direction.normalize_ip()
            self.rect.x += direction.x * self.speed
            self.rect.y += direction.y * self.speed
        self.animate()

scout_group = pygame.sprite.Group()


class ScoutFollower(pygame.sprite.Sprite):

    def __init__(self, groups, leader, offset_x, offset_y):
        super().__init__(groups)
        self.leader = leader
        self.offset_x = offset_x
        self.offset_y = offset_y
        self.animations = {"idle": [], "destruction": []}
        self.status = "idle"
        self.frame_index = 0
        self.anim_speed = 0.3

        idle_image = pygame.image.load("scout/idle/tile000.png").convert_alpha()
        idle_image = pygame.transform.scale(idle_image, (150, 150))
        idle_image = pygame.transform.rotate(idle_image, 180)
        self.animations["idle"].append(idle_image)

        for i in range(10):
            img = pygame.image.load(f"scout/destruction/tile{i:03}.png").convert_alpha()
            img = pygame.transform.rotate(img, 180)
            img = pygame.transform.scale(img, (150, 150))
            self.animations["destruction"].append(img)

        self.image = self.animations["idle"][0]
        self.rect = self.image.get_rect(center=leader.rect.center)

    def animate(self):
        if self.status == "destruction":
            self.anim_speed = 0.15
            self.remove(enemygroup)
            self.add(death_anim_group)
            self.frame_index += self.anim_speed
            if self.frame_index >= len(self.animations["destruction"]):
                self.kill()
                return
            self.image = self.animations["destruction"][int(self.frame_index)]
        elif self.status == "idle":
            self.image = self.animations["idle"][0]

    def collide_bullet(self):
        for bullet in pygame.sprite.spritecollide(
            self, bullet_group, True, pygame.sprite.collide_mask
        ):
            self.status = "destruction"
            self.frame_index = 0

    def update(self):
        if not self.leader or not self.leader.alive():
            self.kill()
            return
        self.drift = random.uniform(0.01, 0.05)
        target_x = self.leader.rect.centerx + self.offset_x
        target_y = self.leader.rect.centery + self.offset_y

        self.rect.centerx += (target_x - self.rect.centerx) * self.drift
        self.rect.centery += (target_y - self.rect.centery) * self.drift

        if self.status != "destruction":
            self.collide_bullet()
        self.animate()


currentwave = 0
wave_started = False


def scout_formation(leader, group):
    # inner semicircle - sides and below only
    ScoutFollower(group, leader, 70, 40)
    ScoutFollower(group, leader, 80, 0)
    ScoutFollower(group, leader, 70, -40)
    ScoutFollower(group, leader, 0, 80)
    ScoutFollower(group, leader, -70, 40)
    ScoutFollower(group, leader, -80, 0)
    ScoutFollower(group, leader, -70, -40)

    # middle semicircle - sides and below only
    ScoutFollower(group, leader, 160, 0)
    ScoutFollower(group, leader, 140, 80)
    ScoutFollower(group, leader, 80, 140)
    ScoutFollower(group, leader, 0, 160)
    ScoutFollower(group, leader, -80, 140)
    ScoutFollower(group, leader, -140, 80)
    ScoutFollower(group, leader, -160, 0)

    # outer semicircle - sides and below only
    ScoutFollower(group, leader, 240, 0)
    ScoutFollower(group, leader, 200, 120)
    ScoutFollower(group, leader, 120, 200)
    ScoutFollower(group, leader, 0, 240)
    ScoutFollower(group, leader, -120, 200)
    ScoutFollower(group, leader, -200, 120)
    ScoutFollower(group, leader, -240, 0)


class BomberShield(pygame.sprite.Sprite):

    def __init__(self, groups, bomber):
        super().__init__(groups)
        self.bomber = bomber
        self.animations = BOMBER_SHIELD_FRAMES  
        self.frame_index = 0
        self.anim_speed = 0.15
        self.image = self.animations[0]
        self.rect = self.image.get_rect(
            midtop=(self.bomber.rect.centerx, self.bomber.rect.bottom - 90)
        )

    def update(self):
        pygame.sprite.spritecollide(self, bullet_group, True)
        if not self.bomber or not self.bomber.alive():
            self.kill()
            return
        self.frame_index += self.anim_speed
        if self.frame_index >= len(self.animations):
            self.frame_index = 0
        self.image = self.animations[int(self.frame_index)]
        self.rect.midtop = (self.bomber.rect.centerx, self.bomber.rect.bottom - 300)
        if self.rect.y >= SCREEN_HEIGHT:
            self.kill()


class Bomber(pygame.sprite.Sprite):

    def __init__(self, groups, pos):
        super().__init__(groups)
        self.animations = {"idle": [], "destruction": []}
        self.status = "idle"
        self.frame_index = 0
        self.anim_speed = 0.15
        self.animations["idle"].append(BOMBER_IDLE)
        self.animations["destruction"] = BOMBER_DESTRUCTION
        self.image = self.animations["idle"][0]
        self.rect = self.image.get_rect(center=pos)

    def animate(self):
        if self.status == "destruction":
            self.frame_index += self.anim_speed
            if self.frame_index >= len(self.animations["destruction"]):
                self.kill()
                return
            self.image = self.animations["destruction"][int(self.frame_index)]
        elif self.status == "idle":
            self.image = self.animations["idle"][0]

    def collide_bullet(self):
        pygame.sprite.spritecollide(self, bullet_group, True, pygame.sprite.collide_mask)

    def update(self):
        self.rect.y += 8
        if self.status != "destruction":
            self.collide_bullet()
        if self.rect.y >= SCREEN_HEIGHT:
            self.kill()
        self.animate()
SCOUT_SPAWN_X = [
    SCREEN_WIDTH // 2,          
    SCREEN_WIDTH // 2,          
    -150,                       
    SCREEN_WIDTH + 150,         
    -150,                       
    SCREEN_WIDTH + 150,         
    -150,                       
    SCREEN_WIDTH + 150,         
]

SCOUT_SPAWN_Y = [
    -150,                       
    SCREEN_HEIGHT + 150,        
    SCREEN_HEIGHT // 2,         
    SCREEN_HEIGHT // 2,         
    -150,                       
    -150,                       
    SCREEN_HEIGHT + 150,        
    SCREEN_HEIGHT + 150,        
]
def spawn_scout_army():
    for i in range(20):
        x = random.choice(SCOUT_SPAWN_X) + random.randint(-200, 200)
        y = random.choice(SCOUT_SPAWN_Y) + random.randint(-200, 200)
        ScoutLeader(scout_group, (x, y))
bomber_group = pygame.sprite.Group()
bomber_shield_group = pygame.sprite.Group()


def spawn_bomber_wall(group):
    enemygroup.empty()
    bomber_size = 200
    total_bombers = SCREEN_WIDTH // bomber_size
    gap = random.randint(0, total_bombers - 1)

    for i in range(total_bombers):
        if i == gap:
            continue
        x = i * bomber_size + bomber_size // 2
        y = -100
        b = Bomber(group, (x, y))
        BomberShield(group, b)


bomber_wave_count = 0
MAX_BOMBER_WAVES = 0
last_bomber_spawn = pygame.time.get_ticks()
bomber_spawn_delay = 2000
enemygroup = pygame.sprite.Group()
canon_group = pygame.sprite.Group()
torpedo_group = pygame.sprite.Group()
map_group = pygame.sprite.GroupSingle()
my_map = Map(map_group)
dread_group = pygame.sprite.GroupSingle()
cannon_group = pygame.sprite.Group()
slot_group = pygame.sprite.Group()
player_group = pygame.sprite.GroupSingle()
death_group = pygame.sprite.Group()
death_anim_group = pygame.sprite.Group()
double_cannon = None
doublespace_cannon = None
clock = pygame.time.Clock()
dead = False


# Single file - fighters in a straight line
def formation_line_fighters(enemygroup, offset_x=0, offset_y=0):
    Fighter(enemygroup, (200 + offset_x, -40 + offset_y))
    Fighter(enemygroup, (200 + offset_x, -180 + offset_y))
    Fighter(enemygroup, (200 + offset_x, -320 + offset_y))
    Fighter(enemygroup, (200 + offset_x, -460 + offset_y))


# Two columns marching down
def formation_double_column(enemygroup, offset_x=0, offset_y=0):
    Fighter(enemygroup, (150 + offset_x, -40 + offset_y))
    Fighter(enemygroup, (350 + offset_x, -40 + offset_y))
    Fighter(enemygroup, (150 + offset_x, -200 + offset_y))
    Fighter(enemygroup, (350 + offset_x, -200 + offset_y))
    Fighter(enemygroup, (150 + offset_x, -360 + offset_y))
    Fighter(enemygroup, (350 + offset_x, -360 + offset_y))


# Wide horizontal sweep
def formation_sweep(enemygroup, offset_x=0, offset_y=0):
    Fighter(enemygroup, (150 + offset_x, -40 + offset_y))
    Fighter(enemygroup, (250 + offset_x, -40 + offset_y))
    Fighter(enemygroup, (350 + offset_x, -40 + offset_y))
    Fighter(enemygroup, (450 + offset_x, -40 + offset_y))
    Fighter(enemygroup, (550 + offset_x, -40 + offset_y))


# Inverted V - fighters fan outward
def formation_inverted_v(enemygroup, offset_x=0, offset_y=0):
    Fighter(enemygroup, (200 + offset_x, -40 + offset_y))
    Fighter(enemygroup, (150 + offset_x, -180 + offset_y))
    Fighter(enemygroup, (250 + offset_x, -180 + offset_y))
    Fighter(enemygroup, (100 + offset_x, -360 + offset_y))
    Fighter(enemygroup, (300 + offset_x, -360 + offset_y))


# V-Shape - Fighters leading the charge
def formation_v_fighters(enemygroup, offset_x=0, offset_y=0):
    Fighter(enemygroup, (200 + offset_x, -40 + offset_y))
    Fighter(enemygroup, (100 + offset_x, -160 + offset_y))
    Fighter(enemygroup, (300 + offset_x, -160 + offset_y))
    Fighter(enemygroup, (0 + offset_x, -280 + offset_y))
    Fighter(enemygroup, (400 + offset_x, -280 + offset_y))


# Arrow tip - Frigate backed by Fighters
def formation_arrow_mixed(enemygroup, offset_x=0, offset_y=0):
    Frigate(enemygroup, (200 + offset_x, -60 + offset_y))
    Fighter(enemygroup, (80 + offset_x, -220 + offset_y))
    Fighter(enemygroup, (320 + offset_x, -220 + offset_y))
    Fighter(enemygroup, (-40 + offset_x, -380 + offset_y))
    Fighter(enemygroup, (440 + offset_x, -380 + offset_y))


# Horizontal wall - Torpeedolaunchers up front
def formation_wall_torpedo(enemygroup, offset_x=0, offset_y=0):
    Torpeedolauncher(enemygroup, (0 + offset_x, -40 + offset_y))
    Torpeedolauncher(enemygroup, (200 + offset_x, -40 + offset_y))
    Torpeedolauncher(enemygroup, (400 + offset_x, -40 + offset_y))
    Fighter(enemygroup, (100 + offset_x, -240 + offset_y))
    Fighter(enemygroup, (300 + offset_x, -240 + offset_y))


# Diamond - Frigate core, Fighters on edges
def formation_diamond(enemygroup, offset_x=0, offset_y=0):
    Fighter(enemygroup, (200 + offset_x, -40 + offset_y))
    Fighter(enemygroup, (0 + offset_x, -200 + offset_y))
    Frigate(enemygroup, (200 + offset_x, -200 + offset_y))
    Fighter(enemygroup, (400 + offset_x, -200 + offset_y))
    Fighter(enemygroup, (200 + offset_x, -400 + offset_y))


# Pincer - Torpeedolaunchers on wings, Frigates in center
def formation_pincer(enemygroup, offset_x=0, offset_y=0):
    Torpeedolauncher(enemygroup, (-100 + offset_x, -40 + offset_y))
    Torpeedolauncher(enemygroup, (500 + offset_x, -40 + offset_y))
    Frigate(enemygroup, (100 + offset_x, -200 + offset_y))
    Frigate(enemygroup, (300 + offset_x, -200 + offset_y))
    Fighter(enemygroup, (200 + offset_x, -450 + offset_y))


# Spiral - enemies curve inward as they descend
def formation_spiral(enemygroup, offset_x=0, offset_y=0):
    Fighter(enemygroup, (400 + offset_x, -40 + offset_y))
    Fighter(enemygroup, (320 + offset_x, -140 + offset_y))
    Frigate(enemygroup, (240 + offset_x, -240 + offset_y))
    Fighter(enemygroup, (160 + offset_x, -340 + offset_y))
    Fighter(enemygroup, (80 + offset_x, -440 + offset_y))
    Torpeedolauncher(enemygroup, (0 + offset_x, -540 + offset_y))


# Cross - Torpeedolaunchers horizontal, Frigates vertical
def formation_cross(enemygroup, offset_x=0, offset_y=0):
    Torpeedolauncher(enemygroup, (0 + offset_x, -200 + offset_y))
    Torpeedolauncher(enemygroup, (400 + offset_x, -200 + offset_y))
    Frigate(enemygroup, (200 + offset_x, -40 + offset_y))
    Frigate(enemygroup, (200 + offset_x, -200 + offset_y))
    Frigate(enemygroup, (200 + offset_x, -400 + offset_y))
    Fighter(enemygroup, (200 + offset_x, -650 + offset_y))


# Staircase - descending steps left to right
def formation_staircase(enemygroup, offset_x=0, offset_y=0):
    Fighter(enemygroup, (0 + offset_x, -40 + offset_y))
    Fighter(enemygroup, (100 + offset_x, -160 + offset_y))
    Frigate(enemygroup, (200 + offset_x, -280 + offset_y))
    Frigate(enemygroup, (300 + offset_x, -400 + offset_y))
    Torpeedolauncher(enemygroup, (400 + offset_x, -520 + offset_y))
    Fighter(enemygroup, (500 + offset_x, -720 + offset_y))


# Flanking wings - two Torpeedolaunchers sweep wide, Fighters close in behind
def formation_flanking_wings(enemygroup, offset_x=0, offset_y=0):
    Torpeedolauncher(enemygroup, (-200 + offset_x, -40 + offset_y))
    Torpeedolauncher(enemygroup, (600 + offset_x, -40 + offset_y))
    Fighter(enemygroup, (-100 + offset_x, -280 + offset_y))
    Fighter(enemygroup, (500 + offset_x, -280 + offset_y))
    Frigate(enemygroup, (50 + offset_x, -480 + offset_y))
    Frigate(enemygroup, (350 + offset_x, -480 + offset_y))
    Fighter(enemygroup, (200 + offset_x, -750 + offset_y))


# Arrowhead escort - tight Frigate tip with Fighter bodyguards fanning out
def formation_arrowhead_escort(enemygroup, offset_x=0, offset_y=0):
    Frigate(enemygroup, (200 + offset_x, -40 + offset_y))
    Frigate(enemygroup, (100 + offset_x, -200 + offset_y))
    Frigate(enemygroup, (300 + offset_x, -200 + offset_y))
    Fighter(enemygroup, (-50 + offset_x, -420 + offset_y))
    Fighter(enemygroup, (450 + offset_x, -420 + offset_y))
    Fighter(enemygroup, (50 + offset_x, -600 + offset_y))
    Fighter(enemygroup, (350 + offset_x, -600 + offset_y))


# Ambush - Torpeedolaunchers hidden deep back, Fighters rush first as bait
def formation_ambush(enemygroup, offset_x=0, offset_y=0):
    Fighter(enemygroup, (50 + offset_x, -40 + offset_y))
    Fighter(enemygroup, (200 + offset_x, -40 + offset_y))
    Fighter(enemygroup, (350 + offset_x, -40 + offset_y))
    Torpeedolauncher(enemygroup, (0 + offset_x, -600 + offset_y))
    Torpeedolauncher(enemygroup, (200 + offset_x, -700 + offset_y))
    Torpeedolauncher(enemygroup, (400 + offset_x, -600 + offset_y))


# Spine - alternating classes down a center column with Fighter ribs
def formation_spine(enemygroup, offset_x=0, offset_y=0):
    Fighter(enemygroup, (50 + offset_x, -40 + offset_y))
    Fighter(enemygroup, (350 + offset_x, -40 + offset_y))
    Frigate(enemygroup, (200 + offset_x, -160 + offset_y))
    Fighter(enemygroup, (50 + offset_x, -320 + offset_y))
    Fighter(enemygroup, (350 + offset_x, -320 + offset_y))
    Torpeedolauncher(enemygroup, (200 + offset_x, -440 + offset_y))
    Fighter(enemygroup, (50 + offset_x, -700 + offset_y))
    Fighter(enemygroup, (350 + offset_x, -700 + offset_y))


easy_formations = [
    formation_v_fighters,
    formation_line_fighters,
    formation_double_column,
    formation_sweep,
    formation_inverted_v,
]

medium_formations = [
    formation_arrow_mixed,
    formation_diamond,
    formation_cross,
    formation_staircase,
    formation_spine,
]

hard_formations = [
    formation_wall_torpedo,
    formation_pincer,
    formation_spiral,
    formation_flanking_wings,
    formation_arrowhead_escort,
    formation_ambush,
]
formation_difficulty = 1

cooldown_by_difficulty = {1: 2000, 2: 2000, 3: 2000}


def spawn_formation(enemygroup, diff):
    if len(enemygroup) > MAX_ENEMIES:
        return
    offset_x = random.choice([150, 300, 450, 600, 750])
    if diff == 1:
        random.choice(easy_formations)(enemygroup, offset_x=offset_x, offset_y=-200)
    elif diff == 2:
        random.choice(medium_formations)(enemygroup, offset_x=offset_x, offset_y=-200)
    elif diff == 3:
        roll = random.random()
        if roll < 0.60:
            random.choice(hard_formations)(enemygroup, offset_x=offset_x, offset_y=-200)
        elif roll < 0.90:
            random.choice(medium_formations)(
                enemygroup, offset_x=offset_x, offset_y=-200
            )
        else:
            random.choice(easy_formations)(enemygroup, offset_x=offset_x, offset_y=-200)


running = True
retryes = 4
difficulty = 3
has_respawned = False
kill_text = space_fonte.render(f"{kill_counter}", True, (255, 255, 255))
spawn_cooldown = 000
last_spawn_time = pygame.time.get_ticks()
formations_in_wave = 1
current_wave_spawned = 0
waiting_for_clear = False
last_spawn_time = pygame.time.get_ticks()
healthBargroup = pygame.sprite.Group()
retryesgroup = pygame.sprite.Group()
healthfill_group = pygame.sprite.Group()
Canondrop(power_up_group, (700, 500))
if retryes == 4:
    number1 = Retryes(retryesgroup, (SCREEN_WIDTH - 50, 50))
    number2 = Retryes(retryesgroup, (SCREEN_WIDTH - 50, 100))
    number3 = Retryes(retryesgroup, (SCREEN_WIDTH - 50, 150))
    number4 = Retryes(retryesgroup, (SCREEN_WIDTH - 50, 200))
    number5 = Retryes(retryesgroup, (SCREEN_WIDTH - 50, 250))
while running:
    if len(scout_group) > 0 or len(bomber_group) > 0:
        enemygroup.empty()
    current_time = pygame.time.get_ticks()
    if bomber_wave_count < MAX_BOMBER_WAVES:
        if current_time - last_bomber_spawn >= bomber_spawn_delay:
            spawn_bomber_wall(bomber_group)
            last_bomber_spawn = current_time
            bomber_wave_count += 1
    spawn_cooldown = cooldown_by_difficulty[formation_difficulty]
    if retryes == 3:
        number5.remove(retryesgroup)
    if retryes == 2:
        number4.remove(retryesgroup)
    if retryes == 1:
        number3.remove(retryesgroup)
    if retryes == 0:
        number2.remove(retryesgroup)
    if retryes == -1:
        number1.remove(retryesgroup)
    if not waiting_for_clear:
        if current_wave_spawned < formations_in_wave:
            if current_time - last_spawn_time >= spawn_cooldown:
                spawn_formation(enemygroup, formation_difficulty)
                last_spawn_time = current_time
                current_wave_spawned += 1
                if current_wave_spawned >= formations_in_wave:
                    waiting_for_clear = True

    if waiting_for_clear and len(enemygroup) == 0:
       current_wave_spawned = 0
       waiting_for_clear = False
       last_spawn_time = current_time

    total_enemies = len(enemygroup) + len(death_anim_group)
    if retryes >= 0 and not has_respawned:
        retryes -= 1
        has_respawned = True
        Player((player_group, death_group),(400,600))
        healthfill_group.empty()
        HealthBarFill(healthfill_group, player_group.sprite)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
    # --- UPDATE ---
    Player(player_group)
    retryesgroup.update()
    map_group.update()
    enemygroup.update()
    canon_group.update()
    death_group.update()
    bullet_group.update()
    slot_group.update()
    torpedo_group.update()
    player_group.update()
    enemybullet_group.update()
    power_up_group.update()
    healthBargroup.update()
    healthfill_group.update()
    enemyhpbar_group.update()
    enemyhpbarfill_group.update()
    scout_group.update()
    bomber_group.update()
    # --- DRAW ---
    if kill_counter >= 50 and formation_difficulty < 3:
        MAX_BOMBER_WAVES += 10
        formation_difficulty = 3
    elif kill_counter >= 25 and formation_difficulty < 2:
        spawn_scout_army()
        formation_difficulty = 2
    map_group.draw(screen)
    laser_group.update()
    healthBargroup.draw(screen)
    healthfill_group.draw(screen)
    slot_group.draw(screen)
    death_group.draw(screen)
    enemygroup.draw(screen)
    canon_group.draw(screen)
    enemybullet_group.draw(screen)
    power_up_group.draw(screen)
    bullet_group.draw(screen)
    player_group.draw(screen)
    torpedo_group.draw(screen)
    laser_group.draw(screen)
    coregroup.update()
    coregroup.draw(screen)
    death_anim_group.update()
    death_anim_group.draw(screen)
    enemyhpbar_group.draw(screen)
    enemyhpbarfill_group.draw(screen)
    retryesgroup.draw(screen)
    bomber_group.draw(screen)
    scout_group.draw(screen)

    kill_text = space_fonte.render(f"{kill_counter}%", True, (255, 255, 255))
    offset_x, offset_y = 0, 0
    if shake_timer > 0:
        shake_timer -= 1
        offset_x = random.randint(-8, 8)
        offset_y = random.randint(-8, 8)
        screen.blit(screen, (offset_x, offset_y))
    screen.blit(kill_text, (SCREEN_WIDTH / 2, 50))
    for Core in coregroup:
        core = Core
        core.draw_health_bar(screen)
    if dead and retryes <= 0:
        lose_menu = space_fonte.render("GAME OVER", True, (255, 255, 255))
        screen.blit(lose_menu, (SCREEN_WIDTH // 2 - lose_menu.get_width() // 2, SCREEN_HEIGHT // 2 - 100))

        restart_text = space_fonte.render("RESTART", True, (255, 255, 255))
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
        screen.blit(restart_text, restart_rect)

        for event in pygame.event.get():
            if event.type == pygame.MOUSEBUTTONDOWN:
                if restart_rect.collidepoint(event.pos):
                    kill_counter = 0
                    dead = False
                    has_respawned = False
                    retryes = 4
                    enemygroup.empty()
                    scout_group.empty()
                    bomber_group.empty()
                    bullet_group.empty()
                    enemybullet_group.empty()
                    death_group.empty()
                    death_anim_group.empty()
                    formation_difficulty = 1
    if kill_counter >= 100:
        enemygroup.empty()
        bomber_group.empty()
        thanks_text = space_fonte.render("THANKS FOR PLAYING!", True, (255, 255, 255))
        screen.blit(thanks_text, (450, SCREEN_HEIGHT // 2))
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
