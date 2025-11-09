from PIL import Image, ImageDraw
import os

# Criar pasta images se não existir
if not os.path.exists('images'):
    os.makedirs('images')

# Função auxiliar para criar imagens
def create_image(width, height, filename):
    img = Image.new('RGBA', (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    return img, draw

# Hero idle frames
for i in range(2):
    img, draw = create_image(32, 32, f'hero_idle_{i}')
    # Corpo (azul diferente)
    draw.rectangle([8, 8, 24, 28], fill=(40, 120, 180))
    # Cabeça
    draw.ellipse([10, 4, 22, 14], fill=(40, 120, 180))
    # Olhos
    eye_y = 8 if i == 0 else 9
    draw.ellipse([13, eye_y, 15, eye_y+2], fill=(255, 255, 255))
    draw.ellipse([17, eye_y, 19, eye_y+2], fill=(255, 255, 255))
    # Pupilas
    draw.ellipse([13, eye_y+1, 14, eye_y+2], fill=(20, 20, 20))
    draw.ellipse([18, eye_y+1, 19, eye_y+2], fill=(20, 20, 20))
    # Braços (variam)
    arm_offset = 0 if i == 0 else 2
    draw.rectangle([6, 12+arm_offset, 8, 20], fill=(40, 120, 180))
    draw.rectangle([24, 12+arm_offset, 26, 20], fill=(40, 120, 180))
    # Detalhes
    draw.rectangle([11, 14, 21, 16], fill=(60, 150, 200))
    img.save(f'images/hero_idle_{i}.png')

# Hero walk frames
for i in range(3):
    img, draw = create_image(32, 32, f'hero_walk_{i}')
    # Corpo
    draw.rectangle([8, 8, 24, 28], fill=(50, 100, 200))
    # Cabeça
    draw.ellipse([10, 4, 22, 14], fill=(50, 100, 200))
    # Olhos
    draw.ellipse([13, 8, 15, 10], fill=(255, 255, 255))
    draw.ellipse([17, 8, 19, 10], fill=(255, 255, 255))
    
    # Braços em movimento
    if i == 0:
        draw.rectangle([6, 10, 8, 18], fill=(50, 100, 200))
        draw.rectangle([24, 14, 26, 22], fill=(50, 100, 200))
    elif i == 1:
        draw.rectangle([6, 12, 8, 20], fill=(50, 100, 200))
        draw.rectangle([24, 12, 26, 20], fill=(50, 100, 200))
    else:
        draw.rectangle([6, 14, 8, 22], fill=(50, 100, 200))
        draw.rectangle([24, 10, 26, 18], fill=(50, 100, 200))
    
    # Pernas em movimento
    leg_positions = [(10, 28, 14, 32), (18, 26, 22, 32)] if i % 2 == 0 else [(10, 26, 14, 32), (18, 28, 22, 32)]
    for leg in leg_positions:
        draw.rectangle(leg, fill=(50, 100, 200))
    
    img.save(f'images/hero_walk_{i}.png')

# Enemy fly frames
for i in range(3):
    img, draw = create_image(24, 24, f'enemy_fly_{i}')
    # Corpo
    draw.ellipse([6, 8, 18, 20], fill=(220, 50, 50))
    # Olhos malvados
    draw.ellipse([8, 11, 11, 14], fill=(255, 255, 0))
    draw.ellipse([13, 11, 16, 14], fill=(255, 255, 0))
    draw.ellipse([9, 12, 10, 13], fill=(0, 0, 0))
    draw.ellipse([14, 12, 15, 13], fill=(0, 0, 0))
    
    # Asas (animadas)
    wing_height = [2, 6, 4][i]
    # Asa esquerda
    draw.polygon([(2, 12), (6, 8+wing_height), (6, 16-wing_height)], fill=(180, 40, 40))
    # Asa direita
    draw.polygon([(22, 12), (18, 8+wing_height), (18, 16-wing_height)], fill=(180, 40, 40))
    
    img.save(f'images/enemy_fly_{i}.png')

# Platform
img, draw = create_image(64, 16, 'platform')
draw.rectangle([0, 0, 64, 16], fill=(101, 67, 33))
draw.rectangle([0, 0, 64, 4], fill=(120, 80, 40))
# Textura
for x in range(0, 64, 8):
    draw.line([(x, 0), (x, 16)], fill=(90, 60, 30), width=1)
img.save('images/platform.png')

# Coin
img, draw = create_image(16, 16, 'coin')
draw.ellipse([2, 2, 14, 14], fill=(255, 215, 0))
draw.ellipse([4, 4, 12, 12], fill=(255, 235, 50))
draw.ellipse([6, 6, 10, 10], fill=(255, 215, 0))
img.save('images/coin.png')

# Background
img, draw = create_image(800, 600, 'background')
# Gradiente de azul
for y in range(600):
    color_value = int(135 + (y / 600) * 70)
    draw.line([(0, y), (800, y)], fill=(color_value, 206, 235))
# Nuvens simples
for cloud_x in [100, 300, 500, 650]:
    cloud_y = (cloud_x * 37) % 200 + 50
    draw.ellipse([cloud_x, cloud_y, cloud_x+60, cloud_y+30], fill=(255, 255, 255, 200))
    draw.ellipse([cloud_x+20, cloud_y-10, cloud_x+70, cloud_y+20], fill=(255, 255, 255, 200))
img.save('images/background.png')

print("✓ Todas as imagens foram criadas na pasta 'images/'!")
print("✓ Execute o jogo com: pgzrun game.py")