import tkinter as tk
from random import randint

WIDTH = 480
HEIGHT = 560
PLAYER_Y = 505
PLAYER_SPEED = 9  # Скорость героя в пикселях за кадр.
ZOMBIE_SPEED = 1.2  # Начальная скорость в пикселях за кадр.
SPEED_UP_EVERY = 400  # Примерно раз в 12 секунд.
SPEED_UP_STEP = 0.2  # Прибавка к скорости зомби.
MAX_ZOMBIE_SPEED = 2.4  # Предел скорости даже в длинном раунде.
SHOT_DELAY = 15  # Между выстрелами проходит не меньше 0,45 секунды.
SPAWN_DELAY = 24  # Сколько кадров ждать между зомби.

window = tk.Tk()
window.title("Зомби идут!")
window.resizable(False, False)
canvas = tk.Canvas(
    window, width=WIDTH, height=HEIGHT, bg="#172839", highlightthickness=0
)
canvas.pack()

keys = set()
bullets = []
zombies = []
player_x = WIDTH // 2
score = 0
frame = 0
next_shot_frame = 0
game_over = False


def draw():
    """Рисуем один кадр. Каждая пара x, y — центр объекта."""
    canvas.delete("all")

    # Дорожка и линия, до которой зомби не должны добраться.
    for x in range(40, WIDTH, 40):
        canvas.create_line(x, 45, x, HEIGHT, fill="#23394d")
    canvas.create_line(
        0, PLAYER_Y - 15, WIDTH, PLAYER_Y - 15, fill="#678394", dash=(6, 6)
    )

    for x, y in zombies:
        canvas.create_rectangle(x - 15, y - 15, x + 15, y + 15, fill="#91d456", outline="")
        canvas.create_oval(x - 9, y - 6, x - 3, y, fill="#1c3431", outline="")
        canvas.create_oval(x + 3, y - 6, x + 9, y, fill="#1c3431", outline="")
        canvas.create_line(x - 5, y + 6, x + 5, y + 6, fill="#1c3431", width=2)

    # Герой: тело, голова и автомат, направленный вверх.
    x = player_x
    y = PLAYER_Y
    canvas.create_rectangle(x - 17, y, x + 17, y + 18, fill="#58b9f1", outline="")
    canvas.create_oval(x - 10, y - 14, x + 10, y + 6, fill="#ffce91", outline="")
    canvas.create_rectangle(x - 3, y - 28, x + 3, y - 10, fill="#dbe9f5", outline="")

    for x, y in bullets:
        canvas.create_oval(x - 3, y - 4, x + 3, y + 4, fill="#ffd45c", outline="")

    canvas.create_rectangle(0, 0, WIDTH, 43, fill="#0d1b28", outline="")
    canvas.create_text(16, 21, anchor="w", text=f"Счёт: {score}", fill="white", font=("Arial", 14, "bold"))
    canvas.create_text(WIDTH - 16, 21, anchor="e", text="← →  Движение    Пробел  Огонь", fill="#c6d9e8")

    if game_over:
        canvas.create_rectangle(70, 212, WIDTH - 70, 340, fill="#0d1b28", outline="#678394")
        canvas.create_text(WIDTH // 2, 255, text="Зомби прорвались!", fill="white", font=("Arial", 23, "bold"))
        canvas.create_text(WIDTH // 2, 303, text="Нажми Enter, чтобы начать заново", fill="#c6d9e8")


def update():
    """Двигаем объекты, проверяем попадания и рисуем следующий кадр."""
    global player_x, score, frame, next_shot_frame, game_over

    frame += 1
    if "Left" in keys:
        player_x = max(17, player_x - PLAYER_SPEED)
    if "Right" in keys:
        player_x = min(WIDTH - 17, player_x + PLAYER_SPEED)

    # В Tkinter ось y направлена вниз. Чтобы пуля летела вверх, уменьшаем y.
    if "space" in keys and frame >= next_shot_frame:
        bullets.append([player_x, PLAYER_Y - 28])
        next_shot_frame = frame + SHOT_DELAY
    if frame % SPAWN_DELAY == 0:
        zombies.append([randint(20, WIDTH - 20), 30])

    # Остаток от деления отбрасываем, чтобы скорость росла ступеньками.
    speed_ups = frame // SPEED_UP_EVERY
    zombie_speed = min(MAX_ZOMBIE_SPEED, ZOMBIE_SPEED + speed_ups * SPEED_UP_STEP)
    for zombie in zombies:
        zombie[1] += zombie_speed

    # Перебираем копии списков, чтобы можно было удалять пули и зомби.
    for bullet in bullets[:]:
        bullet[1] -= 9
        if bullet[1] < 0:
            bullets.remove(bullet)
            continue

        for zombie in zombies[:]:
            if abs(bullet[0] - zombie[0]) <= 18 and abs(bullet[1] - zombie[1]) <= 19:
                bullets.remove(bullet)
                zombies.remove(zombie)
                score += 1
                break  # Одна пуля сбивает одного зомби.

    for zombie in zombies:
        if zombie[1] + 15 >= PLAYER_Y - 15:
            game_over = True

    draw()
    if not game_over:
        window.after(30, update)


def restart(event):
    global player_x, score, frame, next_shot_frame, game_over

    if game_over:
        bullets.clear()
        zombies.clear()
        keys.clear()
        player_x = WIDTH // 2
        score = 0
        frame = 0
        next_shot_frame = 0
        game_over = False
        update()


def press_key(event):
    keys.add(event.keysym)


def release_key(event):
    keys.discard(event.keysym)


def clear_keys(event):
    keys.clear()


window.bind("<KeyPress>", press_key)
window.bind("<KeyRelease>", release_key)
window.bind("<FocusOut>", clear_keys)
window.bind("<Return>", restart)

update()
window.mainloop()
