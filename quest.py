import pgzrun
import random
import time

GRID_WIDTH = 16
GRID_HEIGHT = 12
GRID_SIZE = 50
GUARD_MOVE_INTERVAL = 0.5
GHOST_MOVE_INTERVAL = 1.0
PLAYER_MOVE_INTERVAL = 0.1
BACKGROUND_SEED = 123456
WIDTH = GRID_WIDTH * GRID_SIZE
HEIGHT = GRID_HEIGHT * GRID_SIZE

# GAME STATES
MENU = 0
PLAYING = 1
GAME_OVER = 2
VICTORY = 3

game_state = MENU
current_level = 0
start_time = 0
elapsed_time = 0

# POWERUP TIMERS & STATE
invisible_timer = 0
spikes_active = False
spike_timer = 0

LEVEL_NAMES = [
    "Level 1: Intro",
    "Training: Crates & Spikes",
    "Level 2: The Spike Pit",
    "Training: Teleporters & Locks",
    "Level 3: The Vault",
    "Training: Pickaxe & Watchdogs",
    "Level 4: The Menagerie",
    "Training: Slippery Darkness",
    "Level 5: The Final Escape"
]

TUTORIAL_MESSAGES = {
    0: "Get the Keys (K) and reach the Door (D). Watch out for Guards (G)!",
    1: "Push Crates (Brown) onto Spikes (Red) to safely cross over them!",
    3: "Use Teleporters (Purple) to warp. Match colored Keys to Doors.\nInvisibility (Pink) hides you from enemies temporarily.",
    5: "Pickaxe (X) breaks ONE wall. Observe the new enemies below safely:\nSleeping Dogs (d) wake if you get close. Patrols (Orange) pace back and forth.",
    7: "Ice Floors (Blue) make you slide uncontrollably!\nIt's dark here, your vision is limited."
}

# LEVEL MAPS
# P: Player, K: Key, D: Exit, G: Guard, W: Wall, C: Crate, T: Teleporter, S: Spike
# R/B: Red/Blue Key, r/b: Red/Blue Door, I: Invisibility, X: Pickaxe
# p: Patrolling Guard, g: Ghost, d: Sleeping Dog, F: Ice Floor
MAPS = [
    # 0: Level 1: Introduction (Original)
    ["WWWWWWWWWWWWWWWW",
     "W              W",
     "W              W",
     "W  W  KG       W",
     "W  WWWWWWWWWW  W",
     "W              W",
     "W      P       W",
     "W  WWWWWWWWWW  W",
     "W      GK   W  W",
     "W              W",
     "W              D",
     "WWWWWWWWWWWWWWWW"],

    # 1: Training 1: Crates & Spikes
    ["WWWWWWWWWWWWWWWW",
     "W P          K W",
     "W WWWWWWWWWWWW W",
     "W C SSS        W",
     "W WWWWWWWWWWWW W",
     "W              W",
     "W WWWWWWWWWWWW W",
     "W        SSS C W",
     "W WWWWWWWWWWWW W",
     "W D            W",
     "W              W",
     "WWWWWWWWWWWWWWWW"],

    # 2: Level 2: Crates & Spikes
    ["WWWWWWWWWWWWWWWW",
     "W P C SSS      W",
     "W WWWWWWWWWW W W",
     "W K W   G  W W W",
     "W W W W WW W W W",
     "W W C W W  C W W",
     "W W S W WWWW W W",
     "W W S W  G   W W",
     "W WWWWWWWWWW W W",
     "W K SSS C    K W",
     "W              D",
     "WWWWWWWWWWWWWWWW"],

    # 3: Training 2: Teleporters, Colors, Invisibility
    ["WWWWWWWWWWWWWWWW",
     "W P    W R     W",
     "W      W WWWW  W",
     "W T    W r     W",
     "WWWWWWWW W  b  W",
     "W        W  W  W",
     "W T      W  W  W",
     "WWWWWWWW I  W  W",
     "W        B  K  W",
     "W D            W",
     "W              W",
     "WWWWWWWWWWWWWWWW"],

    # 4: Level 3: Teleporters, Colored Keys & Invisibility
    ["WWWWWWWWWWWWWWWW",
     "W P   W R W   KW",
     "WWWWW W W W WWWW",
     "WT    W r W b TW",
     "W WWWWWWWWWWWW W",
     "W G   S S S  G W",
     "W WWWWWWWWWWWW W",
     "W W K W I    B W",
     "W W W W WWWWWW W",
     "W   G          W",
     "WWWWWWWWWWWWWW D",
     "WWWWWWWWWWWWWWWW"],

    # 5: Training 3: Pickaxe & New Enemies
    ["WWWWWWWWWWWWWWWW",
     "W P    W   K   W",
     "W      W       W",
     "W      W       W",
     "W  X   WWWWWWWWW",
     "W              W",
     "W WWWWWWWWWW W W",
     "W p        W d W",
     "W WWWWWWWWWW W W",
     "W              W",
     "W D            W",
     "WWWWWWWWWWWWWWWW"],

    # 6: Level 4: Ghosts, Dogs, Pickaxe & Patrols
    ["WWWWWWWWWWWWWWWW",
     "W P   W d      W",
     "W WWW W WWWWWW W",
     "W WgW W W K  W W",
     "W W W X W    W W",
     "W W WWWWW WWWW W",
     "W W p          W",
     "W WWWWWWWWWWWW W",
     "W d          g W",
     "W  WWWWWWWWWWW W",
     "W K            D",
     "WWWWWWWWWWWWWWWW"],

    # 7: Training 4: Ice Floors & Darkness
    ["WWWWWWWWWWWWWWWW",
     "W P          K W",
     "W WWWWWWWWWWWW W",
     "W FFFFFFFFFFFF W",
     "W W          W W",
     "W W          W W",
     "W W          W W",
     "W FFFFFFFFFFFF W",
     "W WWWWWWWWWWWW W",
     "W              W",
     "W            D W",
     "WWWWWWWWWWWWWWWW"],

    # 8: Level 5: Ice Floors & Darkness (The Final Challenge)
    ["WWWWWWWWWWWWWWWW",
     "W P FFFFFFFFFK W",
     "W W FWWWWWWWWF W",
     "W W FWT      F W",
     "W W FWWWWWWW W W",
     "W C  G     W W W",
     "W WWWWWWWW W W W",
     "W p      W W S W",
     "W WWWWWW W W S W",
     "W K  T   W   S W",
     "W WWWWWWWWWWWW D",
     "WWWWWWWWWWWWWWWW"]
]

