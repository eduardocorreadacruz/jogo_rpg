import pygame
import sys
import random
import os  # Importe a biblioteca 'os'

pygame.init()

# --- NOVO BLOCO DE CÓDIGO PARA O ÍCONE ---
# 1. Obtenha o diretório onde o seu script está salvo
script_dir = os.path.dirname(__file__)
# 2. Monte o caminho completo para o ícone
# "madeleine_favicon.png" está em uma pasta "img" que está em "assets", que está uma pasta acima do script.
icon_path = os.path.join("../assets/img/favicon.png")

try:
    # 3. Carregue a imagem usando o caminho completo e seguro
    icon_surface = pygame.image.load(icon_path)
    pygame.display.set_icon(icon_surface)
except pygame.error as e:
    print(f"Não foi possível carregar o ícone do caminho: {icon_path}. Verifique se o arquivo existe. Erro: {e}")
# ----------------------------------------

WIDTH, HEIGHT = 900, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("RPG 2D - Mapa Aberto")
# -------------------------------------

WIDTH, HEIGHT = 900, 650
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("RPG 2D - Mapa Aberto")

clock = pygame.time.Clock()
FPS = 60

WHITE = (255, 255, 255)
GREEN = (50, 200, 50)
RED = (200, 50, 50)
BLUE = (50, 50, 200)

font = pygame.font.SysFont("arial", 28)
name_font = pygame.font.SysFont("arial", 24, bold=True)

# Carregamento de imagens (substitua pelos seus arquivos)
def load_image(path, size=(60, 60), color=(100, 100, 100)):
    try:
        img = pygame.image.load(path)
        return pygame.transform.scale(img, size)
    except Exception:
        surf = pygame.Surface(size, pygame.SRCALPHA)
        surf.fill(color)
        return surf

def load_sprite_sheet(path, frame_width, frame_height):
    sheet = pygame.image.load(path).convert_alpha()
    frames = []
    for row in range(4):  # 4 linhas (animação)
        row_frames = []
        for col in range(4):  # 4 colunas (direção)
            rect = pygame.Rect(col * frame_width, row * frame_height, frame_width, frame_height)
            frame = sheet.subsurface(rect)
            row_frames.append(frame)
        frames.append(row_frames)
    return frames  # frames[linha][coluna]

bg_img = load_image("bg_vilarejo.jpg", (WIDTH, HEIGHT), (80, 120, 80))
npc_img = pygame.image.load("../assets/img/hero.png")
enemy_img = pygame.image.load("../assets/img/hero.png")
sprite_frames = load_sprite_sheet("../assets/img/hero.png", 48, 48)
# Removido player_img

# Mapa e entidades
player = pygame.Rect(100, 100, 50, 60)
player_hp = 10
player_xp = 0

player_vel = 0.0
player_dir = [0, 0]
player_speed = 4

npcs = [
    {"rect": pygame.Rect(300, 200, 50, 60), "name": "Aldeão", "dialog": "Bem-vindo ao vilarejo!"},
    {"rect": pygame.Rect(700, 500, 50, 60), "name": "Mestre", "dialog": "Treine para ficar mais forte!"}
]
enemies = [
    {"rect": pygame.Rect(500, 350, 50, 60), "name": "Goblin", "hp": 8},
    {"rect": pygame.Rect(800, 150, 50, 60), "name": "Chefe Orc", "hp": 12}
]

show_dialog = False
dialog_text = ""
dialog_name = ""
battle_mode = False
battle_enemy = None

