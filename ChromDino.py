import machine
from machine import Pin
import utime
from i2c_lcd import I2cLcd
import tm1638

# =========================
# HARDWARE SETUP
# =========================

# LCD (I2C)
i2c = machine.I2C(0, sda=machine.Pin(20), scl=machine.Pin(21), freq=400000)
lcd = I2cLcd(i2c, 0x27, 2, 16)

# Button + Buzzer
button = machine.Pin(5, machine.Pin.IN, machine.Pin.PULL_UP)
buzzer = machine.PWM(machine.Pin(6))

# TM1638 7-segment display
tm = tm1638.TM1638(stb=Pin(12), clk=Pin(11), dio=Pin(10))
tm.brightness(7)
tm.show("0000")

# =========================
# CUSTOM CHARACTERS
# =========================

# Dino
lcd.custom_char(0, bytearray([0x07, 0x05, 0x06, 0x07, 0x17, 0x1F, 0x0E, 0x0A]))

# Cactus
lcd.custom_char(1, bytearray([0x04, 0x05, 0x15, 0x15, 0x17, 0x0C, 0x04, 0x04]))

# =========================
# SOUND FUNCTIONS
# =========================

def play_sound(freq, duration):
    if freq > 0:
        buzzer.duty_u16(2000)
        buzzer.freq(freq)
    utime.sleep_ms(duration)
    buzzer.duty_u16(0)

def game_over_sound():
    play_sound(262, 150)
    play_sound(523, 300)
    play_sound(196, 400)

# =========================
# SAFE SCORE DISPLAY FUNCTION
# (does NOT use str().rjust so it can never break)
# =========================

def update_score(score):
    score_text = "{:04d}".format(score)
    tm.show(score_text)

# =========================
# GAME FUNCTION
# =========================

def start_game():

    lcd.clear()
    lcd.putstr("Dino Pico\nPress to Jump!")

    while button.value() == 1:
        utime.sleep(0.1)

    dino_row = 1
    jump_ticks = 0
    cactus_x = 15
    score = 0

    update_score(score)

    while True:

        # ===== Jump logic =====
        if button.value() == 0 and jump_ticks == 0:
            play_sound(600, 50)
            jump_ticks = 4
            dino_row = 0

        if jump_ticks > 0:
            dino_row = 0
            jump_ticks -= 1
        else:
            dino_row = 1

        # ===== Move cactus =====
        cactus_x -= 1

        if cactus_x < 0:
            cactus_x = 15
            score += 1
            update_score(score)

        # ===== Collision =====
        if cactus_x == 1 and dino_row == 1:
            game_over_sound()
            lcd.clear()
            lcd.putstr("GAME OVER!\nScore: " + str(score))
            update_score(score)
            break

        # ===== Draw frame =====
        lcd.clear()

        lcd.move_to(1, dino_row)
        lcd.putchar(chr(0))

        lcd.move_to(cactus_x, 1)
        lcd.putchar(chr(1))

        utime.sleep_ms(max(40, 140 - (score * 4)))

# =========================
# MAIN LOOP
# =========================

while True:
    start_game()
    utime.sleep(3)