current_grid = []
inventory = {}
enemies = []

# Helper class for custom enemies that don't have images


class Entity:
    def __init__(self, grid_x, grid_y, entity_type):
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.x = grid_x * GRID_SIZE
        self.y = grid_y * GRID_SIZE
        self.type = entity_type
        self.awake = False
        self.dx = 1
        self.dy = 0


def screen_coords(x, y):
    return (x * GRID_SIZE, y * GRID_SIZE)


def grid_coords(actor):
    return (round(actor.x / GRID_SIZE), round(actor.y / GRID_SIZE))


def setup_game():
    global game_state, current_grid, inventory, enemies, keys_to_collect, player, start_time

    if current_level == 0 and game_state != PLAYING:
        start_time = time.time()

    game_state = PLAYING
    player = Actor("player", anchor=("left", "top"))
    keys_to_collect = []
    enemies = []
    inventory = {'red_key': 0, 'blue_key': 0, 'pickaxe': 0}
    global invisible_timer
    invisible_timer = 0

    # Parse the map into a mutable 2D list
    current_grid = [list(row) for row in MAPS[current_level]]

    for y in range(GRID_HEIGHT):
        for x in range(GRID_WIDTH):
            square = current_grid[y][x]
            if square == "P":
                player.pos = screen_coords(x, y)
                current_grid[y][x] = " "  # Clear it so we can walk there
            elif square == "K":
                key = Actor("key", anchor=("left", "top"),
                            pos=screen_coords(x, y))
                keys_to_collect.append(key)
                current_grid[y][x] = " "
            elif square == "G":
                enemies.append({"actor": Actor("guard", anchor=(
                    "left", "top"), pos=screen_coords(x, y)), "type": "normal"})
                current_grid[y][x] = " "
            elif square in ["g", "p", "d"]:
                enemies.append(Entity(x, y, square))
                current_grid[y][x] = " "


def draw_background():
    random.seed(BACKGROUND_SEED)
    for y in range(GRID_HEIGHT):
        for x in range(GRID_WIDTH):
            if x % 2 == y % 2:
                screen.blit("floor1", screen_coords(x, y))
            else:
                screen.blit("floor2", screen_coords(x, y))
            n = random.randint(0, 99)
            if n < 5:
                screen.blit("crack1", screen_coords(x, y))
            elif n < 10:
                screen.blit("crack2", screen_coords(x, y))


