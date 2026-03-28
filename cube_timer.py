from machine import I2C, Pin, PWM
import utime
from i2c_lcd import I2cLcd

# ---------- Pins ----------
btn1 = Pin(5, Pin.IN, Pin.PULL_UP)  # Left hand
btn2 = Pin(6, Pin.IN, Pin.PULL_UP)  # Right hand
buzzer = PWM(Pin(7))

# ---------- LCD ----------
I2C_ADDR = 0x27
i2c = I2C(0, sda=Pin(20), scl=Pin(21), freq=400000)
lcd = I2cLcd(i2c, I2C_ADDR, 2, 16)

# ---------- Variables ----------
start_time = 0
running = False
armed = False
best_time = None
lock_until = 0
last_update = 0

# ---------- Functions ----------
def both_pressed():
    return btn1.value() == 0 and btn2.value() == 0

def any_released():
    return btn1.value() == 1 or btn2.value() == 1

def display(current, best):
    lcd.clear()
    lcd.move_to(0, 0)
    lcd.putstr(f"time: {current}")
    lcd.move_to(0, 1)
    lcd.putstr(f"best: {best}")

def beep(duration=0.2):
    buzzer.freq(3000)
    buzzer.duty_u16(5000)
    utime.sleep(duration)
    buzzer.duty_u16(0)

# ---------- Main Loop ----------
while True:
    now = utime.ticks_ms()

    # LOCKOUT (3 sec after finish)
    if utime.ticks_diff(now, lock_until) < 0:
        continue

    # ---------- ARMING ----------
    if not running and not armed:
        if both_pressed():
            armed = True
            display("READY", f"{best_time:.3f}s" if best_time else "-")
            utime.sleep(0.2)  # debounce

    # ---------- START ----------
    elif armed and not running:
        if any_released():
            start_time = utime.ticks_ms()
            running = True
            armed = False
            beep()

    # ---------- RUNNING ----------
    elif running:
        elapsed = utime.ticks_diff(utime.ticks_ms(), start_time) / 1000

        # Only update LCD every 100 ms
        if utime.ticks_diff(now, last_update) > 100:
            display(f"{elapsed:.3f}s", f"{best_time:.3f}s" if best_time else "-")
            last_update = now

        # STOP when BOTH pressed
        if both_pressed():
            running = False
            final_time = elapsed

            # Update best time
            if best_time is None or final_time < best_time:
                best_time = final_time
                beep(0.5)

            display(f"{final_time:.3f}s", f"{best_time:.3f}s")

            # 3 sec lockout
            lock_until = utime.ticks_add(utime.ticks_ms(), 3000)
            utime.sleep(0.3)  # debounce
