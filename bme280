import os
import sys
import time
import pygame
import smbus2
import bme280

# --- Configuration ---
WIDTH, HEIGHT = 320, 170
I2C_PORT = 1          # I2C bus 1 on CM0
BME280_ADDR = 0x76    # Default address (0x77 if SDO tied high)

# --- Framebuffer Setup (must be before pygame.init) ---
os.environ['SDL_FBDEV'] = '/dev/fb0'
os.environ['SDL_VIDEODRIVER'] = 'fbcon'

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("BME280 Dashboard")
pygame.mouse.set_visible(False)

# --- Fonts ---
font_title = pygame.font.SysFont(None, 28)
font_data  = pygame.font.SysFont(None, 20)
font_small = pygame.font.SysFont(None, 14)

# --- BME280 Init ---
def init_sensor():
    try:
        bus = smbus2.SMBus(I2C_PORT)
        cal = bme280.load_calibration_params(bus, BME280_ADDR)
        return bus, cal
    except Exception as e:
        print(f"BME280 init failed: {e}")
        sys.exit(1)

def read_sensor(bus, cal):
    try:
        d = bme280.sample(bus, BME280_ADDR, cal)
        return d.temperature, d.pressure, d.humidity
    except Exception as e:
        print(f"Read error: {e}")
        return None, None, None

# --- Main Loop ---
def main():
    bus, cal = init_sensor()
    clock = pygame.time.Clock()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False

        temp, press, hum = read_sensor(bus, cal)

        # Background
        screen.fill((15, 15, 25))

        # Header bar
        pygame.draw.rect(screen, (30, 30, 60), (0, 0, WIDTH, 30))
        title = font_title.render("BME280", True, (220, 220, 255))
        screen.blit(title, (10, 4))

        if temp is not None:
            # --- Temperature panel ---
            pygame.draw.rect(screen, (25, 40, 50), (10, 40, 145, 50))
            t_text = font_data.render(f"{temp:.1f} °C", True, (0, 200, 255))
            screen.blit(t_text, (20, 45))
            t_label = font_small.render("TEMP", True, (120, 180, 200))
            screen.blit(t_label, (20, 72))

            # --- Humidity panel ---
            pygame.draw.rect(screen, (25, 50, 35), (165, 40, 145, 50))
            h_text = font_data.render(f"{hum:.1f} %", True, (0, 255, 100))
            screen.blit(h_text, (175, 45))
            h_label = font_small.render("HUMIDITY", True, (120, 200, 140))
            screen.blit(h_label, (175, 72))

            # --- Pressure panel ---
            pygame.draw.rect(screen, (50, 40, 25), (10, 100, 300, 50))
            p_text = font_data.render(f"{press:.1f} hPa", True, (255, 200, 0))
            screen.blit(p_text, (20, 105))
            p_label = font_small.render("PRESSURE", True, (200, 180, 100))
            screen.blit(p_label, (120, 105))

            # Altitude estimate (sea-level reference)
            import math
            alt = 44330 * (1.0 - math.pow(press / 1013.25, 0.1903))
            a_text = font_small.render(f"~{alt:.0f} m", True, (180, 180, 180))
            screen.blit(a_text, (250, 105))
        else:
            err = font_data.render("Sensor Error", True, (255, 50, 50))
            screen.blit(err, (100, 80))

        # Footer
        footer = font_small.render("ESC to quit", True, (80, 80, 100))
        screen.blit(footer, (WIDTH - footer.get_width() - 8, HEIGHT - 16))

        pygame.display.update()
        clock.tick(10)  # ~10 FPS

    bus.close()
    pygame.quit()

if __name__ == "__main__":
    main()