def draw_scenery():
    for y in range(GRID_HEIGHT):
        for x in range(GRID_WIDTH):
            square = current_grid[y][x]
            sx, sy = screen_coords(x, y)

            if square == "W":
                screen.blit("wall", (sx, sy))
            elif square == "D":
                screen.blit("door", (sx, sy))
            elif square == "C":
                screen.draw.filled_rect(
                    Rect(sx + 5, sy + 5, 40, 40), "saddlebrown")
            elif square == "S":
                color = "red" if spikes_active else "darkgray"
                screen.draw.filled_rect(Rect(sx + 10, sy + 10, 30, 30), color)
            elif square == "T":
                screen.draw.filled_circle((sx + 25, sy + 25), 20, "purple")
                screen.draw.circle((sx + 25, sy + 25), 20, "cyan")
            elif square == "F":
                screen.draw.filled_rect(Rect(sx, sy, 50, 50), "lightblue")
            elif square == "R":
                screen.draw.filled_circle((sx + 25, sy + 25), 10, "red")
            elif square == "B":
                screen.draw.filled_circle((sx + 25, sy + 25), 10, "blue")
            elif square == "r":
                screen.draw.filled_rect(Rect(sx, sy, 50, 50), "darkred")
            elif square == "b":
                screen.draw.filled_rect(Rect(sx, sy, 50, 50), "darkblue")
            elif square == "I":
                screen.draw.filled_circle((sx + 25, sy + 25), 15, "magenta")
            elif square == "X":
                screen.draw.line((sx + 10, sy + 10),
                                 (sx + 40, sy + 40), "lightgray")
                screen.draw.line((sx + 40, sy + 10),
                                 (sx + 10, sy + 40), "lightgray")


def draw_actors():
    player.draw()
    for key in keys_to_collect:
        key.draw()

    for enemy in enemies:
        if type(enemy) is dict:
            enemy["actor"].draw()
        else:
            sx, sy = enemy.x, enemy.y
            if enemy.type == "g":  # Ghost
                screen.draw.filled_rect(
                    Rect(sx + 10, sy + 10, 30, 30), "white")
            elif enemy.type == "p":  # Patrol
                screen.draw.filled_rect(
                    Rect(sx + 10, sy + 10, 30, 30), "orange")
            elif enemy.type == "d":  # Dog
                color = "red" if enemy.awake else "sienna"
                screen.draw.filled_rect(Rect(sx + 10, sy + 20, 30, 20), color)


def draw_darkness():
    # Only maps 7 and 8 are dark
    if current_level not in [7, 8]:
        return
    px, py = player.pos
    # Draw 4 black rectangles surrounding the player to create a "spotlight"
    screen.draw.filled_rect(Rect(0, 0, WIDTH, py - 50), "black")
    screen.draw.filled_rect(Rect(0, py + 100, WIDTH, HEIGHT), "black")
    screen.draw.filled_rect(Rect(0, py - 50, px - 50, 150), "black")
    screen.draw.filled_rect(Rect(px + 100, py - 50, WIDTH, 150), "black")


def draw_hud():
    screen.draw.text(LEVEL_NAMES[current_level], topright=(
        WIDTH - 10, 10), fontsize=30, color="white", owidth=1)
    screen.draw.text(f"Keys: {len(keys_to_collect)}", topleft=(
        10, 10), fontsize=30, color="yellow", owidth=1)
    screen.draw.text(f"Time: {int(elapsed_time)}s", midtop=(
        WIDTH / 2, 10), fontsize=30, color="white", owidth=1)

    # Inventory icons
    y_offset = 40
    if inventory['red_key'] > 0:
        screen.draw.filled_circle((20, y_offset + 10), 8, "red")
        y_offset += 25
    if inventory['blue_key'] > 0:
        screen.draw.filled_circle((20, y_offset + 10), 8, "blue")
        y_offset += 25
    if inventory['pickaxe'] > 0:
        screen.draw.text("Pickaxe!", topleft=(10, y_offset),
                         fontsize=20, color="lightgray")
        y_offset += 25
    if invisible_timer > 0:
        screen.draw.text(f"Invisible: {int(invisible_timer)}", topleft=(
            10, y_offset), fontsize=20, color="magenta")


