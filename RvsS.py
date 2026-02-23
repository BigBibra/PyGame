import arcade
import math
import random

from arcade import SpriteList
from arcade.gui import UITextureButton, UIManager, UIAnchorLayout, UIBoxLayout, UIFlatButton
from arcade.particles import FadeParticle, Emitter, EmitInterval, EmitBurst
from pyglet.graphics import Batch

SMOKE_TEX = arcade.make_soft_circle_texture(20, arcade.color.LIGHT_GRAY, 255, 80)
PUFF_TEX = arcade.make_soft_circle_texture(20, arcade.color.BLACK, 255, 50)
SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080
SCREEN_TITLE = "Skibidi survivors"


def gravity_drag(p):
    p.change_y += -0.03
    p.change_x *= 0.92
    p.change_y *= 0.92


def smoke_mutator(p):
    p.scale_x *= 1.02
    p.scale_y *= 1.02
    p.alpha = max(0, p.alpha - 2)


class Axe(arcade.Sprite):
    def __init__(self, x, y, lvl):
        super().__init__(center_x=x, center_y=y, path_or_texture=':resources:images/items/flagRed2.png', scale=0.5)

        self.side_speed = random.randint(-15, 15)
        self.top_speed = random.randint(5, 15)
        self.gravity_speed = 0.5
        self.damage = 100 + 50 * lvl
        self.damaged = []


class Bullet(arcade.Sprite):
    def __init__(self, x, y, to_x, to_y, lvl):
        super().__init__(center_x=x, center_y=y, path_or_texture=':resources:images/game_pictures/trace_01.png', scale=0.2)
        self.speed = 12
        self.damage = 25 + 25 * lvl

        x_diff = to_x - x
        y_diff = to_y - y
        self.b_angle = math.atan2(y_diff, x_diff)

        self.angle = math.degrees(-self.b_angle + math.acos(0))


class Lightning(arcade.Sprite):
    def __init__(self, x, y):
        super().__init__(center_y=y, center_x=x, path_or_texture=':resources:images/game_pictures/spark_06.png', scale=(0.5, 1.8))

        self.color = (0, 0, 120)


class LightningStrike(arcade.Sprite):
    def __init__(self, x, y, lvl):
        super().__init__(center_x=x, center_y=y,
                         path_or_texture=':resources:images/game_pictures/light_03.png')

        self.scale = (0.4 + 0.2 * lvl, 0.4 + 0.2 * lvl)
        self.damage = 200 + 200 * lvl
        self.damaged = []
        self.normal_color = self.color
        self.is_ready = False
        self.color = (0, 0, 120, 80)


class Slice(arcade.Sprite):
    def __init__(self, x, y):
        super().__init__(center_x=x, center_y=y, angle=random.randint(0, 180),
                         path_or_texture=':resources:images/pre_slice.png', scale=(2, 100))

        self.damage = 200
        self.normal_color = self.color
        self.color = (255, 0, 0, 50)


class Wave(arcade.Sprite):
    def __init__(self, x, y, lvl):
        super().__init__(center_x=x, center_y=y, path_or_texture=":resources:images/game_pictures/circle_02.png", scale=0)

        self.damage = 50 * lvl
        self.lvl = lvl
        self.damaged = []
        self.max_scale = 0.6 * lvl
        self.used = False
        self.is_ready = False

    def in_use(self):
        if self.scale[0] < self.max_scale:
            self.scale = (self.scale[0] + 0.01 + 0.01 * (self.lvl - 1), self.scale[1] + 0.01 + 0.01 * (self.lvl - 1))
        elif self.scale[0] >= self.max_scale:
            self.used = True


