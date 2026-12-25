import pygame, threading, collections, time, math
import board, adafruit_dht

# --- Config ---
WIDTH, HEIGHT = 800, 480
FPS = 30
MAX_HISTORY = 120  # 4 min at 2s intervals

# --- Sensor thread ---
dht = adafruit_dht.DHT22(board.D4)
history = collections.deque(maxlen=MAX_HISTORY)
lock = threading.Lock()
latest = {'temp': 0.0, 'hum': 0.0}

def sensor_loop():
    while True:
        try:
            t = dht.temperature * 9/5 + 32  # °F
            h = dht.humidity
        except RuntimeError:
            time.sleep(2)
            continue
        with lock:
            latest['temp'], latest['hum'] = t, h
            history.append((t, h))
        time.sleep(2)

threading.Thread(target=sensor_loop, daemon=True).start()

# --- PyGame setup ---
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.DOUBLEBUF)
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 36)
small_font = pygame.font.SysFont("Arial", 20)

def draw_gauge(screen, cx, cy, radius, percent, color, label):
    """270° arc gauge with center text."""
    pygame.gfxdraw.arc(screen, cx, cy, radius, -225, 45, (40, 40, 40))
    fill = int(percent * 270 / 100)
    pygame.gfxdraw.arc(screen, cx, cy, radius, -225, fill - 225, color)
    txt = font.render(f"{label}", True, (255,255,255))
    screen.blit(txt, txt.get_rect(center=(cx, cy)))

def draw_chart(screen, x, y, w, h, data, min_v, max_v, color):
    """Scrolling line chart from deque of values."""
    pygame.draw.rect(screen, (30,30,30), (x, y, w, h))
    if len(data) < 2: return
    pts = []
    for i, v in enumerate(data):
        px = x + int(i / (MAX_HISTORY - 1) * w)
        py = y + h - int((v - min_v) / (max_v - min_v) * h)
        pts.append((px, py))
    pygame.draw.lines(screen, color, False, pts, 2)

# --- Main loop ---
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

    with lock:
        temp, hum = latest['temp'], latest['hum']
        temp_hist = list(history)  # snapshot

    screen.fill((15, 15, 25))

    # Gauges
    draw_gauge(screen, 200, 180, 120, (temp - 32) / (104 - 32) * 100,
               (0, 200, 100), f"{temp:.1f}°F")
    draw_gauge(screen, 500, 180, 120, hum,
               (100, 150, 255), f"{hum:.1f}%")

    # Labels
    lbl = small_font.render("Temperature", True, (200,200,200))
    screen.blit(lbl, (160, 320))
    lbl = small_font.render("Humidity", True, (200,200,200))
    screen.blit(lbl, (460, 320))

    # Line charts
    draw_chart(screen, 50, 360, 300, 100,
               [t for t, _ in temp_hist], 32, 104, (0, 200, 100))
    draw_chart(screen, 450, 360, 300, 100,
               [h for _, h in temp_hist], 0, 100, (100, 150, 255))

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()