def draw():
    screen.clear()

    if game_state == MENU:
        screen.draw.text("DUNGEON ESCAPE", center=(
            WIDTH / 2, HEIGHT / 3), fontsize=70, color="gold", owidth=1)
        screen.draw.text("Press SPACE to Start", center=(
            WIDTH / 2, HEIGHT / 2), fontsize=40, color="white", owidth=1)
    elif game_state in [PLAYING, GAME_OVER, VICTORY]:
        draw_background()
        draw_scenery()
        draw_actors()
        draw_darkness()
        draw_hud()

        # Draw tutorial messages over a black cinematic box
        if game_state == PLAYING and current_level in TUTORIAL_MESSAGES:
            lines = TUTORIAL_MESSAGES[current_level].split('\n')
            y_pos = HEIGHT - 70
            box_height = len(lines) * 30 + 10
            screen.draw.filled_rect(
                Rect(0, y_pos - 5, WIDTH, box_height), "black")
            for line in lines:
                screen.draw.text(line, midtop=(WIDTH / 2, y_pos),
                                 fontsize=28, color="lightgreen", owidth=1)
                y_pos += 30

        if game_state == GAME_OVER:
            screen.draw.text("GAME OVER", center=(
                WIDTH / 2, HEIGHT / 2), fontsize=80, color="red", owidth=2)
            screen.draw.text("Press SPACE to restart level", center=(
                WIDTH / 2, HEIGHT / 2 + 60), fontsize=40, color="cyan", owidth=1)
        elif game_state == VICTORY:
            screen.draw.text("YOU ESCAPED!", center=(
                WIDTH / 2, HEIGHT / 2 - 40), fontsize=80, color="green", owidth=2)
            screen.draw.text(f"Final Time: {int(elapsed_time)} seconds", center=(
                WIDTH / 2, HEIGHT / 2 + 40), fontsize=50, color="gold", owidth=1)
            screen.draw.text("Press SPACE to play again", center=(
                WIDTH / 2, HEIGHT / 2 + 100), fontsize=30, color="cyan", owidth=1)


def update(dt):
    global elapsed_time, invisible_timer, spike_timer, spikes_active, game_state

    if game_state == PLAYING:
        elapsed_time = time.time() - start_time

        if invisible_timer > 0:
            invisible_timer -= dt

        spike_timer += dt
        if spike_timer > 2.0:
            spike_timer = 0
            spikes_active = not spikes_active

        # Check spike death
        px, py = grid_coords(player)
        if spikes_active and current_grid[py][px] == "S":
            game_state = GAME_OVER


def on_key_up(key):
    global game_state, current_level, start_time
    if key == keys.SPACE:
        if game_state == MENU:
            current_level = 0
            setup_game()
        elif game_state == GAME_OVER:
            setup_game()  # Restart current level
        elif game_state == VICTORY:
            current_level = 0
            game_state = MENU


def on_key_down(key):
    if game_state == PLAYING:
        if key == keys.LEFT:
            move_player(-1, 0)
        elif key == keys.UP:
            move_player(0, -1)
        elif key == keys.RIGHT:
            move_player(1, 0)
        elif key == keys.DOWN:
            move_player(0, 1)


def check_game_over_collision():
    global game_state
    px, py = grid_coords(player)
    for enemy in enemies:
        if type(enemy) is dict:
            ex, ey = grid_coords(enemy["actor"])
        else:
            ex, ey = enemy.grid_x, enemy.grid_y

        if px == ex and py == ey:
            game_state = GAME_OVER