class Player(arcade.Sprite):
    def __init__(self, x, y):
        super().__init__(center_x=x, center_y=y,
                         path_or_texture=":resources:images/animated_characters/robot/robot_idle.png",
                         scale=0.7)

        self.texture_n = 0
        self.idle_texture = ':resources:images/animated_characters/robot/robot_idle.png'
        self.texture_time = 0.2

        self.is_walking = False

        self.is_damaged = False
        self.max_health = 1000
        self.normal_color = self.color
        self.speed = 2
        self.health = 1000
        self.touch_dmg = 100
        self.exp = 0
        self.weapon_list = {'wave': 1, 'lightning_strike': 0, 'bullet': 0, 'axe': 0, 'revive': 1}

    def update(self, delta_time: float = 1 / 60, *args, **kwargs):
        self.center_x += self.change_x
        self.center_y += self.change_y
        if self.texture_time <= 0:
            self.texture_n += 1
            self.texture_time = 0.2
        else:
            self.texture_time -= delta_time
        if self.texture_n > 7:
            self.texture_n = 0
        if self.change_x != 0 or self.change_y != 0:
            if self.change_x > 0:
                self.texture = arcade.load_texture(f':resources:images/animated_characters/robot/robot_walk{self.texture_n}.png')
            else:
                self.texture = arcade.load_texture(f':resources:images/animated_characters/robot/robot_walk{self.texture_n}.png').flip_horizontally()
        else:
            self.texture = arcade.load_texture(self.idle_texture)


class WeakEnemy(arcade.Sprite):
    def __init__(self, lvl):
        super().__init__(path_or_texture=":resources:images/enemies/saw.png", scale=0.7)

        self.speed = 1
        self.health = 100 * lvl
        self.touch_dmg = 100

        self.texture_n = 0
        self.texture_time = 0.1

    def update(self, delta_time: float = 1 / 60, *args, **kwargs):
        self.center_x += self.change_x
        self.center_y += self.change_y


class StrongEnemy(arcade.Sprite):
    def __init__(self, lvl):
        super().__init__(path_or_texture=":resources:images/enemies/saw.png", scale=1.4)

        self.texture_time = 0.1
        self.texture_n = 0

        self.speed = 0.8
        self.health = 500 * lvl
        self.touch_dmg = 250


    def update(self, delta_time: float = 1 / 60, *args, **kwargs):
        self.center_x += self.change_x
        self.center_y += self.change_y


class MainMenuView(arcade.View):
    def __init__(self, game_view):
        super().__init__()
        self.background_color = arcade.color.BOTTLE_GREEN
        self.manager = UIManager()
        self.game_view = game_view

        self.spawn_time = 0.5

        self.anchor_layout = UIAnchorLayout()
        self.box_layout = UIBoxLayout(vertical=True, space_between=10)

        self.setup_widgets()

        self.anchor_layout.add(self.box_layout)
        self.manager.add(self.anchor_layout)
        self.batch = Batch()
        self.start_button = UITextureButton(text='Начать игру', texture=arcade.load_texture(':resources:images/enemies/saw.png'), scale=1)
        self.enemy_list = SpriteList()

    def setup_widgets(self):
        self.manager.enable()
        start_button = UIFlatButton(text="Начать игру", width=200, height=50, color=arcade.color.BLUE)
        start_button.center_x = SCREEN_WIDTH // 2 + 200
        start_button.center_y = SCREEN_HEIGHT // 2 + 200
        start_button.on_click = lambda event: self.start_game()
        self.box_layout.add(start_button)
        exit_button = UIFlatButton(text="Выйти из игры", width=200, height=50, color=arcade.color.BLUE)
        exit_button.center_x = SCREEN_WIDTH // 2 - 200
        exit_button.center_y = SCREEN_HEIGHT // 2 - 200
        exit_button.on_click = lambda event: self.window.close()
        self.box_layout.add(exit_button)

    def start_game(self):
        self.manager.disable()
        self.window.show_view(self.game_view)

    def on_draw(self):
        self.clear()
        self.enemy_list.draw()
        self.manager.draw()
        self.batch.draw()

    def on_update(self, delta_time):
        if self.spawn_time < 0:
            for _ in range(2):
                enemy = WeakEnemy(1)
                enemy.position = random.choice([(SCREEN_WIDTH + 100, random.randint(800, SCREEN_HEIGHT)),
                                                 (random.randint(800, SCREEN_WIDTH), SCREEN_HEIGHT + 100)])
                enemy.change_y = random.randint(-10, -5)
                enemy.change_x = random.randint(-10, -5)
                self.enemy_list.append(enemy)
                self.spawn_time = 0.5
        else:
            self.spawn_time -= delta_time

        for enemy in self.enemy_list:
            enemy.update(delta_time)
            if enemy.center_x < -100 and enemy.center_y < -100:
                enemy.remove_from_sprite_lists()


