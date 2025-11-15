import pygame
import random

# Grid size
WIDTH, HEIGHT = 200, 200
CELL_SIZE = 4

# Colors
EMPTY = (0, 0, 0)
SAND = (194, 178, 128)
WATER = (64, 164, 223)
STONE = (100, 100, 100)
OIL = (160, 82, 45)
FIRE = (255, 80, 0)
SMOKE = (180, 180, 180)

# Materials
EMPTY_ID = 0
SAND_ID = 1
WATER_ID = 2
STONE_ID = 3
OIL_ID = 4
FIRE_ID = 5
SMOKE_ID = 6

# Initialize grid
grid = [[EMPTY_ID for _ in range(WIDTH)] for _ in range(HEIGHT)]
# Fire lifetime tracker
lifetimes = [[0 for _ in range(WIDTH)] for _ in range(HEIGHT)]

pygame.init()
screen = pygame.display.set_mode((WIDTH * CELL_SIZE, HEIGHT * CELL_SIZE))
clock = pygame.time.Clock()

# Hide system cursor
pygame.mouse.set_visible(False)

cursor_surfaces = {
    SAND_ID: pygame.Surface((CELL_SIZE*2, CELL_SIZE*2)),
    WATER_ID: pygame.Surface((CELL_SIZE*2, CELL_SIZE*2)),
    STONE_ID: pygame.Surface((CELL_SIZE*2, CELL_SIZE*2)),
    OIL_ID: pygame.Surface((CELL_SIZE*2, CELL_SIZE*2)),
    FIRE_ID: pygame.Surface((CELL_SIZE*2, CELL_SIZE*2)),
    SMOKE_ID: pygame.Surface((CELL_SIZE*2, CELL_SIZE*2)),
}
cursor_surfaces[SAND_ID].fill(SAND)
cursor_surfaces[WATER_ID].fill(WATER)
cursor_surfaces[STONE_ID].fill(STONE)
cursor_surfaces[OIL_ID].fill(OIL)
cursor_surfaces[FIRE_ID].fill(FIRE)
cursor_surfaces[SMOKE_ID].fill(SMOKE)

def update_grid():
    for y in range(HEIGHT - 2, -1, -1):
        for x in range(WIDTH):
            cell = grid[y][x]

            if cell == SAND_ID:
                below = grid[y+1][x]
                if below == EMPTY_ID:
                    grid[y+1][x], grid[y][x] = SAND_ID, EMPTY_ID
                elif below == WATER_ID:
                    grid[y+1][x], grid[y][x] = SAND_ID, WATER_ID
                else:
                    dx = random.choice([-1, 1])
                    if 0 <= x+dx < WIDTH and grid[y+1][x+dx] == EMPTY_ID:
                        grid[y+1][x+dx], grid[y][x] = SAND_ID, EMPTY_ID

            elif cell == WATER_ID:
                below = grid[y+1][x]
                if below == EMPTY_ID:
                    grid[y+1][x], grid[y][x] = WATER_ID, EMPTY_ID
                else:
                    dx = random.choice([-1, 1])
                    if 0 <= x+dx < WIDTH and grid[y][x+dx] == EMPTY_ID:
                        grid[y][x+dx], grid[y][x] = WATER_ID, EMPTY_ID

            elif cell == OIL_ID:
                below = grid[y+1][x]
                if below == EMPTY_ID:
                    grid[y+1][x], grid[y][x] = OIL_ID, EMPTY_ID
                elif below == WATER_ID:
                    grid[y+1][x], grid[y][x] = OIL_ID, WATER_ID
                else:
                    dx = random.choice([-1, 1])
                    if 0 <= x+dx < WIDTH and grid[y][x+dx] == EMPTY_ID:
                        grid[y][x+dx], grid[y][x] = OIL_ID, EMPTY_ID

            elif cell == FIRE_ID:
                lifetimes[y][x] += 1
                # Spread fire to neighbors
                for dx, dy in [(0,1),(1,0),(-1,0),(0,-1)]:
                    nx, ny = x+dx, y+dy
                    if 0 <= nx < WIDTH and 0 <= ny < HEIGHT:
                        if grid[ny][nx] == OIL_ID:
                            grid[ny][nx] = FIRE_ID
                # After some time, turn into smoke
                if lifetimes[y][x] > 20:
                    grid[y][x] = SMOKE_ID
                    lifetimes[y][x] = 0

            elif cell == SMOKE_ID:
                above = y-1
                if above >= 0 and grid[above][x] == EMPTY_ID:
                    grid[above][x], grid[y][x] = SMOKE_ID, EMPTY_ID
                else:
                    dx = random.choice([-1, 1])
                    if 0 <= x+dx < WIDTH and grid[y][x+dx] == EMPTY_ID:
                        grid[y][x+dx], grid[y][x] = SMOKE_ID, EMPTY_ID
                lifetimes[y][x] += 1
                if lifetimes[y][x] > 50:  # dissipate
                    grid[y][x] = EMPTY_ID
                    lifetimes[y][x] = 0

            # Stone does nothing

def draw_grid():
    for y in range(HEIGHT):
        for x in range(WIDTH):
            color = EMPTY
            if grid[y][x] == SAND_ID: color = SAND
            elif grid[y][x] == WATER_ID: color = WATER
            elif grid[y][x] == STONE_ID: color = STONE
            elif grid[y][x] == OIL_ID: color = OIL
            elif grid[y][x] == FIRE_ID: color = FIRE
            elif grid[y][x] == SMOKE_ID: color = SMOKE
            pygame.draw.rect(screen, color, (x*CELL_SIZE, y*CELL_SIZE, CELL_SIZE, CELL_SIZE))

def draw_cursor(material):
    mx, my = pygame.mouse.get_pos()
    cursor = cursor_surfaces[material]
    screen.blit(cursor, (mx, my))

running = True
material = SAND_ID
brush_size = 1

while running:
    screen.fill(EMPTY)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1: material = SAND_ID
            elif event.key == pygame.K_2: material = WATER_ID
            elif event.key == pygame.K_3: material = STONE_ID
            elif event.key == pygame.K_4: material = OIL_ID
            elif event.key == pygame.K_5: material = FIRE_ID
            elif event.key == pygame.K_6: material = SMOKE_ID
            elif event.key == pygame.K_RIGHTBRACKET: brush_size = min(10, brush_size+1)
            elif event.key == pygame.K_LEFTBRACKET: brush_size = max(1, brush_size-1)

    # Place particles with mouse
    if pygame.mouse.get_pressed()[0]:
        mx, my = pygame.mouse.get_pos()
        gx, gy = mx // CELL_SIZE, my // CELL_SIZE
        for dy in range(-brush_size, brush_size+1):
            for dx in range(-brush_size, brush_size+1):
                nx, ny = gx+dx, gy+dy
                if 0 <= nx < WIDTH and 0 <= ny < HEIGHT:
                    grid[ny][nx] = material

    update_grid()
    draw_grid()
    draw_cursor(material)
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