def move_player(dx, dy):
    global game_state, current_level, invisible_timer

    x, y = grid_coords(player)
    nx, ny = x + dx, y + dy

    if nx < 0 or nx >= GRID_WIDTH or ny < 0 or ny >= GRID_HEIGHT:
        return

    target = current_grid[ny][nx]

    # Handle Ice Floor (slide instantly to end of ice)
    if target == "F":
        while current_grid[ny][nx] == "F":
            if nx + dx < 0 or nx + dx >= GRID_WIDTH or ny + dy < 0 or ny + dy >= GRID_HEIGHT:
                break
            if current_grid[ny + dy][nx + dx] in ["W", "D", "C", "r", "b"]:
                break
            nx += dx
            ny += dy
        target = current_grid[ny][nx]

    # Handle Wall & Pickaxe
    if target == "W":
        if inventory['pickaxe'] > 0 and nx > 0 and nx < GRID_WIDTH-1 and ny > 0 and ny < GRID_HEIGHT-1:
            inventory['pickaxe'] -= 1
            current_grid[ny][nx] = " "
        else:
            return

    # Handle Colored Doors
    elif target == "r":
        if inventory['red_key'] > 0:
            inventory['red_key'] -= 1
            current_grid[ny][nx] = " "
        else:
            return
    elif target == "b":
        if inventory['blue_key'] > 0:
            inventory['blue_key'] -= 1
            current_grid[ny][nx] = " "
        else:
            return

    # Handle Crates
    elif target == "C":
        nnx, nny = nx + dx, ny + dy
        if current_grid[nny][nnx] in [" ", "S", "F", "T"]:
            current_grid[nny][nnx] = "C"
            current_grid[ny][nx] = " "
        else:
            return

    # Handle Exit Door
    elif target == "D":
        if len(keys_to_collect) == 0:
            if current_level < len(MAPS) - 1:
                current_level += 1
                setup_game()
            else:
                game_state = VICTORY
            return
        else:
            return

    # Collectibles
    if target == "R":
        inventory['red_key'] += 1
        current_grid[ny][nx] = " "
    elif target == "B":
        inventory['blue_key'] += 1
        current_grid[ny][nx] = " "
    elif target == "X":
        inventory['pickaxe'] += 1
        current_grid[ny][nx] = " "
    elif target == "I":
        invisible_timer = 5.0
        current_grid[ny][nx] = " "

    for key in keys_to_collect:
        key_x, key_y = grid_coords(key)
        if nx == key_x and ny == key_y:
            keys_to_collect.remove(key)
            break

    # Handle Teleporters
    if target == "T":
        for ty in range(GRID_HEIGHT):
            for tx in range(GRID_WIDTH):
                if current_grid[ty][tx] == "T" and (tx != nx or ty != ny):
                    nx, ny = tx, ty
                    break

    animate(player, pos=screen_coords(nx, ny), duration=PLAYER_MOVE_INTERVAL)
    clock.schedule_unique(check_game_over_collision, PLAYER_MOVE_INTERVAL)


def move_enemy(enemy):
    if game_state != PLAYING:
        return

    px, py = grid_coords(player)

    if type(enemy) is dict:
        ex, ey = grid_coords(enemy["actor"])
        if invisible_timer <= 0:
            if px > ex and current_grid[ey][ex + 1] not in ["W", "C", "r", "b"]:
                ex += 1
            elif px < ex and current_grid[ey][ex - 1] not in ["W", "C", "r", "b"]:
                ex -= 1
            elif py > ey and current_grid[ey + 1][ex] not in ["W", "C", "r", "b"]:
                ey += 1
            elif py < ey and current_grid[ey - 1][ex] not in ["W", "C", "r", "b"]:
                ey -= 1
        animate(enemy["actor"], pos=screen_coords(
            ex, ey), duration=GUARD_MOVE_INTERVAL)

    else:
        obj = enemy
        ex, ey = obj.grid_x, obj.grid_y

        if obj.type == "p":  # Patrol
            nx, ny = ex + obj.dx, ey + obj.dy
            if current_grid[ny][nx] in ["W", "C", "r", "b"]:
                obj.dx *= -1
                obj.dy *= -1
                nx, ny = ex + obj.dx, ey + obj.dy
            ex, ey = nx, ny

        elif obj.type == "g":  # Ghost (ignores walls)
            if invisible_timer <= 0:
                if px > ex:
                    ex += 1
                elif px < ex:
                    ex -= 1
                elif py > ey:
                    ey += 1
                elif py < ey:
                    ey -= 1

        elif obj.type == "d":  # Dog
            if not obj.awake:
                if abs(px - ex) <= 2 and abs(py - ey) <= 2:
                    obj.awake = True
            if obj.awake and invisible_timer <= 0:
                if px > ex and current_grid[ey][ex + 1] not in ["W", "C", "r", "b"]:
                    ex += 1
                elif px < ex and current_grid[ey][ex - 1] not in ["W", "C", "r", "b"]:
                    ex -= 1
                elif py > ey and current_grid[ey + 1][ex] not in ["W", "C", "r", "b"]:
                    ey += 1
                elif py < ey and current_grid[ey - 1][ex] not in ["W", "C", "r", "b"]:
                    ey -= 1

        obj.grid_x, obj.grid_y = ex, ey
        animate(obj, pos=screen_coords(ex, ey), duration=GUARD_MOVE_INTERVAL)

    check_game_over_collision()


def move_all_enemies():
    for enemy in enemies:
        move_enemy(enemy)


clock.schedule_interval(move_all_enemies, GUARD_MOVE_INTERVAL)
pgzrun.go()