def draw_shadow(rect, size=(50, 20)):
    shadow = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (0, 0, 0, 80), shadow.get_rect())
    screen.blit(shadow, (rect.centerx - size[0]//2, rect.bottom - size[1]//2))

def draw_map(anim_frame, direction):
    screen.blit(bg_img, (0, 0))
    # Desenhar entidades em ordem de profundidade (y)
    entities = []
    for npc in npcs:
        entities.append((npc["rect"].bottom, "npc", npc))
    for enemy in enemies:
        if enemy["hp"] > 0:
            entities.append((enemy["rect"].bottom, "enemy", enemy))
    entities.append((player.bottom, "player", player))
    entities.sort()
    for _, typ, obj in entities:
        if typ == "npc":
            draw_shadow(obj["rect"])
            screen.blit(npc_img, obj["rect"].topleft)
        elif typ == "enemy":
            draw_shadow(obj["rect"])
            screen.blit(enemy_img, obj["rect"].topleft)
        elif typ == "player":
            draw_shadow(obj)
            # Desenha apenas o frame correto do sprite sheet
            screen.blit(sprite_frames[anim_frame][direction], obj.topleft)
    hp_txt = name_font.render(f"HP: {player_hp}  XP: {player_xp}", True, (255, 255, 180))
    screen.blit(hp_txt, (WIDTH - 320, 30))

def draw_dialog(name, text):
    dialog_rect = pygame.Rect(30, 420, 840, 200)
    pygame.draw.rect(screen, (30, 30, 60, 210), dialog_rect, border_radius=20)
    pygame.draw.rect(screen, (200, 200, 255), dialog_rect, 4, border_radius=20)
    name_render = name_font.render(name, True, (255, 200, 200))
    screen.blit(name_render, (50, 430))
    draw_text_multiline(text, font, (255, 255, 255), screen, 50, 470, 780)

def draw_text_multiline(text, font, color, surface, x, y, max_width):
    words = text.split(' ')
    lines = []
    line = ""
    for word in words:
        test_line = line + word + " "
        if font.size(test_line)[0] < max_width:
            line = test_line
        else:
            lines.append(line)
            line = word + " "
    lines.append(line)
    for i, l in enumerate(lines):
        txt_surf = font.render(l.strip(), True, color)
        surface.blit(txt_surf, (x, y + i*32))

def draw_battle(enemy):
    screen.fill((60, 30, 30))
    txt = font.render(f"Batalha contra {enemy['name']}!", True, WHITE)
    screen.blit(txt, (WIDTH//2 - txt.get_width()//2, 100))
    player_txt = font.render(f"Seu HP: {player_hp}", True, GREEN)
    enemy_txt = font.render(f"Inimigo HP: {enemy['hp']}", True, RED)
    screen.blit(player_txt, (200, 300))
    screen.blit(enemy_txt, (500, 300))
    instr = font.render("Espaço para atacar, Esc para fugir", True, WHITE)
    screen.blit(instr, (WIDTH//2 - instr.get_width()//2, 500))

def battle_loop(enemy):
    global player_hp, player_xp, battle_mode, show_dialog
    while battle_mode:
        draw_battle(enemy)
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    dmg = random.randint(2, 4)
                    enemy["hp"] -= dmg
                    player_hp -= random.randint(1, 3)
                    if enemy["hp"] <= 0:
                        player_xp += 5
                        battle_mode = False
                        show_dialog = True
                        dialog_name = "Vitória"
                        dialog_text = f"Você derrotou {enemy['name']}!"
                    if player_hp <= 0:
                        battle_mode = False
                        show_dialog = True
                        dialog_name = "Derrota"
                        dialog_text = "Você foi derrotado!"
                if event.key == pygame.K_ESCAPE:
                    battle_mode = False
                    show_dialog = True
                    dialog_name = "Fuga"
                    dialog_text = "Você fugiu da batalha!"

def main_loop():
    global show_dialog, dialog_text, dialog_name, battle_mode, battle_enemy, player_hp
    anim_frame = 0
    direction = 0
    frame_timer = 0
    while True:
        dt = clock.tick(FPS) / 1000.0
        keys = pygame.key.get_pressed()
        move_x = (keys[pygame.K_d] - keys[pygame.K_a]) * player_speed
        move_y = (keys[pygame.K_s] - keys[pygame.K_w]) * player_speed

        if not battle_mode:
            # Movimento fluido
            player.x += int(move_x)
            player.y += int(move_y)
            player.x = max(0, min(WIDTH - player.width, player.x))
            player.y = max(0, min(HEIGHT - player.height, player.y))

            # Atualiza direção e quadro da animação
            if move_x > 0:
                direction = 3
            elif move_x < 0:
                direction = 1
            if move_y > 0:
                direction = 0
            elif move_y < 0:
                direction = 2

            # Só anima se estiver se movendo
            if move_x != 0 or move_y != 0:
                frame_timer += 1
                if frame_timer >= 8:
                    anim_frame = (anim_frame + 1) % 4
                    frame_timer = 0
            else:
                anim_frame = 0  # Parado, mostra frame inicial

            draw_map(anim_frame, direction)
            if show_dialog:
                draw_dialog(dialog_name, dialog_text)
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if not battle_mode and show_dialog:
                if event.type == pygame.KEYDOWN:
                    show_dialog = False
            if not battle_mode and not show_dialog:
                # Interação com NPC
                for npc in npcs:
                    if player.colliderect(npc["rect"]):
                        show_dialog = True
                        dialog_name = npc["name"]
                        dialog_text = npc["dialog"]
                # Interação com inimigo
                for enemy in enemies:
                    if player.colliderect(enemy["rect"]) and enemy["hp"] > 0:
                        battle_mode = True
                        battle_enemy = enemy
                        battle_loop(enemy)
                        if player_hp <= 0:
                            player_hp = 10
                            player.x, player.y = 100, 100

main_loop()