class MyGameOverView(arcade.View):
    def __init__(self, x, y):
        super().__init__()
        self.x = x
        self.y = y
        self.batch = Batch()
        self.fade = 5

    def on_draw(self):
        self.clear()
        self.batch.draw()

    def on_update(self, delta_time):
        self.gameover_text = arcade.Text("GAME OVER!", self.x, self.y + 200,
                                         (255, 255, 255, self.fade), font_size=100, anchor_x="center", batch=self.batch)
        self.skibidi_text = arcade.Text("Нажми ENTER, чтобы выйти в главное меню", self.x, self.y,
                                        (255, 255, 255, self.fade), font_size=20, anchor_x="center", batch=self.batch)
        if self.fade < 255:
            self.fade += 10

    def on_key_press(self, key, modifiers):
        if key == arcade.key.ENTER:
            self.window.show_view(MainMenuView(MyGameView()))


class MyGameView(arcade.View):
    def __init__(self):
        super().__init__()

        self.player = Player(0, 0)
        self.player_sprites = arcade.SpriteList()
        self.player_sprites.append(self.player)

        self.game_manager = UIManager()

        self.game_anchor_layout = UIAnchorLayout()
        self.game_box_layout = UIBoxLayout(vertical=True, space_between=10)

        self.game_anchor_layout.add(self.game_box_layout)
        self.game_manager.add(self.game_anchor_layout)

        self.background_color = arcade.color.BOTTLE_GREEN
        self.flag = False
        self.lvl_up = False
        self.in_animation = False
        self.paused = False
        self.heaven_flag = False
        self.revived = False
        self.exp_flag = 0
        self.next_lvl = 500
        self.slice_flag = False
        self.slice_sliced_flag = False
        self.sliced_flag = False
        self.striked_flag = False
        self.slice_n = 5
        self.bullet_n = 4 * self.player.weapon_list['bullet']
        self.enemy_n = 10
        self.l_strike_n = 3 + self.player.weapon_list['lightning_strike']
        self.batch = Batch()

        self.enemy_wave_cnt = 0

        self.enemy_lvl = 1
        self.strong_enemy_lvl = 1
        self.nearest_enemy_n = 0
        self.nearest_enemy_hp = 100

        self.wave_timer = 1
        self.l_strike_timer = 20
        self.is_damaged_timer = 0.5
        self.axe_timer = 5
        self.bullet_timer = 5
        self.bullet_mini_timer = 0.2

        self.fade = 9
        self.shake = 1
        self.delta_time = 0
        self.heaven_time = 1
        self.anim_time = 1
        self.arc_width = 0

        self.enable_manager()

        self.wave_list = arcade.SpriteList()
        self.slice_list = arcade.SpriteList()
        self.l_strike_list = arcade.SpriteList()
        self.lightning_list = arcade.SpriteList()
        self.bullet_list = arcade.SpriteList()
        self.enemy_list = arcade.SpriteList()
        self.light_list = arcade.SpriteList()
        self.axe_list = arcade.SpriteList()
        self.sticks = arcade.SpriteList()
        self.heaven_list = arcade.SpriteList()
        self.on_death_effects = []

        self.spawn_timer = 5
        self.strong_spawn_timer = 25
        self.slice_timer = 10

        self.world_camera = arcade.camera.Camera2D()
        self.world_camera.position = self.player.position

        self.spawn_rect = arcade.Rect(self.player.center_x - SCREEN_WIDTH // 2 - 50,
                                      self.player.center_x + SCREEN_WIDTH // 2 + 50,
                                      self.player.center_y - SCREEN_HEIGHT // 2 - 50,
                                      self.player.center_y + SCREEN_HEIGHT // 2 + 50, SCREEN_WIDTH,
                                      SCREEN_HEIGHT, self.player.center_x, self.player.center_y)

    def unpause(self):
        self.game_box_layout.clear()
        self.game_manager.disable()
        self.paused = False

    def upgrade(self, name):
        self.player.weapon_list[name] += 1
        self.unpause()

    def enable_manager(self):
        self.game_manager.enable()

    def back_to_menu(self):
        self.game_manager.disable()
        self.paused = False
        self.window.show_view(MainMenuView(MyGameView()))


    def on_draw(self):
        """Отрисовка всех спрайтов"""
        self.clear()
        self.heaven_list.draw()
        self.bullet_list.draw()
        self.wave_list.draw()
        self.axe_list.draw()
        self.enemy_list.draw()
        self.player_sprites.draw()
        self.world_camera.use()
        self.slice_list.draw()
        self.l_strike_list.draw()
        self.lightning_list.draw()
        self.sticks.draw()
        for e in self.on_death_effects:
            e.draw()

        if self.paused:
            arcade.draw_lbwh_rectangle_filled(self.world_camera.position[0] - SCREEN_WIDTH // 2 - 200,
                                              self.world_camera.position[1] - SCREEN_HEIGHT // 2 - 200,
                                              SCREEN_WIDTH + 400, SCREEN_HEIGHT + 400, (0, 0, 0, int(255 * 0.8)))
            self.game_manager.draw()
        elif self.in_animation and not self.paused:
            if not self.revived and self.player.weapon_list['revive'] > 0:
                if not self.heaven_flag:
                    light1 = arcade.Sprite(path_or_texture=':resources:images/pre_slice.png',
                                           center_y=self.player.center_y,
                                           center_x=self.player.center_x, scale=(0, 13))
                    light2 = arcade.Sprite(path_or_texture=':resources:images/pre_slice.png',
                                           center_y=self.player.center_y,
                                           center_x=self.player.center_x, scale=(0, 13))
                    light1.color = (250, 250, 160, 180)
                    light2.color = (220, 255, 220)
                    self.heaven_list.append(light1)
                    self.heaven_list.append(light2)
                    self.heaven_flag = True
                for i in range(2):
                    stick = arcade.Sprite(path_or_texture=':resources:images/pre_slice.png',
                                          center_y=self.player.center_y - SCREEN_HEIGHT // 2 - 100,
                                          center_x=random.randint(int(self.player.center_x - SCREEN_WIDTH // 2),
                                                                  int(self.player.center_x + SCREEN_WIDTH // 2)),
                                          scale=(0.5, 1))
                    stick.change_y = random.randint(5, 30)
                    stick.color = (220, 255, 220)
                    self.sticks.append(stick)
                if self.heaven_time <= 0:
                    arcade.draw_lbwh_rectangle_filled(self.world_camera.position[0] - SCREEN_WIDTH // 2 - 200,
                                                      self.world_camera.position[1] - SCREEN_HEIGHT // 2 - 200,
                                                      SCREEN_WIDTH + 400, SCREEN_HEIGHT + 400,
                                                      (255, 255, 255, self.fade))
                    if self.fade < 255:
                        self.fade += 3
                    else:
                        self.fade = 9
                        self.player.health = 500
                        self.revived = True
                        self.flag = False
                        self.in_animation = False
                        self.enemy_list = arcade.SpriteList()
                        self.slice_list = arcade.SpriteList()
                        self.heaven_list = arcade.SpriteList()
                        self.sticks = arcade.SpriteList()
                else:
                    self.heaven_time -= self.delta_time
            else:
                self.fountain.draw()
                self.world_camera.position = (
                    random.randint(int(self.player.center_x - self.shake), int(self.player.center_x + self.shake)),
                    random.randint(int(self.player.center_y - self.shake), int(self.player.center_y + self.shake)))
                if self.shake < 25:
                    self.shake += 2
                if self.anim_time <= 0:
                    arcade.draw_lbwh_rectangle_filled(self.world_camera.position[0] - SCREEN_WIDTH // 2 - 200,
                                                      self.world_camera.position[1] - SCREEN_HEIGHT // 2 - 200,
                                                      SCREEN_WIDTH + 400, SCREEN_HEIGHT + 400, (0, 0, 0, self.fade))
                    if self.fade < 255:
                        self.fade += 3
                    else:
                        gameover_view = MyGameOverView(self.player.center_x, self.player.center_y)
                        self.window.show_view(gameover_view)
                else:
                    self.anim_time -= self.delta_time
                if self.arc_width != 80:
                    self.arc_width += 4

        self.batch.draw()

    def on_update(self, delta_time):
        self.delta_time = delta_time
        for e in self.on_death_effects:
            e.update(delta_time)
        if self.paused:
            pass
        elif self.in_animation:
            self.fountain.update(delta_time)
            for stick in self.sticks:
                stick.update()
            if not self.revived:
                if self.heaven_list[0].scale[0] < 9:
                    self.heaven_list[0].scale = (self.heaven_list[0].scale[0] + 0.2, 13)
                    self.heaven_list[1].scale = (self.heaven_list[1].scale[0] + 0.1, 13)
        else:
            self.player.update(delta_time=delta_time)
            plr_x = self.player.center_x
            plr_y = self.player.center_y

            nearest_enemy_list = sorted([enemy for enemy in self.enemy_list],
                                        key=lambda x: ((plr_x - x.position[0]) ** 2 + (
                                                plr_y - x.position[1]) ** 2) ** 0.5)

            self.HP_text = arcade.Text(
                f"HP: {self.player.health} / {self.player.max_health}",
                self.world_camera.position[0] - SCREEN_WIDTH // 2 + 50,
                self.world_camera.position[1] + SCREEN_HEIGHT // 2 - 50,
                arcade.color.ARCADE_GREEN,
                20,
                batch=self.batch
            )

            self.enemy_wave_text = arcade.Text(
                f"Enemy wave: {self.enemy_wave_cnt}",
                self.world_camera.position[0] - 120,
                self.world_camera.position[1] + SCREEN_HEIGHT // 2 - 100,
                arcade.color.COOL_BLACK,
                30,
                batch=self.batch
            )

            self.EXP_text = arcade.Text(
                f"EXP: {self.player.exp} / {self.next_lvl}",
                self.world_camera.position[0] - SCREEN_WIDTH // 2 + 50,
                self.world_camera.position[1] + SCREEN_HEIGHT // 2 - 100,
                arcade.color.SKY_BLUE,
                20,
                batch=self.batch
            )

            if (self.player.exp >= self.next_lvl and self.player.exp != self.exp_flag):
                self.player.exp = 0
                self.next_lvl += 500
                self.lvl_up = True
                self.player.touch_dmg += 100
                wave_button = UIFlatButton(text="Волна", width=200, height=50, color=arcade.color.BLUE)
                wave_button.center_x = self.player.center_x
                wave_button.center_y = self.player.center_y
                wave_button.on_click = lambda event: self.upgrade('wave')
                self.game_box_layout.add(wave_button)
                bullet_button = UIFlatButton(text="Пули", width=200, height=50,
                                               color=arcade.color.BLUE)
                bullet_button.center_x = self.player.center_x
                bullet_button.center_y = self.player.center_y
                bullet_button.on_click = lambda event: self.upgrade('bullet')
                self.game_box_layout.add(bullet_button)
                l_strike_button = UIFlatButton(text="Удар молний", width=200, height=50, color=arcade.color.BLUE)
                l_strike_button.center_x = self.player.center_x
                l_strike_button.center_y = self.player.center_y
                l_strike_button.on_click = lambda event: self.upgrade('lightning_strike')
                self.game_box_layout.add(l_strike_button)
                axe_button = UIFlatButton(text="Топоры", width=200, height=50,
                                             color=arcade.color.BLUE)
                axe_button.center_x = self.player.center_x
                axe_button.center_y = self.player.center_y
                axe_button.on_click = lambda event: self.upgrade('axe')
                self.game_box_layout.add(axe_button)
                self.game_manager.enable()
                self.paused = True
                # self.player.weapon_list['wave'] += 1
                # self.player.weapon_list['lightning_strike'] += 1
                # self.player.weapon_list['bullet'] += 1
                # self.player.weapon_list['axe'] += 1

            if self.slice_timer <= 3 and not self.slice_sliced_flag:
                self.slice_sliced_flag = True
                for _ in range(self.slice_n):
                    self.slice_list.append(Slice(random.randint(-SCREEN_WIDTH // 2, SCREEN_WIDTH // 2) + plr_x,
                                                 random.randint(-SCREEN_HEIGHT // 2, SCREEN_HEIGHT // 2) + plr_y))

            if self.slice_timer <= 0.2:
                for slice in self.slice_list:
                    slice.color = slice.normal_color
                    slice.texture = arcade.load_texture(":resources:/images/slice.png")
                if not self.sliced_flag:
                    for plr in self.player_sprites:
                        slice_hit_list = arcade.check_for_collision_with_list(plr, self.slice_list)
                        for slice in slice_hit_list:
                            self.player.health -= slice.damage
                            self.sliced_flag = True
                            self.player.is_damaged = True
                self.slice_flag = True

            if self.slice_timer <= 0:
                self.slice_sliced_flag = False
                self.sliced_flag = False
                self.slice_list = arcade.SpriteList()
                self.slice_timer = 10
            else:
                self.slice_timer -= delta_time

            for axe in self.axe_list:
                axe.center_x += axe.side_speed
                axe.center_y += axe.top_speed
                axe.top_speed -= axe.gravity_speed
                axe.angle += 5
                if axe.center_y <= self.player.center_y - SCREEN_HEIGHT // 2 - 150:
                    axe.remove_from_sprite_lists()

            if self.axe_timer <= 0 and self.player.weapon_list['axe'] > 0:
                for _ in range(self.player.weapon_list['axe']):
                    axe = Axe(plr_x, plr_y, self.player.weapon_list['axe'])
                    self.axe_list.append(axe)
                self.axe_timer = 5
            else:
                self.axe_timer -= delta_time

            for axe in self.axe_list:
                axe_hit_list = arcade.check_for_collision_with_list(axe, self.enemy_list)
                for enemy in axe_hit_list:
                    if enemy not in axe.damaged:
                        enemy.health -= axe.damage
                        axe.damaged.append(enemy)

            if self.l_strike_timer <= 0.5 and not self.striked_flag and self.player.weapon_list['lightning_strike'] > 0:
                self.striked_flag = True
                self.l_strike_list = arcade.SpriteList()
                for _ in range(self.l_strike_n):
                    x = random.randint(-SCREEN_WIDTH // 2, SCREEN_WIDTH // 2) + plr_x
                    y = random.randint(-SCREEN_HEIGHT // 2, SCREEN_HEIGHT // 2) + plr_y
                    self.l_strike_list.append(LightningStrike(x, y, self.player.weapon_list['lightning_strike']))
                    self.lightning_list.append(Lightning(x, y + 460))

            if self.l_strike_timer <= 0:
                self.lightning_list = arcade.SpriteList()
                self.l_strike_list = arcade.SpriteList()
                self.l_strike_timer = 20
                self.striked_flag = False
            else:
                self.l_strike_timer -= delta_time

            if self.nearest_enemy_hp <= 0:
                self.nearest_enemy_n += 1
                self.nearest_enemy_hp = nearest_enemy_list[self.nearest_enemy_n].health

            if self.bullet_timer <= 0:
                if self.bullet_n > 0 and nearest_enemy_list and self.bullet_mini_timer <= 0:
                    bullet = Bullet(plr_x, plr_y, nearest_enemy_list[self.nearest_enemy_n].center_x,
                                    nearest_enemy_list[self.nearest_enemy_n].center_y,
                                    self.player.weapon_list['bullet'])
                    self.bullet_list.append(bullet)
                    self.bullet_n -= 1
                    self.bullet_mini_timer = 0.2
                    self.nearest_enemy_hp -= 25 + 25 * self.player.weapon_list['bullet']
                elif self.bullet_n <= 0:
                    self.bullet_n = 4 + 2 * self.player.weapon_list['bullet']
                    self.bullet_timer = 5
                    self.nearest_enemy_n = 0
                else:
                    self.bullet_mini_timer -= delta_time
            else:
                self.bullet_timer -= delta_time

            for bullet in self.bullet_list:
                bullet.center_x += math.cos(bullet.b_angle) * bullet.speed
                bullet.center_y += math.sin(bullet.b_angle) * bullet.speed

            for enemy in self.enemy_list:
                bullet_hit_list = arcade.check_for_collision_with_list(enemy, self.bullet_list)
                for bullet in bullet_hit_list:
                    enemy.health -= bullet.damage
                    bullet.remove_from_sprite_lists()

            enemy_hit_list = arcade.check_for_collision_with_list(self.player, self.enemy_list)
            for enemy in enemy_hit_list:
                if not self.player.is_damaged:
                    self.player.is_damaged = True
                    self.player.health -= enemy.touch_dmg
                enemy.health -= self.player.touch_dmg

            for enemy in self.enemy_list:
                wave_hit_list = arcade.check_for_collision_with_list(enemy, self.wave_list)
                for wave in wave_hit_list:
                    if enemy not in wave.damaged:
                        enemy.health -= wave.damage
                        wave.damaged.append(enemy)
                l_strike_hit_list = arcade.check_for_collision_with_list(enemy, self.l_strike_list)
                for strike in l_strike_hit_list:
                    if enemy not in strike.damaged:
                        enemy.health -= strike.damage
                        strike.damaged.append(enemy)

            if self.player.health <= 0 and self.flag is False:
                self.fountain = Emitter(
                    center_xy=(plr_x, plr_y),
                    emit_controller=EmitInterval(0.0005),
                    particle_factory=lambda e: FadeParticle(
                        filename_or_texture=PUFF_TEX,
                        change_xy=(random.uniform(-2, 2), random.uniform(10, 15)),
                        lifetime=random.uniform(0.8, 1.6),
                        start_alpha=240, end_alpha=0,
                        scale=random.uniform(0.4, 0.8)), )
                self.player.texture = arcade.load_texture(
                    ":resources:/images/animated_characters/male_person/malePerson_idle.png")
                self.flag = True
                self.in_animation = True

            self.world_camera.position = arcade.math.lerp(self.world_camera.position, self.player.position, 0.1)

            if self.spawn_timer <= 0:
                self.enemy_wave_cnt += 1
                if self.enemy_wave_cnt % 5 == 0:
                    for _ in range(5):
                        enemy = StrongEnemy(self.enemy_lvl)
                        enemy.position = random.choice([(plr_x + SCREEN_WIDTH // 2 + 150,
                                                         random.randint(int(plr_y - SCREEN_HEIGHT // 2),
                                                                        int(plr_y + SCREEN_HEIGHT // 2))),
                                                        (plr_x - SCREEN_WIDTH // 2 - 150,
                                                         random.randint(int(plr_y - SCREEN_HEIGHT // 2),
                                                                        int(plr_y + SCREEN_HEIGHT // 2))),
                                                        (random.randint(int(plr_x - SCREEN_WIDTH // 2),
                                                                        int(plr_x + SCREEN_WIDTH // 2)),
                                                         plr_y + SCREEN_HEIGHT // 2 + 150),
                                                        (random.randint(int(plr_x - SCREEN_WIDTH // 2),
                                                                        int(plr_x + SCREEN_WIDTH // 2)),
                                                         plr_y - SCREEN_HEIGHT // 2 - 150)])
                        self.enemy_list.append(enemy)
                    self.enemy_n += 5
                    self.strong_enemy_lvl += 1
                    self.enemy_lvl += 1
                if self.enemy_wave_cnt % 10 == 0:
                    self.slice_n += 2
                self.spawn_timer = 5
                for _ in range(self.enemy_n):
                    enemy = WeakEnemy(self.enemy_lvl)
                    enemy.position = random.choice([(plr_x + SCREEN_WIDTH // 2 + 150,
                                                     random.randint(int(plr_y - SCREEN_HEIGHT // 2),
                                                                    int(plr_y + SCREEN_HEIGHT // 2))),
                                                    (plr_x - SCREEN_WIDTH // 2 - 150,
                                                     random.randint(int(plr_y - SCREEN_HEIGHT // 2),
                                                                    int(plr_y + SCREEN_HEIGHT // 2))),
                                                    (random.randint(int(plr_x - SCREEN_WIDTH // 2),
                                                                    int(plr_x + SCREEN_WIDTH // 2)),
                                                     plr_y + SCREEN_HEIGHT // 2 + 150),
                                                    (random.randint(int(plr_x - SCREEN_WIDTH // 2),
                                                                    int(plr_x + SCREEN_WIDTH // 2)),
                                                     plr_y - SCREEN_HEIGHT // 2 - 150)])
                    self.enemy_list.append(enemy)
            else:
                self.spawn_timer -= delta_time

            if self.wave_timer <= 0:
                if 'wave' in self.player.weapon_list:
                    self.wave_list.append(Wave(plr_x, plr_y, self.player.weapon_list['wave']))
                self.wave_timer = 1
            else:
                self.wave_timer -= delta_time

            for wave in self.wave_list:
                wave.in_use()
                if wave.used:
                    wave.remove_from_sprite_lists()

            for enemy in self.enemy_list:
                if enemy.center_x > plr_x:
                    enemy.change_x = -enemy.speed * abs(math.sin(
                        arcade.math.get_angle_radians(enemy.center_x, enemy.center_y, plr_x, plr_y)))
                elif enemy.center_x < plr_x:
                    enemy.change_x = enemy.speed * abs(math.sin(
                        arcade.math.get_angle_radians(enemy.center_x, enemy.center_y, plr_x, plr_y)))
                if enemy.center_y > plr_y:
                    enemy.change_y = -enemy.speed * abs(math.cos(
                        arcade.math.get_angle_radians(enemy.center_x, enemy.center_y, plr_x, plr_y)))
                elif enemy.center_y < plr_y:
                    enemy.change_y = enemy.speed * abs(math.cos(
                        arcade.math.get_angle_radians(enemy.center_x, enemy.center_y, plr_x, plr_y)))

            for enemy in self.enemy_list:
                if enemy.health <= 0:
                    if self.bullet_n > 0:
                        self.nearest_enemy_n -= 1
                    if self.nearest_enemy_n < 0:
                        self.nearest_enemy_n = 0
                    self.player.exp += 50
                    self.on_death_effects.append(Emitter(
                        center_xy=(enemy.center_x, enemy.center_y),
                        emit_controller=EmitBurst(12),
                        particle_factory=lambda e: FadeParticle(
                            filename_or_texture=SMOKE_TEX,
                            change_xy=arcade.math.rand_in_circle((0.0, 0.0), 0.6),
                            lifetime=random.uniform(1.5, 2.5),
                            start_alpha=200, end_alpha=0,
                            scale=random.uniform(0.6, 0.9),
                            mutation_callback=smoke_mutator,
                        ),
                    ))
                    enemy.remove_from_sprite_lists()

            for enemy in self.enemy_list:
                enemy.update(delta_time)

            if self.is_damaged_timer > 0 and self.player.is_damaged:
                self.player.color = (180, 0, 0)
                self.is_damaged_timer -= delta_time
            else:
                self.player.color = self.player.normal_color
                self.player.is_damaged = False
                self.is_damaged_timer = 0.5

    def on_key_press(self, key, modifiers):
        if key == arcade.key.W:
            self.player.change_y = self.player.speed
            self.player.is_walking = True
        elif key == arcade.key.S:
            self.player.change_y = -self.player.speed
            self.player.is_walking = True
        elif key == arcade.key.A:
            self.player.change_x = -self.player.speed
            self.player.is_walking = True
        elif key == arcade.key.D:
            self.player.change_x = self.player.speed
            self.player.is_walking = True
        if key == arcade.key.ESCAPE:
            continue_button = UIFlatButton(text="Продолжить", width=200, height=50, color=arcade.color.BLUE)
            continue_button.center_x = self.player.center_x
            continue_button.center_y = self.player.center_y
            continue_button.on_click = lambda event: self.unpause()
            self.game_box_layout.add(continue_button)
            mainmenu_button = UIFlatButton(text="Выйти в главное меню", width=200, height=50, color=arcade.color.BLUE)
            mainmenu_button.center_x = self.player.center_x
            mainmenu_button.center_y = self.player.center_y
            mainmenu_button.on_click = lambda event: self.back_to_menu()
            self.game_manager.enable()
            self.game_box_layout.add(mainmenu_button)
            self.paused = True
        if self.paused and key == arcade.key.ENTER:
            self.window.close()
        elif self.paused and key == arcade.key.SPACE:
            self.pause_text = ''
            self.space_text = ''
            self.paused = False

    def on_key_release(self, key, modifiers):
        if key == arcade.key.W or key == arcade.key.S:
            self.player.change_y = 0
            self.player.is_walking = False
        elif key == arcade.key.A or key == arcade.key.D:
            self.player.change_x = 0
            self.player.is_walking = False


def main():
    game = arcade.Window(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
    game.set_fullscreen(True)
    game.show_view(MainMenuView(MyGameView()))
    arcade.run()


if __name__ == "__main__":
    main()
