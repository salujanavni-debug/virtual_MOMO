"""Momo stands on the top edge of the window you're using. Windows only, no installs.
Drag = move him, double-click = return to the window, right-click = menu (Task done / Close)."""
import ctypes, os, tkinter as tk
from ctypes import wintypes

user32, dwm = ctypes.windll.user32, ctypes.windll.dwmapi
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)  # correct positions on scaled screens
except Exception:
    pass
user32.GetForegroundWindow.restype = wintypes.HWND

W, H = 140, 160
posture = "sit"                  # Momo can switch between sitting and standing
POSTURE_OFFSET = {"sit": 34, "stand": 0}
KEY, INK, BODY = "#010203", "#5B5578", "#F7ECD9"

root = tk.Tk()
root.overrideredirect(True)
root.attributes("-topmost", True)
root.attributes("-transparentcolor", KEY)
c = tk.Canvas(root, width=W, height=H, bg=KEY, highlightthickness=0)
c.pack()

def oval(x, y, rx, ry, fill, width=3, outline=INK):
    c.create_oval(x - rx, y - ry, x + rx, y + ry, fill=fill, outline=outline, width=width)

# body, dangling legs, arms
c.create_polygon(50, 98, 42, 132, 70, 140, 98, 132, 90, 98, smooth=True, fill="#26242B", outline=INK, width=3)
oval(40, 116, 8, 12, BODY)
oval(100, 116, 8, 12, BODY)
# antenna heart, ears, head
oval(30, 38, 14, 14, BODY)
oval(110, 38, 14, 14, BODY)
c.create_line(70, 30, 70, 18, width=3, fill=INK)
c.create_polygon(70, 22, 55, 10, 62, 2, 70, 9, 78, 2, 85, 10, smooth=True, fill="#FF9FB2", outline=INK, width=2)
oval(70, 68, 54, 43, BODY)
# face
for x in (52, 88):
    oval(x, 68, 8, 10, "#4A4266", 0, "")
    oval(x + 3, 64, 3, 3, "white", 0, "")
    oval(x - 7 if x < 70 else x + 7, 84, 8, 5, "#FFADBE", 0, "")
oval(70, 79, 6, 4.5, "#FFC2D1", 2)
oval(73, 77.5, 1.8, 1.8, "#6B4536", 0, "")   # the mole
c.create_line(61, 87, 65, 92, 70, 88, 75, 92, 79, 87, smooth=True, width=2, fill=INK)

# the tiny momo clipped on his ear
c.create_polygon(99, 42, 102, 33, 109, 30, 112, 25, 115, 30, 122, 33, 125, 42, 112, 46, smooth=True, fill="#FFF3DE", outline=INK, width=2)
for x in (108, 116):
    oval(x, 38, 1.5, 1.5, "#4A4266", 0, "")

follow, grab = True, (0, 0)
walk = 0

def press(e):
    global grab
    grab = (e.x, e.y)

def drag(e):
    global follow
    follow = False
    root.geometry(f"+{e.x_root - grab[0]}+{e.y_root - grab[1]}")

def resume(e):
    global follow
    follow = True

dancing = 0

def celebrate():
    global dancing
    dancing = 30                  # about 3 seconds

menu = tk.Menu(root, tearoff=0)
menu.add_command(label="Sit down", command=lambda: set_posture("sit"))
menu.add_command(label="Stand up", command=lambda: set_posture("stand"))
menu.add_separator()
menu.add_command(label="Task done!", command=celebrate)
menu.add_command(label="Close", command=root.destroy)
home = None

def set_posture(mode):
    global posture
    posture = mode
    # Reposition immediately so sitting legs can hang over the window edge,
    # while standing feet rest directly on it.
    hwnd = user32.GetForegroundWindow()
    if follow and hwnd and not user32.IsIconic(hwnd):
        r = wintypes.RECT()
        if dwm.DwmGetWindowAttribute(hwnd, 9, ctypes.byref(r), ctypes.sizeof(r)) == 0:
            x = max(r.left, r.right - W - 180)
            y = max(0, r.top - H + POSTURE_OFFSET[posture])
            root.geometry(f"+{x}+{y}")

def sit():
    global dancing, home
    hwnd = user32.GetForegroundWindow()
    if follow and not dancing and hwnd and not user32.IsIconic(hwnd):
        pid, name = wintypes.DWORD(), ctypes.create_unicode_buffer(64)
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        user32.GetClassNameW(hwnd, name, 64)
        if pid.value != os.getpid() and name.value not in ("Progman", "WorkerW", "Shell_TrayWnd"):
            r = wintypes.RECT()
            dwm.DwmGetWindowAttribute(hwnd, 9, ctypes.byref(r), ctypes.sizeof(r))  # visible frame
            x = max(r.left, r.right - W - 180 - walk) # walk = how far he has strolled
            y = max(0, r.top - H + POSTURE_OFFSET[posture])  # adjust for sitting or standing
            root.geometry(f"+{x}+{y}")
    root.update_idletasks()
    if dancing:
        home = home or (root.winfo_x(), root.winfo_y())
        dancing -= 1
        dx, dy = ((-10, 0), (0, -18), (10, 0), (0, -18))[dancing % 4] if dancing else (0, 0)
        root.geometry(f"+{home[0] + dx}+{home[1] + dy}")
        if not dancing:
            home = None
    root.after(100, sit)

c.bind("<Button-1>", press)
c.bind("<B1-Motion>", drag)
c.bind("<Double-Button-1>", resume)
c.bind("<Button-3>", lambda e: menu.tk_popup(e.x_root, e.y_root))
root.geometry(f"{W}x{H}+200+200")
sit()

# ---------- reminders and small talk (change the times and words here) ----------
import datetime as dt, json, random, time

WATER_EVERY, CHAT_EVERY = 45 * 60, 30 * 60        # seconds
AWAKE = range(9, 24)                              # no water or chat outside 9 am to midnight
CHAT = ["How are you?", "What are you doing?", "Is it nice weather there today?",
        "You're doing great!", "Time for a little stretch?"]
SAVE = os.path.join(os.path.expanduser("~"), "pip_state.json")
try:
    with open(SAVE) as f:
        done = json.load(f)
except Exception:
    done = {}

# Standard reminders for everyone. Changes made inside the app are remembered.
STANDARD = {"09:00": "Had breakfast?", "13:30": "Had lunch?", "20:30": "Had dinner?",
            "11:00": "Call your mom!", "18:00": "Call your mom (evening)!"}
if not done.get("std"):
    done["std"] = True
    if not done.get("daily"):
        done["daily"] = dict(STANDARD)
DAILY = done.setdefault("daily", {})                      # "HH:MM" -> text
MONTHLY = done.setdefault("monthly", [0, "00:00", ""])    # day, time, text

queue, bubble = [], None
next_water, next_chat = time.time() + WATER_EVERY, time.time() + CHAT_EVERY

def draw_badge():                  # optional number on his tummy
    c.delete("badge")
    c.create_text(82, 128, text=done.get("badge", ""), fill=INK, font=("Segoe Print", 7, "bold"), tags="badge")

draw_badge()
if done.get("badge") == "23":          # avoid showing it twice
    c.delete("badge")
c.create_text(129, 11, text="23", fill="#E0527A", font=("Segoe Print", -13, "bold"))

def smile():                       # happy closed eyes and a big smile
    for x in (52, 88):
        c.create_oval(x - 9, 57, x + 9, 79, fill=BODY, outline="", tags="smile")
        c.create_line(x - 8, 70, x, 62, x + 8, 70, smooth=True, width=3, fill=INK, tags="smile")
    c.create_oval(59, 83, 81, 97, fill=BODY, outline="", tags="smile")
    c.create_arc(60, 74, 80, 96, start=180, extent=180, fill="#FF9FB2", outline=INK, width=2, tags="smile")

def close_bubble(b):
    global bubble
    if bubble is b:
        b.destroy()
        c.delete("smile")
        bubble = None

def show(text, ask):
    global bubble
    bubble = b = tk.Toplevel(root)
    b.ask = ask
    if text == MONTHLY[2]:
        smile()
    b.overrideredirect(True)
    b.attributes("-topmost", True)
    box = tk.Frame(b, bg="#FFF5F7", highlightbackground=INK, highlightthickness=2)
    box.pack()
    tk.Label(box, text=(done["name"] + ", " + text) if ask and done.get("name") else text, bg="#FFF5F7", fg=INK, font=("Segoe Print", 11),
             wraplength=220, padx=12, pady=8).pack()
    if ask:
        def yes():
            close_bubble(b)
            celebrate()
        def later():
            close_bubble(b)
            root.after(10 * 60 * 1000, lambda: queue.append((text, True)))
        for label, action in (("Yes!", yes), ("Remind me in 10 min", later)):
            tk.Button(box, text=label, command=action, bg=BODY, fg=INK,
                      relief="flat").pack(side="left", expand=True, padx=6, pady=6)
    else:
        root.after(12000, lambda: close_bubble(b))
    place()

def place():
    if bubble:
        bubble.update_idletasks()
        x = root.winfo_x() + W // 2 - bubble.winfo_width() // 2
        y = root.winfo_y() - bubble.winfo_height()
        if y < 0:
            y = root.winfo_y() + H
        bubble.geometry(f"+{max(0, x)}+{y}")

def once(key, when, now, text):
    hour, minute = map(int, when.split(":"))
    late = (now - now.replace(hour=hour, minute=minute, second=0)).total_seconds()
    if 0 <= late < 3600 and done.get(key) != str(now.date()):
        done[key] = str(now.date())
        with open(SAVE, "w") as f:
            json.dump(done, f)
        queue.append((text, True))

def tick():
    global next_water, next_chat
    now = dt.datetime.now()
    for when, text in DAILY.items():
        once(when, when, now, text)
    if now.day == MONTHLY[0]:
        once("monthly", MONTHLY[1], now, MONTHLY[2])
    if time.time() >= next_water:
        next_water = time.time() + WATER_EVERY
        if now.hour in AWAKE:
            queue.append(("Drink some water! Did you?", True))
    if time.time() >= next_chat:
        next_chat = time.time() + CHAT_EVERY
        if now.hour in AWAKE and not queue and not bubble:
            queue.append((random.choice(CHAT), False))
    if queue and not bubble:
        show(*queue.pop(0))
    place()
    root.after(1000, tick)

menu.insert_command(0, label="Say hi", command=lambda: queue.append((random.choice(CHAT), False)))
def save():
    with open(SAVE, "w") as f:
        json.dump(done, f)

listwin = None

def my_list():
    global listwin
    if listwin and listwin.winfo_exists():
        listwin.lift()
        return
    listwin = w = tk.Toplevel(root)
    w.title("Momo's list")
    w.configure(bg="#FFF5F7", padx=10, pady=10)
    entry = tk.Entry(w, width=34, font=("Segoe UI", 11))
    entry.pack(fill="x")
    box = tk.Listbox(w, height=10, font=("Segoe UI", 11), fg=INK)
    box.pack(fill="both", expand=True, pady=8)
    items = done.setdefault("list", [])
    for item in items:
        box.insert("end", item)

    def add(e=None):
        text = entry.get().strip()
        if text:
            items.append(text)
            box.insert("end", text)
            entry.delete(0, "end")
            save()

    def finish():
        for i in box.curselection():
            box.delete(i)
            del items[i]
            save()
            celebrate()

    entry.bind("<Return>", add)
    tk.Button(w, text="Add", command=add, bg=BODY, relief="flat").pack(side="left", expand=True, fill="x", padx=2)
    tk.Button(w, text="Done!", command=finish, bg="#B5E8D5", relief="flat").pack(side="left", expand=True, fill="x", padx=2)
    entry.focus_force()

menu.insert_command(0, label="My list", command=my_list)
import re, subprocess, urllib.parse, urllib.request, webbrowser

SITES = {"youtube": "https://youtube.com", "google": "https://google.com",
         "gmail": "https://mail.google.com", "whatsapp web": "https://web.whatsapp.com"}

def installed_apps():
    out = subprocess.run(["powershell", "-NoProfile", "-Command",
                          "Get-StartApps | ConvertTo-Json"], capture_output=True,
                         text=True, creationflags=0x08000000).stdout
    found = json.loads(out)
    return found if isinstance(found, list) else [found]

AI_SITES = {"claude": "https://claude.ai", "chatgpt": "https://chatgpt.com"}

def open_app(name):
    name = {"gpt": "chatgpt", "chat gpt": "chatgpt", "cloud": "claude"}.get(name, name)
    if name in SITES:
        webbrowser.open(SITES[name])
        return True
    apps = installed_apps()
    match = ([a for a in apps if a["Name"].lower() == name] or
             [a for a in apps if name in a["Name"].lower()])
    if match:
        os.startfile("shell:AppsFolder\\" + match[0]["AppID"])
    elif name in AI_SITES:
        webbrowser.open(AI_SITES[name])
        return True
    return bool(match)

def play(song):
    url = "https://www.youtube.com/results?search_query=" + urllib.parse.quote_plus(song)
    try:
        page = urllib.request.urlopen(url, timeout=8).read().decode("utf-8", "ignore")
        url = "https://www.youtube.com/watch?v=" + re.search(r'"videoId":"([\w-]{11})"', page)[1]
    except Exception:
        pass                              # fall back to the search page
    webbrowser.open(url)

def run(text):
    text = text.strip().rstrip(".!?")
    low = text.lower()
    timed = re.match(r"remind me to (.+) in (\d+) (minute|hour)", low)
    if low.startswith("open "):
        if not open_app(low[5:].strip()):
            queue.append(("I couldn't find that app.", False))
    elif low.startswith("play "):
        play(text[5:])
    elif timed:
        wait = int(timed[2]) * (60 if timed[3] == "minute" else 3600)
        root.after(wait * 1000, lambda: queue.append(("Reminder: " + timed[1], True)))
        queue.append(("Okay, I'll remind you!", False))
    else:
        queue.append(("Try: open notepad, play a song, or remind me to study in 10 minutes", False))

SEND_AFTER = 2500                 # ms of no typing before Momo takes it
tell_box, keys_down = None, False

def tell_pip():
    global tell_box
    if tell_box and tell_box.winfo_exists():
        tell_box.focus_force()
        return
    tell_box = w = tk.Toplevel(root)
    w.title("Tell Momo (sends when you pause, Esc cancels)")
    w.attributes("-topmost", True)
    typed_text = tk.StringVar(w)
    entry = tk.Entry(w, width=48, font=("Segoe UI", 12), textvariable=typed_text)
    entry.pack(padx=10, pady=10)
    waiting = None

    def go(e=None):
        if not w.winfo_exists():
            return
        text = entry.get()
        if waiting:
            w.after_cancel(waiting)
        w.destroy()
        run(text)

    def typed(*_):
        nonlocal waiting
        if not w.winfo_exists():
            return
        if waiting:
            w.after_cancel(waiting)
        waiting = w.after(SEND_AFTER, go) if entry.get().strip() else None

    entry.bind("<Return>", go)
    entry.bind("<Escape>", lambda e: w.destroy())
    typed_text.trace_add("write", typed)
    w.update_idletasks()
    ctypes.windll.user32.SetForegroundWindow(ctypes.windll.user32.GetParent(w.winfo_id()))
    entry.focus_force()

def hotkey():                      # Ctrl + Alt + M from any app
    global keys_down
    down = all(ctypes.windll.user32.GetAsyncKeyState(k) & 0x8000 for k in (0x11, 0x12, 0x4D))
    if down and not keys_down:
        tell_pip()
    keys_down = down
    root.after(80, hotkey)

root.after(1000, hotkey)

menu.insert_command(0, label="Tell Momo...", command=tell_pip)
# ---------- alive: swinging feet, blinking, yawning, telling the time ----------
import math

SLEEPY_AFTER = 20 * 60                 # seconds left alone before he gets sleepy
CHAT_EVERY = 15 * 60
CHAT += ["La la la... swinging my feet!", "I like sitting up here.", "Psst... sit up straight!",
         "You work, I'll keep you company.", "Blink your eyes too, okay?"]
next_chat = time.time() + CHAT_EVERY
frame, last_touch, shut_until = 0, time.time(), 0.0
next_blink, next_yawn, last_hour = time.time() + 3, 0.0, None

def wake(e=None):
    global last_touch
    last_touch = time.time()

def time_now():
    return "It's " + dt.datetime.now().strftime("%I:%M %p").lstrip("0") + "."

def lids(mouth_open):
    for x in (52, 88):
        c.create_oval(x - 10, 56, x + 10, 80, fill=BODY, outline="", tags="lid")
        c.create_line(x - 8, 67, x, 74, x + 8, 67, smooth=True, width=3, fill=INK, tags="lid")
    if mouth_open:
        c.create_oval(63, 85, 77, 101, fill="#FF9FB2", outline=INK, width=2, tags="lid")

LOVE_AFTER, LOVE_FOR = 10 * 60, 20    # seconds without a click / seconds the card stays
LOVE_TEXT = "i love u ♥"
love_start = 0.0

def love_note(now):
    global love_start
    c.delete("love")
    if now - max(last_touch, love_start) >= LOVE_AFTER and not dancing and not bubble and not asleep:
        love_start = now
    if last_touch < love_start and now - love_start < LOVE_FOR and not bubble and not asleep:
        letters = int((now - love_start) / 0.4) + 1      # one more letter every 0.4 s
        c.create_rectangle(32, 104, 108, 130, fill="white", outline=INK, width=2, tags="love")
        c.create_text(70, 117, text=LOVE_TEXT[:letters], fill="#E0527A",
                      font=("Segoe Print", -12, "bold"), tags="love")
        c.delete("paws")                                 # sitting paws move to the card
        for x in (32, 108):                              # paws holding the card
            c.create_oval(x - 7, 110, x + 7, 125, fill=BODY, outline=INK, width=2, tags="love")

def animate():
    global frame, shut_until, next_blink, next_yawn, last_hour
    frame += 1
    now = time.time()
    sleepy = now - last_touch > SLEEPY_AFTER
    c.delete("legs")
    if posture == "sit":
        # Sitting pose: feet dangle and swing below the window edge.
        for x, side in ((57, 1), (83, -1)):
            fx = x + side * (4 + 6 * math.sin(frame * 0.3 + (0 if side > 0 else 3.14)))
            c.create_line(x, 130, fx, 146, width=17, fill=INK, capstyle="round", tags="legs")
            c.create_line(x, 130, fx, 146, width=12, fill=BODY, capstyle="round", tags="legs")
            c.create_oval(fx - 12, 141, fx + 12, 159, fill="#E8A598", outline=INK, width=3, tags="legs")
            c.create_oval(fx - 5, 149, fx + 5, 156, fill="#FF9FB2", outline="", tags="legs")
        for x in (42, 98):
            c.create_oval(x - 9, 118, x + 9, 133, fill=BODY, outline=INK, width=3, tags=("legs", "paws"))
    else:
        # Standing pose: short legs tucked behind the body, feet on the window edge.
        for x in (57, 83):
            c.create_line(x, 128, x, 148, width=19, fill=INK, capstyle="round", tags="legs")
            c.create_line(x, 128, x, 148, width=13, fill="#6B5A4E", capstyle="round", tags="legs")
            c.create_oval(x - 12, 144, x + 12, 158, fill="#E8A598", outline=INK, width=3, tags="legs")
        c.tag_lower("legs")        # body covers the leg tops; his own arms are enough
    busy = dancing or c.find_withtag("smile")
    if sleepy and now >= next_yawn and not busy and not bubble:
        next_yawn, shut_until = now + 5 * 60, now + 3
        lids(True)
        queue.append(("*yaaawn*... " + time_now() + " Time for a stretch?", False))
    elif now >= next_blink and now >= shut_until and not busy:
        shut_until = now + (0.8 if sleepy else 0.2)          # slow blink when sleepy
        next_blink = now + random.uniform(3, 6)
        lids(False)
    if shut_until and now >= shut_until:
        c.delete("lid")
        shut_until = 0.0
    t = dt.datetime.now()
    if t.minute == 0 and t.hour != last_hour and t.hour in AWAKE:
        last_hour = t.hour
        queue.append((time_now() + " Time flies!", False))
    love_note(now)
    life(now)
    extras(now)
    tools(now)
    friend(now)
    if "act" in globals():
        act(now)
    if "voice" in globals():
        voice(now)
    root.after(100, animate)

# ---------- life: walking, boredom, sleep, food, moods and banter ----------
BORED_AFTER, SLEEP_AFTER = 5 * 60, 30 * 60        # seconds without a click
JOKES = ["Why did the computer sneeze? It had a virus.",
         "I'd tell you a UDP joke, but you might not get it.",
         "Why was the math book sad? Too many problems.",
         "What do you call a sleeping dumpling? A napping momo.",
         "Parallel lines have so much in common. Sad they'll never meet."]
TEASES = ["Working hard, or just staring at me?", "That typo saw you. So did I.",
          "Another tab? Brave.", "I'd help, but I have very small hands."]
BORED = ["I'm booored...", "Poke me. I dare you.", "Counting pixels... 4,051... 4,052..."]
MORNING = ["Good morning! I woke up cute again.", "Fresh day! Breakfast first?"]
NIGHT = ["It's late... one of us should sleep.", "Night owl mode, huh?"]

stats = done.setdefault("stats", {"love": 60, "pokes": 0, "drags": 0, "feeds": 0,
                                  "seen": time.time()})
# He misses you: a little affection is lost for each day away.
stats["love"] = max(20, stats["love"] - int((time.time() - stats["seen"]) // 86400) * 5)

asleep, walking, eating_until, next_stroll = False, 0, 0.0, time.time() + 60
step_dir, old_posture, start_xy, pokes, next_bored, last_joke = 1, "sit", (0, 0), [], 0.0, ""

def care(points):
    stats["love"] = max(0, min(100, stats["love"] + points))
    stats["seen"] = time.time()
    save()

def say(text):
    if bubble and bubble.ask:          # never cover a reminder that needs an answer
        return
    if bubble:
        close_bubble(bubble)
    show(text, False)

def mood():
    if stats["love"] < 30:
        return "grumpy"
    hour = dt.datetime.now().hour
    if hour >= 23 or hour < 6:
        return "sleepy"
    return "happy" if stats["love"] >= 75 or hour < 12 else "calm"

def feeling():
    say({"grumpy": "Hmph. A snack might fix this.", "sleepy": "Sleepy... stay a bit?",
         "happy": "Super happy! You're my favourite.", "calm": "Comfy and calm."}[mood()]
        + " (affection " + str(stats["love"]) + "/100)")

def joke():
    global last_joke
    last_joke = random.choice([j for j in JOKES if j != last_joke])
    say(last_joke)

def feed():
    global eating_until
    now = time.time()
    meals = [t for t in stats.get("meals", []) if now - t < 3600]
    wake()
    if len(meals) >= 3:
        say("No more! I'm a momo, not a balloon.")
        return
    stats["meals"] = meals + [now]
    stats["feeds"] += 1
    eating_until = now + 3
    care(8)
    say("Nom nom! Snack number " + str(stats["feeds"]) + ". I'm counting.")

def grab_start(e):
    global start_xy
    start_xy = (e.x_root, e.y_root)

def let_go(e):
    global pokes
    moved = abs(e.x_root - start_xy[0]) + abs(e.y_root - start_xy[1])
    if moved > 8:
        stats["drags"] += 1
        care(0)
        n = stats["drags"]
        say("Wheee!" if n % 5 else "That's " + str(n) + " times you've picked me up. I have a list.")
        return
    now = time.time()
    pokes = [t for t in pokes if now - t < 10] + [now]
    stats["pokes"] += 1
    if asleep:
        care(0)
        say("Huh? I wasn't sleeping!")
    elif len(pokes) > 4:
        care(-5)
        say("Hey! Stop poking!")
    else:
        care(1)
        n = stats["pokes"]
        say("Poke number " + str(n) + ". You really like me." if n % 10 == 0
            else random.choice(["Hehe!", "Boop!", "That tickles!", "Yes, boss?"]))

def stroll():
    global walking, step_dir, old_posture
    if not walking:
        old_posture, walking = posture, 40            # about 4 seconds of walking
        step_dir = random.choice((-1, 1))
        set_posture("stand")

def life(now):
    global asleep, walking, walk, step_dir, next_stroll, next_bored
    idle = now - last_touch
    asleep = idle > SLEEP_AFTER
    c.delete("life")
    if walking:
        walking -= 1
        x = root.winfo_x() + 4 * step_dir
        if x < 0 or x > root.winfo_screenwidth() - W or not -180 <= walk - 4 * step_dir <= 500:
            step_dir = -step_dir
        else:
            walk -= 4 * step_dir
            root.geometry(f"+{x}+{root.winfo_y()}")
        c.delete("legs")
        swing = 7 if frame % 6 < 3 else -7
        for hip, side in ((57, 1), (83, -1)):
            foot = hip + side * swing
            c.create_line(hip, 128, foot, 148, width=19, fill=INK, capstyle="round", tags="legs")
            c.create_line(hip, 128, foot, 148, width=13, fill="#6B5A4E", capstyle="round", tags="legs")
            c.create_oval(foot - 12, 144, foot + 12, 158, fill="#E8A598", outline=INK, width=3, tags="legs")
        c.tag_lower("legs")
        if not walking:
            set_posture(old_posture)
    elif now >= next_stroll and not asleep and not dancing and not bubble:
        next_stroll = now + random.uniform(60, 150)
        stroll()
    if asleep:
        lids(False)
        c.addtag_withtag("life", "lid")
        c.dtag("life", "lid")
        c.create_text(18, 14 + frame // 5 % 3 * 3, text="z Z", fill=INK,
                      font=("Segoe Print", -16, "bold"), tags="life")
        return
    if now < eating_until:
        size = 4 + int((eating_until - now) * 3)        # the snack shrinks as he eats
        c.create_oval(70 - size, 94 - size * 0.7, 70 + size, 94 + size * 0.7,
                      fill="#FFF3DE", outline=INK, width=2, tags="life")
    feel = mood()
    if feel == "grumpy" and time.time() >= globals().get("joy_until", 0.0):
        c.create_line(43, 54, 52, 51, 59, 56, smooth=True, width=2, fill=INK, capstyle="round", tags="life")
        c.create_line(81, 56, 88, 51, 97, 54, smooth=True, width=2, fill=INK, capstyle="round", tags="life")
    elif feel == "happy":
        c.create_text(14, 66, text="\u2665", fill="#FF6F91", font=("Segoe UI", -14), tags="life")
    if idle > BORED_AFTER and now >= next_bored and not bubble and not walking:
        next_bored = now + 7 * 60
        hour = dt.datetime.now().hour
        lines = MORNING if 6 <= hour < 11 else NIGHT if hour >= 23 or hour < 6 else BORED + TEASES
        say(random.choice(lines))

c.bind("<Button-1>", grab_start, add="+")
c.bind("<ButtonRelease-1>", let_go)
for label, action in (("How are you feeling?", feeling), ("Tell me a joke", joke),
                      ("Go for a walk", stroll), ("Feed Momo", feed)):
    menu.insert_command(0, label=label, command=action)

# ---------- more life: needs, diary, props, antics, music, surprises, badges ----------
needs = done.setdefault("needs", {"hunger": 20, "energy": 90, "boredom": 20})
badges = done.setdefault("badges", [])
diary = done.setdefault("diary", {})
path, was_follow, prop_win, ticks, loud, meteors, visitor_until = [], True, None, 0, 0, 0, 0.0
seen = {k: stats[k] for k in ("pokes", "drags", "feeds")}
DREAMS = ["...mmm... chutney river...", "...no, YOU'RE a dumpling...", "...the cursor owes me money...",
          "...five more minutes, Mom...", "...I am the king of taskbars..."]
next_dream, next_need = 0.0, time.time() + 120

def badge(name):
    if name not in badges:
        badges.append(name)
        save()
        say("Badge unlocked: " + name + "!")

def today():
    return diary.setdefault(str(dt.date.today()), {"pokes": 0, "drags": 0, "feeds": 0, "events": []})

def note(text):
    if text not in today()["events"]:
        today()["events"].append(text)

def window(title, text):
    w = tk.Toplevel(root)
    w.title(title)
    w.attributes("-topmost", True)
    tk.Label(w, text=text, bg="#FFF5F7", fg=INK, font=("Segoe Print", 11),
             wraplength=320, justify="left", padx=14, pady=12).pack()

def write_diary():
    d = today()
    lines = [f"Dear diary, {dt.date.today():%d %B}.",
             f"My human poked me {d['pokes']} times. I acted annoyed. I loved it." if d["pokes"]
             else "Nobody poked me. I practised looking cute anyway.",
             f"I was airlifted {d['drags']} times without a ticket." if d["drags"] else "My feet stayed on the ground.",
             f"Snacks: {d['feeds']}. " + ("A fine day." if d["feeds"] else "A TRAGEDY.")]
    lines += d["events"][-4:]
    lines.append("My rival, the cursor, is still at large.")
    window("Momo's diary", "\n".join(lines))

def show_badges():
    window("Momo's badges", "\n".join("\u2605 " + b for b in badges) or "No badges yet.")

def check_needs():
    window("How Momo is doing", "\n".join(f"{k.title()}: {int(v)}/100" for k, v in needs.items())
           + "\n\nLoves chutney. Hates broccoli and being picked up.")

def move(points):                      # follow a list of screen positions, one per tick
    global path, was_follow, follow
    if path or walking:
        return False
    was_follow, follow, path = follow, False, list(points)
    return True

def cancel_move(e):
    global path, was_follow
    path, was_follow = [], False

def climb():
    x, y = root.winfo_x(), root.winfo_y()
    edge = 0 if x < root.winfo_screenwidth() / 2 else root.winfo_screenwidth() - W
    top = max(0, y - 300)
    up = [(edge, y + (top - y) * i // 20) for i in range(21)]
    if move(up + up[::-1] + [(x, y)]):
        note("I climbed the edge of the world and came back.")

def pounce():
    x, y = root.winfo_x(), root.winfo_y()
    tx, ty = root.winfo_pointerx() - W // 2, root.winfo_pointery() - H // 2
    leap = [(int(x + (tx - x) * i / 10), int(y + (ty - y) * i / 10 - 90 * math.sin(math.pi * i / 10)))
            for i in range(11)]
    if move(leap + [(tx, ty)] * 8 + leap[::-1]):
        say("Gotcha, cursor!")
        note("I pounced on the cursor. It pretended not to care.")

def drop(kind):
    global prop_win, last_touch
    if prop_win:
        prop_win.destroy()
    prop_win = w = tk.Toplevel(root)
    w.overrideredirect(True)
    w.attributes("-topmost", True)
    w.attributes("-transparentcolor", KEY)
    p = tk.Canvas(w, width=60, height=40, bg=KEY, highlightthickness=0)
    p.pack()
    if kind == "ball":
        p.create_oval(16, 8, 46, 38, fill="#FF8A80", outline=INK, width=2)
    elif kind == "bed":
        p.create_rectangle(4, 22, 56, 38, fill="#9AD0F5", outline=INK, width=2)
        p.create_oval(6, 12, 26, 26, fill="white", outline=INK, width=2)
    else:
        p.create_oval(14, 14, 46, 38, fill="#FFF3DE", outline=INK, width=2)
    x, floor = root.winfo_x() + W, root.winfo_y() + H - 40

    def fall(y, speed, roll):
        global prop_win
        if not w.winfo_exists():
            return
        y, speed = y + speed, speed + 3
        if y >= floor:
            y, speed = floor, -speed * 0.6
        w.geometry(f"+{int(x + roll)}+{int(y)}")
        if roll < (240 if kind == "ball" else 1) and not (kind != "ball" and y == floor and abs(speed) < 6):
            root.after(50, fall, y, speed, roll + (6 if kind == "ball" else 0))
        else:
            root.after(5000, w.destroy)

    fall(floor - 200, 0, 0)
    if kind == "snack":
        feed()
    elif kind == "bed":
        needs["energy"] = 100
        last_touch = time.time() - SLEEP_AFTER - 1
    else:
        needs["boredom"] = 0
        say("BALL! Best day ever.")

def snack(name):
    if name == "broccoli":
        care(-3)
        say("Broccoli?! I thought we were friends.")
    else:
        feed()
        if name == "chutney":
            care(5)
            say("CHUTNEY! My one true love.")

def surprise():
    global visitor_until, meteors
    kind = random.choice(("visitor", "meteors"))
    if kind == "visitor":
        visitor_until = time.time() + 15
        say("We have a visitor! Be cool.")
        note("A tiny visitor dropped by. I shared nothing.")
    else:
        meteors = 100
        say("Meteor shower! Make a wish.")
        note("We watched meteors. I wished for snacks.")

def audio_meter():                     # reads the Windows speaker level, no installs
    try:
        ole = ctypes.windll.ole32
        ole.CoInitialize(None)

        def guid(text):
            g = (ctypes.c_byte * 16)()
            ole.CLSIDFromString(ctypes.c_wchar_p("{" + text + "}"), ctypes.byref(g))
            return g

        def call(obj, index, types, *args):
            table = ctypes.cast(obj, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p)))[0]
            fn = ctypes.WINFUNCTYPE(ctypes.c_long, ctypes.c_void_p, *types)(table[index])
            if fn(obj, *args) != 0:
                raise OSError("audio call failed")

        vp, out = ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p)
        enum, device, meter = vp(), vp(), vp()
        ole.CoCreateInstance(ctypes.byref(guid("BCDE0395-E52F-467C-8E3D-C4579291692E")), None, 23,
                             ctypes.byref(guid("A95664D2-9614-4F35-A746-DE8DB63617E6")), ctypes.byref(enum))
        call(enum, 4, (ctypes.c_int, ctypes.c_int, out), 0, 0, ctypes.byref(device))
        iid = guid("C02216F6-8C67-4B5B-9D00-D008E73E0064")
        call(device, 3, (vp, ctypes.c_ulong, vp, out), ctypes.byref(iid), 23, None, ctypes.byref(meter))
        level = ctypes.c_float()

        def peak():
            call(meter, 3, (ctypes.POINTER(ctypes.c_float),), ctypes.byref(level))
            return level.value
        peak()
        return peak
    except Exception:
        return lambda: 0.0

peak = audio_meter()

def hat(kind):
    if kind == "party":
        c.create_polygon(56, 27, 70, 0, 84, 27, fill="#7FD6C2", outline=INK, width=2, tags="more")
        c.create_oval(66, 0, 74, 8, fill="#FFD166", outline=INK, tags="more")
    elif kind == "crown":
        c.create_polygon(52, 28, 52, 8, 61, 18, 70, 4, 79, 18, 88, 8, 88, 28, fill="#FFD166", outline=INK, width=2, tags="more")
    else:
        c.create_rectangle(54, 6, 86, 28, fill=INK, outline=INK, tags="more")
        c.create_line(42, 28, 98, 28, width=4, fill=INK, tags="more")

FIXED = {(1, 13): "Lohri", (1, 26): "Republic Day", (2, 14): "Valentine's Day", (8, 15): "Independence Day",
         (10, 2): "Gandhi Jayanti", (10, 31): "Halloween", (12, 25): "Christmas"}
LOOKS = {"Lohri": "turban", "Republic Day": "flag", "Independence Day": "flag", "Gandhi Jayanti": "glasses",
         "Valentine's Day": "bow tie", "Halloween": "witch hat", "Christmas": "santa hat", "Eid": "cap",
         "Bakrid": "cap", "Holi": "colours", "Raksha Bandhan": "flower", "Janmashtami": "peacock feather",
         "Ganesh Chaturthi": "flower", "Dussehra": "crown", "Diwali": "diya", "Gurpurab": "turban",
         "New Year": "party"}
OUTFITS = ["santa hat", "diya", "colours", "turban", "cap", "flag", "flower", "peacock feather",
           "witch hat", "party", "crown", "top hat", "glasses", "bow tie", "scarf", "none"]

def festival(day):                 # he gets ready a day early
    for d in (day, day + dt.timedelta(1)):
        if (d.month, d.day) >= (12, 29) or (d.month, d.day) == (1, 1):
            return "New Year"
        name = FIXED.get((d.month, d.day))
        if name:
            return name
    return None

def shape(points, fill):
    c.create_polygon(*points, fill=fill, outline=INK, width=2, tags="more")

def spot(x, y, r, fill):
    c.create_oval(x - r, y - r, x + r, y + r, fill=fill, outline="", tags="more")

def wear(kind):
    if kind in ("party", "crown", "top hat"):
        hat(kind)
    elif kind == "santa hat":
        shape((42, 32, 70, 0, 108, 14, 92, 32), "#E5484D")
        c.create_rectangle(40, 27, 96, 36, fill="white", outline=INK, width=2, tags="more")
        spot(108, 15, 7, "white")
    elif kind == "witch hat":
        shape((48, 28, 78, 0, 92, 28), "#4A3B73")
        c.create_line(34, 29, 106, 29, width=6, fill=INK, tags="more")
    elif kind == "turban":
        shape((40, 36, 44, 16, 70, 6, 96, 16, 100, 36, 70, 28), "#FFB703")
        spot(70, 20, 5, "#E5484D")
    elif kind == "cap":
        shape((48, 32, 52, 16, 70, 10, 88, 16, 92, 32), "white")
    elif kind == "flower":
        for x, y in ((100, 24), (108, 30), (104, 40), (96, 40), (92, 30)):
            spot(x, y, 6, "#FF6F91")
        spot(100, 33, 5, "#FFD166")
    elif kind == "peacock feather":
        c.create_line(86, 32, 100, 6, width=3, fill=INK, tags="more")
        spot(100, 10, 9, "#2BB673")
        spot(100, 10, 5, "#2456C9")
    elif kind == "flag":
        c.create_line(122, 90, 122, 132, width=3, fill=INK, tags="more")
        for i, colour in enumerate(("#FF9933", "white", "#138808")):
            c.create_rectangle(122, 90 + i * 6, 139, 96 + i * 6, fill=colour, outline="", tags="more")
    elif kind == "diya":
        shape((110, 140, 138, 140, 132, 154, 116, 154), "#C8692B")
        flicker = 2 if ticks % 4 < 2 else -2
        shape((124 + flicker, 122, 129, 136, 124, 140, 119, 136), "#FFD166")
    elif kind == "colours":
        for x, y, colour in ((30, 60, "#FF4FA3"), (104, 56, "#3BC9DB"), (70, 36, "#FFD43B"),
                             (52, 122, "#69DB7C"), (96, 90, "#9775FA")):
            spot(x, y, 7, colour)
    elif kind == "glasses":
        for x in (52, 88):
            c.create_oval(x - 13, 55, x + 13, 81, outline=INK, width=2, tags="more")
        c.create_line(65, 66, 75, 66, width=2, fill=INK, tags="more")
    elif kind == "bow tie":
        shape((70, 106, 54, 98, 54, 114), "#E5484D")
        shape((70, 106, 86, 98, 86, 114), "#E5484D")
    elif kind == "scarf":
        c.create_line(40, 102, 70, 112, 100, 102, smooth=True, width=10, fill="#E5484D", tags="more")
        c.create_line(88, 106, 94, 130, width=10, fill="#E5484D", tags="more")

def dress(d, now):
    if "CLOTHES" not in globals():
        return
    name = festival(d.date())
    chosen = done.get("outfit")
    if chosen != "none" and chosen not in CLOTHES:   # everyday jacket under hats
        wear("black A jacket")
    pick = random.Random(str(d.date()))
    if chosen:
        wear(chosen)
    elif name:
        wear(LOOKS[name])
    elif (d.month, d.day) >= (12, 28):
        wear("party")
    elif pick.random() < 0.15:
        wear(pick.choice(("crown", "top hat", "scarf", "glasses")))
    if name and done.get("wished") != str(d.date()) and not bubble:
        done["wished"] = str(d.date())
        save()
        say(f"Getting ready for {name}! Happy festivities!")
    if name == "New Year" and (d.month == 1 or d.day == 31) and "Party Animal" not in badges and not bubble:
        badge("Party Animal")
    if name == "New Year" or (d.month, d.day) >= (12, 28):
        for i in range(6):                          # confetti
            x, y = (i * 29 + ticks * 2) % 140, (i * 43 + ticks * 4) % 100
            c.create_rectangle(x, y, x + 4, y + 4, outline="", tags="more",
                               fill=("#FF6F91", "#FFD166", "#7FD6C2")[i % 3])

def set_outfit(kind):
    done["outfit"] = kind
    save()

def extras(now):
    global ticks, loud, meteors, next_dream, next_need, last_touch, follow, next_stroll, walk
    ticks += 1
    c.delete("more")
    d = dt.datetime.now()
    for k in seen:                                  # record what happened since last tick
        new = stats[k] - seen[k]
        if new:
            seen[k] = stats[k]
            today()[k] += new
            needs["boredom"] = max(0, needs["boredom"] - 15)
            if k == "feeds":
                needs["hunger"] = max(0, needs["hunger"] - 35)
            if d.hour in (1, 2, 3, 4):
                badge("Night Owl")
    if ticks % 600 == 0:                            # once a minute
        needs["hunger"] = min(100, needs["hunger"] + 0.5)
        needs["boredom"] = min(100, needs["boredom"] + 1)
        needs["energy"] = max(0, min(100, needs["energy"] + (3 if asleep else -0.3)))
        save()
    for name, earned in (("First Snack", stats["feeds"] >= 1), ("Snack Master", stats["feeds"] >= 25),
                         ("Poke Pro", stats["pokes"] >= 100), ("Frequent Flyer", stats["drags"] >= 25)):
        if earned and name not in badges and not bubble:
            badge(name)

    if path:
        x, y = path.pop(0)
        root.geometry(f"+{x}+{y}")
        next_stroll = max(next_stroll, now + 30)
        if not path:
            follow = was_follow

    if needs["energy"] < 10 and now - last_touch > 60 and not asleep:
        last_touch = now - SLEEP_AFTER - 1
    if asleep:
        if now >= next_dream and not bubble:
            if next_dream:
                say(random.choice(DREAMS))
                note("I dreamed. I regret nothing I mumbled.")
            next_dream = now + random.uniform(20, 60)
    else:
        next_dream = 0.0
        if now >= next_need and not bubble and not path:
            next_need = now + 4 * 60
            if needs["hunger"] > 70:
                say("My tummy is making dial-up noises. Feed me?")
            elif needs["energy"] < 30:
                say("*yawn* I'm running on 2% battery.")
            elif needs["boredom"] > 60:
                random.choice((pounce, climb, stroll))()
        roll = random.random()
        if roll < 1 / 6000 and not bubble:          # about every 10 minutes
            random.choice((pounce, climb))()
        elif roll > 1 - 1 / 36000 and not bubble:   # about once an hour
            surprise()

    loud = min(30, loud + 2) if peak() > 0.02 else max(0, loud - 1)
    if loud > 15 and not asleep and not path and not walking:
        dx = 6 if ticks % 4 < 2 else -6
        if ticks % 2 == 0:
            walk -= dx
            root.geometry(f"+{root.winfo_x() + dx}+{root.winfo_y()}")
        c.create_text(125 if dx > 0 else 15, 100, text="\u266b", fill=INK, font=("Segoe UI", -18), tags="more")

    dress(d, now)
    if now < visitor_until:
        c.create_oval(112, 130, 138, 156, fill="#FFD9A0", outline=INK, width=2, tags="more")
        c.create_text(125, 142, text="\u2022\u1d17\u2022", fill=INK, font=("Segoe UI", -9), tags="more")
    if meteors:
        meteors -= 1
        for i in range(4):
            x, y = (i * 37 + 140 - meteors * 7) % 140, (i * 31 + meteors * -9) % 60
            c.create_line(x, y, x + 10, y - 8, width=2, fill="#FFB703", tags="more")

c.bind("<B1-Motion>", cancel_move, add="+")
play_menu = tk.Menu(menu, tearoff=0)
for label, action in (("Drop a ball", lambda: drop("ball")), ("Drop a bed", lambda: drop("bed")),
                      ("Drop a snack", lambda: drop("snack")), ("Give chutney", lambda: snack("chutney")),
                      ("Give broccoli", lambda: snack("broccoli")), ("Climb!", climb),
                      ("Pounce!", pounce), ("Surprise me", surprise)):
    play_menu.add_command(label=label, command=action)
menu.insert_cascade(0, label="Play", menu=play_menu)
for label, action in (("Badges", show_badges), ("Diary", write_diary), ("Needs", check_needs)):
    menu.insert_command(0, label=label, command=action)

# ---------- study, planner, calendar, PC status, clipboard, greeting ----------
import threading, collections

CITY = done.get("city", "")

plan = done.setdefault("plan", {})                 # "2026-12-29" -> [tasks]
timers = done.setdefault("timers", [])             # [end time, label]
focus, inbox = None, []                            # focus = [phase, end, round]
next_eyes, next_stretch = time.time() + 20 * 60, time.time() + 60 * 60
next_status, cpu_last, tired, sweaty = 0.0, None, False, False

def add_task(text, day):
    plan.setdefault(str(day), []).append(text)
    save()
    say(f"Saved for {day:%d %b}: {text}")

def parse_day(text):
    """Split 'revise maths tomorrow' or 'pay fees on 2 jan' into task and date."""
    today_ = dt.date.today()
    m = re.match(r"(.+?) (today|tomorrow|on \d{1,2} [a-z]{3,9})$", text, re.I)
    if not m:
        return text, None
    word = m[2].lower()
    if word in ("today", "tomorrow"):
        return m[1], today_ + dt.timedelta(word == "tomorrow")
    _, number, month = word.split()
    for year in (today_.year, today_.year + 1):
        try:
            day = dt.datetime.strptime(f"{number} {month[:3]} {year}", "%d %b %Y").date()
        except ValueError:
            break
        if day >= today_:
            return m[1], day
    return text, None

def planner(offset=1):                                 # Momo's own calendar
    w = tk.Toplevel(root)
    w.title("Momo's calendar")
    w.configure(padx=10, pady=10, bg="#FFF5F7")
    picked = dt.date.today() + dt.timedelta(offset)
    grid = tk.Frame(w, bg="#FFF5F7")
    grid.pack()
    heading = tk.Label(w, bg="#FFF5F7", fg=INK, font=("Segoe UI", 11, "bold"))
    heading.pack(pady=(8, 0))
    listbox = tk.Listbox(w, width=36, height=6)
    listbox.pack(pady=4)
    entry = tk.Entry(w, width=36)
    entry.pack()

    def draw():
        for child in grid.winfo_children():
            child.destroy()
        first = picked.replace(day=1)
        previous = first - dt.timedelta(1)
        following = first + dt.timedelta(32)
        for col, label, day in ((0, "<", previous.replace(day=1)), (6, ">", following.replace(day=1))):
            tk.Button(grid, text=label, command=lambda d=day: pick(d)).grid(row=0, column=col)
        tk.Label(grid, text=f"{first:%B %Y}", bg="#FFF5F7").grid(row=0, column=1, columnspan=5)
        for i, name in enumerate("Mo Tu We Th Fr Sa Su".split()):
            tk.Label(grid, text=name, bg="#FFF5F7").grid(row=1, column=i)
        for n in range((following.replace(day=1) - first).days):
            day = first + dt.timedelta(n)
            row, col = divmod(first.weekday() + n, 7)
            colour = "#FF9FB2" if day == picked else BODY if plan.get(str(day)) else "white"
            tk.Button(grid, text=day.day, width=3, bg=colour, relief="flat",
                      command=lambda d=day: pick(d)).grid(row=row + 2, column=col, padx=1, pady=1)
        heading.config(text=f"{picked:%A, %d %B}")
        listbox.delete(0, "end")
        for item in plan.get(str(picked), []):
            listbox.insert("end", item)

    def pick(day):
        nonlocal picked
        picked = day
        draw()

    def add(e=None):
        if entry.get().strip():
            plan.setdefault(str(picked), []).append(entry.get().strip())
            entry.delete(0, "end")
            save()
            draw()

    def finish():
        for i in reversed(listbox.curselection()):
            del plan[str(picked)][i]
            celebrate()
        save()
        draw()

    entry.bind("<Return>", add)
    tk.Button(w, text="Add", command=add, bg=BODY, relief="flat").pack(fill="x", pady=2)
    tk.Button(w, text="Done!", command=finish, bg="#B5E8D5", relief="flat").pack(fill="x")
    draw()
    entry.focus_force()

def greet():
    def work():                                     # network runs in the background
        try:
            url = "https://wttr.in/" + urllib.parse.quote(CITY) + "?format=%C,+%t"
            weather = (urllib.request.urlopen(url, timeout=8).read().decode("utf-8").strip()
                       if CITY else "add your city in My reminders")
        except Exception:
            weather = "unavailable"
        day = dt.date.today()
        lines = [f"Hello {done.get('name', '')}! Today is {day:%A, %d %B}.", "Weather: " + weather, "", "To-dos:"]
        lines += ["\u2022 " + t for t in plan.get(str(day), [])] or ["Nothing planned."]
        late = [t for d, items in plan.items() if d < str(day) for t in items]
        if late:
            lines += ["", "Still pending:"] + ["\u2022 " + t for t in late[-5:]]
        inbox.append("\n".join(lines))
    threading.Thread(target=work, daemon=True).start()

def start_timer(minutes, label="Study time"):
    timers.append([time.time() + minutes * 60, label])
    save()
    say(f"{label}: {minutes} minutes. Go!")

def start_focus():
    global focus
    focus = ["focus", time.time() + 25 * 60, 1]
    say("Focus mode: 25 minutes. I'll work too.")

def stop_all():
    global focus
    focus = None
    timers.clear()
    save()
    say("Timers stopped.")

def clip(action):                                  # runs only when picked from the menu
    try:
        text = root.clipboard_get().strip()
    except Exception:
        text = ""
    if not text:
        return say("Copy some text first.")
    if action != "summary":
        webbrowser.open(f"https://translate.google.com/?sl=auto&tl={action}&text="
                        + urllib.parse.quote(text[:3000]))
        return
    parts = re.split(r"(?<=[.!?])\s+", text)
    freq = collections.Counter(w for w in re.findall(r"\w+", text.lower()) if len(w) > 3)
    score = lambda s: sum(freq[w] for w in re.findall(r"\w+", s.lower())) / (len(s.split()) + 5)
    best = sorted(sorted(range(len(parts)), key=lambda i: -score(parts[i]))[:3])
    window("Key sentences", "\n\n".join(parts[i] for i in best))

old_run = run

def run(text):
    t = text.strip().rstrip(".!?")
    low = t.lower()
    timer = re.match(r"(?:study|timer)(?: for)? (\d+)", low)
    task, day = parse_day(re.sub(r"^(add|note|remind me to) ", "", t, flags=re.I))
    folder = low[5:].replace("folder", "").strip() if low.startswith("open ") else ""
    if timer:
        start_timer(int(timer[1]))
    elif low == "focus":
        start_focus()
    elif low == "stop":
        stop_all()
    elif low in ("today", "tomorrow"):
        planner(int(low == "tomorrow"))
    elif low.startswith(("add ", "note ")) or (day and low.startswith("remind me to ")):
        add_task(task, day or dt.date.today())
    elif folder in ("downloads", "documents", "desktop", "pictures", "music", "videos"):
        os.startfile(os.path.join(os.path.expanduser("~"), folder.title()))
    elif re.match(r"open \S+\.(com|in|org|net|edu)\b", low):
        webbrowser.open("https://" + t[5:].strip())
    else:
        old_run(text)

def pc_status():
    global cpu_last, tired, sweaty
    try:
        power = (ctypes.c_ubyte * 12)()
        ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(power))
        tired = power[0] == 0 and power[2] <= 20
        idle, kernel, user = (ctypes.c_ulonglong() for _ in range(3))
        ctypes.windll.kernel32.GetSystemTimes(*map(ctypes.byref, (idle, kernel, user)))
        cur = (idle.value, kernel.value + user.value)
        if cpu_last and cur[1] > cpu_last[1]:
            sweaty = 1 - (cur[0] - cpu_last[0]) / (cur[1] - cpu_last[1]) > 0.8
        cpu_last = cur
    except Exception:
        pass

def tools(now):
    global focus, next_eyes, next_stretch, next_status, next_stroll
    c.delete("tool")
    for item in [x for x in timers if now >= x[0]]:
        timers.remove(item)
        save()
        queue.append((item[1] + " is up!", True))
        celebrate()
    if focus:
        next_stroll = max(next_stroll, now + 30)
        if now >= focus[1]:
            phase, _, n = focus
            if phase == "focus":
                focus = ["break", now + (15 if n % 4 == 0 else 5) * 60, n]
                queue.append(("Focus done! Take a break.", False))
            else:
                focus = ["focus", now + 25 * 60, n + 1]
                queue.append(("Break over. Back to work!", False))
            celebrate()
        left = max(0, int(focus[1] - now))
        c.create_rectangle(42, 108, 98, 134, fill="#D9D7E8", outline=INK, width=2, tags="tool")
        c.create_text(70, 121, text=f"{left // 60:02}:{left % 60:02}", fill=INK,
                      font=("Segoe UI", -13, "bold"), tags="tool")
        c.create_rectangle(36, 134, 104, 139, fill=INK, outline="", tags="tool")
    if now >= next_eyes:
        next_eyes = now + 20 * 60
        queue.append(("Rest your eyes: look 20 feet away for 20 seconds.", False))
    if now >= next_stretch:
        next_stretch = now + 60 * 60
        queue.append(("Stand up and stretch with me!", False))
        stretch()
    if now >= next_status:
        next_status = now + 5
        pc_status()
    if tired:
        c.create_text(125, 40, text="low\nbattery", fill=INK, font=("Segoe UI", -10), tags="tool")
    if sweaty:
        for x, y in ((20, 58), (122, 66)):
            c.create_oval(x - 4, y, x + 4, y + 11, fill="#8FD3FF", outline=INK, tags="tool")
    if done.get("greeted") != str(dt.date.today()):
        done["greeted"] = str(dt.date.today())
        save()
        greet()
    if inbox:
        window("Good day from Momo", inbox.pop(0))

def settings():
    w = tk.Toplevel(root)
    w.title("My reminders (saved only on this computer)")
    w.configure(padx=10, pady=10)

    def field(label, value, height):
        tk.Label(w, text=label).pack(anchor="w")
        box = tk.Text(w, width=48, height=height)
        box.insert("1.0", value)
        box.pack()
        return box

    daily = field("Daily, one per line: 14:00 Have you eaten?",
                  "\n".join(f"{k} {v}" for k, v in sorted(DAILY.items())), 6)
    monthly = field("Monthly: day time message, e.g. 5 09:00 Pay rent",
                    " ".join(map(str, MONTHLY)) if MONTHLY[0] else "", 1)
    city = field("City for weather (optional)", done.get("city", ""), 1)
    number = field("Number on Momo's tummy (optional)", done.get("badge", ""), 1)

    def apply():
        global CITY
        try:
            items = {}
            for line in daily.get("1.0", "end").strip().splitlines():
                when, text = line.split(maxsplit=1)
                items[dt.datetime.strptime(when, "%H:%M").strftime("%H:%M")] = text
            month = [0, "00:00", ""]
            if monthly.get("1.0", "end").strip():
                day, when, text = monthly.get("1.0", "end").strip().split(maxsplit=2)
                dt.datetime.strptime(when, "%H:%M")
                month = [int(day), when, text]
                assert 1 <= month[0] <= 31
        except (ValueError, AssertionError):
            return say("Check the format: time like 14:00, then your message.")
        DAILY.clear()
        DAILY.update(items)
        MONTHLY[:] = month
        CITY = city.get("1.0", "end").strip()
        done.update(city=CITY, badge=number.get("1.0", "end").strip()[:3])
        save()
        draw_badge()
        w.destroy()
        say("Saved on this computer only.")

    tk.Button(w, text="Save", command=apply).pack(fill="x", pady=6)

def jot(text):
    done["notepad"] = (done.get("notepad", "").rstrip("\n") + "\n" + text).lstrip("\n")
    save()
    say("Noted: " + text)

def notepad():
    w = tk.Toplevel(root)
    w.title("Momo's notepad (saves as you type)")
    box = tk.Text(w, width=48, height=16, font=("Segoe UI", 11), wrap="word")
    box.pack(padx=8, pady=8)
    box.insert("1.0", done.get("notepad", ""))

    def keep(e=None):
        done["notepad"] = box.get("1.0", "end-1c")
        save()

    box.bind("<KeyRelease>", keep)
    box.bind("<<Paste>>", lambda e: w.after(50, keep))
    box.bind("<<Cut>>", lambda e: w.after(50, keep))
    box.focus_force()

commands = run

def run(text):
    t = text.strip().rstrip(".!?")
    if not t:
        return
    at = re.match(r"remind me (every ?day )?at (\d{1,2})(?::(\d\d))? ?(am|pm)?( every ?day)? (?:to )?(.+)", t, re.I)
    if at:
        hour, minute = int(at[2]), int(at[3] or 0)
        if at[4]:
            hour = hour % 12 + (12 if at[4].lower() == "pm" else 0)
        if hour < 24 and minute < 60:
            if at[1] or at[5]:
                DAILY[f"{hour:02}:{minute:02}"] = at[6]
                save()
                return say(f"Every day at {hour:02}:{minute:02}: {at[6]}")
            when = dt.datetime.now().replace(hour=hour, minute=minute, second=0)
            if when <= dt.datetime.now():
                when += dt.timedelta(1)
            timers.append([when.timestamp(), at[6]])
            save()
            return say(f"I'll remind you {when:%d %b at %H:%M}.")
    known = re.match(r"(open |play |add |note |study|timer|focus$|stop$|today$|tomorrow$|remind me )", t, re.I)
    if known:
        commands(t)
    else:
        jot(t)                      # anything else is kept in the notepad

def set_name(name):
    done["name"] = name.strip().title()[:30]
    save()
    say(f"Nice to meet you, {done['name']}! I'll remember that.")
    celebrate()

def ask_name():
    w = tk.Toplevel(root)
    w.title("Momo")
    w.attributes("-topmost", True)
    tk.Label(w, text="Hi! I'm Momo. What's your name?", font=("Segoe Print", 11), padx=12, pady=8).pack()
    entry = tk.Entry(w, width=28, font=("Segoe UI", 12))
    entry.pack(padx=12, pady=(0, 12))

    def ok(e=None):
        if entry.get().strip():
            set_name(entry.get())
            w.destroy()

    entry.bind("<Return>", ok)
    entry.focus_force()

before_name = run

def run(text):
    m = re.match(r"(?:my name is|call me) (.+?)[.!]*$", text.strip(), re.I)
    if m:
        set_name(m[1])
    else:
        before_name(text)

if not done.get("name"):
    root.after(3000, ask_name)

study = tk.Menu(menu, tearoff=0)
for label, action in (("Study 25 min", lambda: start_timer(25)), ("Study 50 min", lambda: start_timer(50)),
                      ("Focus mode (Pomodoro)", start_focus), ("Stop timers", stop_all),
                      ("My reminders", settings), ("Plan tomorrow", planner), ("Calendar", lambda: planner(0)),
                      ("Today's summary", greet), ("Summarise copied text", lambda: clip("summary")),
                      ("Translate copied to Hindi", lambda: clip("hi")),
                      ("Translate copied to English", lambda: clip("en"))):
    study.add_command(label=label, command=action)
menu.insert_cascade(0, label="Study and plan", menu=study)
menu.insert_command(0, label="My notepad", command=notepad)
wardrobe = tk.Menu(menu, tearoff=0)
wardrobe.add_command(label="Auto (festivals)", command=lambda: set_outfit(""))
for kind in OUTFITS:
    wardrobe.add_command(label=kind.title(), command=lambda k=kind: set_outfit(k))
menu.insert_cascade(0, label="Dress up", menu=wardrobe)

# ---------- friend: love, chats, dates, favourites, games, poses ----------
dates = done.setdefault("dates", {})          # "MM-DD" -> what it is
favs = done.setdefault("favs", {})
RANDOM_LINES = {
    "compliment": ["You're doing better than you think.", "Your brain is very cute today.",
                   "I like how you keep trying."],
    "talk": ["HELLO??? Your favourite creature is waiting.", "I have done absolutely nothing today. Proud of myself.",
             "You look busy. I'll supervise.", "I have a secret. Actually, I forgot.", "I missed youuuuu!",
             "Stop working so hard. Your tiny boss demands a break.", "Small steps still count.",
             "How was your day? Type 'vent' if you want to talk.", "Did you eat something?",
             "You're ignoring me. I shall now sit dramatically."]}
hold, hold_until, lie_until, chase_until, angry_until = "", 0.0, 0.0, 0.0, 0.0
next_talk, stood_since, away, hidden = time.time() + 10 * 60, 0.0, False, []

def carry(item, seconds=8):
    global hold, hold_until
    hold, hold_until = item, time.time() + seconds

def love():
    carry("hearts")
    say("*mwah* I love you! \u2665")

def hug():
    carry("heart")
    say("Come here... big virtual hug!")

def lie():
    global lie_until
    lie_until = time.time() + 20

def jump():
    x, y = root.winfo_x(), root.winfo_y()
    move([(x, y - int(60 * math.sin(math.pi * i / 6))) for i in range(7)] * 2)

def fall():
    x, y = root.winfo_x(), root.winfo_y()
    if move([(x, y + i * i * 3) for i in range(8)] + [(x, y + 147)] * 10 + [(x, y)]):
        say("Aaaaa! I fell. Very dramatically.")

def peek():
    x, y = root.winfo_x(), root.winfo_y()
    edge = root.winfo_screenwidth()
    low = root.winfo_screenheight() - H
    if move([(edge - 60, low)] * 30 + [(x, y)]):
        say("Peekaboo!")

def follow_me():
    global chase_until, follow
    chase_until, follow = time.time() + 30, False
    say("Coming! I'll follow you for a bit.")

def angry():
    global angry_until
    angry_until = time.time() + 3
    say("Hmph! *stomp stomp*")

def vent():                                   # nothing typed here is saved or sent
    w = tk.Toplevel(root)
    w.title("I'm listening (nothing here is saved)")
    w.attributes("-topmost", True)
    box = tk.Text(w, width=46, height=9, wrap="word", font=("Segoe UI", 11))
    box.pack(padx=8, pady=8)

    def heard():
        text = box.get("1.0", "end").lower()
        w.destroy()
        if re.search(r"suicid|kill myself|want to die|self.?harm|hurt myself|marna|jeena nahi", text):
            window("Momo", "I'm really glad you told me. You deserve help from a person right now.\n"
                   "In India call Tele-MANAS 14416, or 112 in an emergency.\n"
                   "Please also tell someone you trust and stay with them.")
        else:
            carry("heart")
            say("I heard you. That sounds like a lot. I'm right here.")

    tk.Button(w, text="Done", command=heard).pack(pady=(0, 8))
    box.focus_force()

def play_rps():
    w = tk.Toplevel(root)
    w.title("Rock, paper, scissors")
    w.attributes("-topmost", True)
    result = tk.Label(w, text="Pick one!", font=("Segoe Print", 11), width=34)
    result.pack(pady=8)
    options = ["Rock", "Paper", "Scissors"]

    def pick(mine):
        his = random.choice(options)
        gap = (options.index(mine) - options.index(his)) % 3
        result.config(text=f"I chose {his}. " + ("Draw!", "You win!", "I win!")[gap])

    for name in options:
        tk.Button(w, text=name, width=9, command=lambda n=name: pick(n)).pack(side="left", padx=4, pady=8)

def remember_date(day, month, label):
    try:
        when = dt.datetime.strptime(f"{day} {month[:3]} 2028", "%d %b %Y")
    except ValueError:
        return say("Try it like: my birthday is 5 March")
    dates[f"{when:%m-%d}"] = label
    save()
    say(f"I'll remember {label} on {when:%d %B}.")

older_run = run
ACTIONS = {"sit": lambda: set_posture("sit"), "baitho": lambda: set_posture("sit"),
           "stand": lambda: set_posture("stand"), "khade ho": lambda: set_posture("stand"),
           "lie down": lie, "jump": jump, "fall": fall, "peek": peek, "run": lambda: stroll(),
           "walk": lambda: stroll(), "follow me": follow_me, "hug": hug, "kiss": love,
           "i love you": love, "love you": love, "angry": angry, "vent": vent, "game": play_rps,
           "compliment": lambda: say(random.choice(RANDOM_LINES["compliment"])),
           "flower": lambda: carry("flower", 20), "book": lambda: carry("book", 20),
           "dance": lambda: celebrate(), "joke": joke}

def run(text):
    t = text.strip().rstrip(".!?")
    low = t.lower()
    day = re.match(r"(?:my )?(birthday) is (\d{1,2}) ([a-z]{3,})$", low)
    other = re.match(r"remember (\d{1,2}) ([a-z]{3,}) (.+)$", t, re.I)
    fav = re.match(r"my fav(?:ou?rite)? (.+?) is (.+)$", t, re.I)
    ask = re.match(r"what(?:'s| is) my fav(?:ou?rite)? (.+)$", low)
    if low in ACTIONS:
        ACTIONS[low]()
    elif day:
        remember_date(day[2], day[3], "your birthday")
    elif other:
        remember_date(other[1], other[2], other[3])
    elif fav:
        favs[fav[1].lower()] = fav[2]
        save()
        say(f"Your favourite {fav[1]} is {fav[2]}. Got it!")
    elif ask:
        say(favs.get(ask[1], "You haven't told me yet!"))
    else:
        older_run(text)

def idle_seconds():
    try:
        info = (ctypes.c_uint * 2)(8, 0)
        ctypes.windll.user32.GetLastInputInfo(ctypes.byref(info))
        return float(((ctypes.windll.kernel32.GetTickCount() - info[1]) & 0xFFFFFFFF) / 1000)
    except Exception:
        return 0

def heart(x, y, size=14):
    c.create_text(x, y, text="\u2665", fill="#FF4F7B", font=("Segoe UI", -size), tags="friend")

def friend(now):
    global next_talk, stood_since, away, hidden, follow, hold
    for item in hidden:                        # undo the lying-down pose
        c.itemconfigure(item, state="normal")
    hidden = []
    c.delete("friend")

    idle = idle_seconds()
    if idle > 10 * 60:
        away = True
    elif away and idle < 5:
        away = False
        carry("hearts")
        say("YOU'RE BACK! I missed youuuuu!")
        jump()
    if now >= next_talk and not away and not bubble and not focus:
        next_talk = now + random.uniform(20, 35) * 60
        say(random.choice(RANDOM_LINES["talk"]))
        random.choice((jump, peek, lie, lambda: carry("flower"), lambda: None))()

    # standing for a while: go and sit on the edge of the app you're using
    if posture != "stand" or walking or path:
        stood_since = 0.0
    elif not stood_since:
        stood_since = now
    elif now - stood_since > 45:
        follow = True
        set_posture("sit")

    if now < chase_until and not path:
        x, y = root.winfo_x(), root.winfo_y()
        dx, dy = root.winfo_pointerx() - W - x, root.winfo_pointery() - H // 2 - y
        root.geometry(f"+{x + max(-9, min(9, dx))}+{y + max(-9, min(9, dy))}")

    label = dates.get(f"{dt.date.today():%m-%d}")
    if label and done.get("date_wished") != str(dt.date.today()) and not bubble:
        done["date_wished"] = str(dt.date.today())
        save()
        carry("hearts", 20)
        say(f"Today is {label}! \U0001F389")

    if now < hold_until:
        if hold == "hearts":
            for i in range(4):
                heart(20 + i * 33, 100 - (frame * 4 + i * 23) % 90)
        elif hold == "heart":
            heart(70, 118, 34)
        elif hold == "flower":
            c.create_line(100, 116, 108, 90, width=3, fill="#2BB673", tags="friend")
            c.create_text(108, 88, text="\u273f", fill="#FF6F91", font=("Segoe UI", -20), tags="friend")
        elif hold == "book":
            c.create_rectangle(48, 108, 92, 132, fill="#7FA7F0", outline=INK, width=2, tags="friend")
            c.create_line(70, 108, 70, 132, width=2, fill=INK, tags="friend")
    if now < angry_until:
        c.create_line(42, 50, 62, 58, width=3, fill=INK, tags="friend")
        c.create_line(78, 58, 98, 50, width=3, fill=INK, tags="friend")
        c.create_text(120, 30, text="\U0001F4A2", fill="#E5484D", font=("Segoe UI", -16), tags="friend")

    if now < lie_until and not path:
        hidden = [i for i in c.find_all() if c.itemcget(i, "state") != "hidden"]
        for item in hidden:
            c.itemconfigure(item, state="hidden")
        def oval(box, fill):
            c.create_oval(*box, fill=fill, outline=INK, width=3, tags="friend")
        oval((60, 122, 124, 156), "#26242B")
        oval((110, 140, 136, 158), "#E8A598")
        oval((10, 92, 30, 112), BODY)
        oval((4, 98, 82, 158), BODY)
        for x in (28, 56):
            c.create_line(x - 7, 126, x, 131, x + 7, 126, smooth=True, width=3, fill=INK, tags="friend")
        c.create_text(100, 100, text="z Z", fill=INK, font=("Segoe Print", -14, "bold"), tags="friend")

fun = tk.Menu(menu, tearoff=0)
for label, action in (("Blow a kiss", love), ("Hug me", hug), ("Listen to me", vent),
                      ("Compliment me", ACTIONS["compliment"]), ("Play a game", play_rps),
                      ("Follow my cursor", follow_me), ("Peek", peek), ("Lie down", lie),
                      ("Jump", jump), ("Fall", fall), ("Get angry", angry),
                      ("Hold a flower", ACTIONS["flower"]), ("Read a book", ACTIONS["book"])):
    fun.add_command(label=label, command=action)
menu.insert_cascade(0, label="With me", menu=fun)

spoken = run

def run(text):
    t = re.sub(r"^(?:(?:hey|hi|ok|okay)[, ]+)?(?:momo[, ]+)?(?:(?:please|can you)[, ]+)?(?=open |play )", "",
               text.strip().rstrip(".!?, "), flags=re.I)
    spoken(t)

# ---------- wake word: "Hi Momo" (Windows speech recognition, nothing recorded) ----------
import atexit
WAKES = ["hi momo", "hey momo"]
VOICE = ["open claude", "open chat gpt", "open chrome", "open notepad", "open youtube", "open calculator",
         "open whatsapp", "sit", "stand", "jump", "dance", "hug", "lie down", "follow me", "joke"]
heard, listener, awake_until = [], None, 0.0

def listen_script():
    phrases = WAKES + VOICE + [f"{w} {v}" for w in WAKES for v in VOICE]
    listed = ",".join(f"'{p}'" for p in phrases)
    return ("Add-Type -AssemblyName System.Speech;"
            "$r=New-Object System.Speech.Recognition.SpeechRecognitionEngine;"
            f"$c=New-Object System.Speech.Recognition.Choices(,[string[]]@({listed}));"
            "$g=New-Object System.Speech.Recognition.GrammarBuilder; $g.Culture=$r.RecognizerInfo.Culture; $g.Append($c);"
            "$r.LoadGrammar((New-Object System.Speech.Recognition.Grammar($g)));"
            "$r.SetInputToDefaultAudioDevice(); [Console]::Out.WriteLine('ready');"
            f"while(Get-Process -Id {os.getpid()} -ErrorAction SilentlyContinue)"       # stop with Momo
            "{$x=$r.Recognize([TimeSpan]::FromSeconds(4));"
            "if($x -and $x.Confidence -gt 0.7){[Console]::Out.WriteLine($x.Text)}}")

def stop_listening():
    global listener
    if listener:
        listener.kill()
        listener = None

def start_listening():
    global listener
    stop_listening()
    try:
        listener = p = subprocess.Popen(["powershell", "-NoProfile", "-Command", listen_script()],
                                        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                                        creationflags=0x08000000)
    except Exception:
        return say("I couldn't start listening on this PC.")

    def read():
        for line in p.stdout:
            heard.append(line.strip().lower())
        heard.append("stopped" if p is listener else "")
    threading.Thread(target=read, daemon=True).start()

def voice(now):
    global awake_until
    while heard:
        text = heard.pop(0)
        if text == "ready":
            say("I'm listening. Say 'Hi Momo'!")
            continue
        if text == "stopped":
            say("I can't listen: check your mic and Windows English speech.")
            continue
        wake_word = next((w for w in WAKES if text.startswith(w)), None)
        if wake_word:
            text = text[len(wake_word):].strip()
            wake()
            if not text:
                awake_until = now + 8
                say("Yes? I'm listening.")
                continue
        elif now > awake_until:
            continue                      # ignore everything without "Hi Momo"
        if text in VOICE:
            awake_until = 0.0
            say("Okay!")
            run(text)

listening = tk.BooleanVar(value=done.get("wake", False))

def toggle_wake():
    done["wake"] = bool(listening.get())
    save()
    start_listening() if done["wake"] else stop_listening()

menu.insert_checkbutton(0, label="Wake word (Hi Momo)", variable=listening, command=toggle_wake)
atexit.register(stop_listening)
if done.get("wake") is True:
    root.after(2000, start_listening)

# ---------- basic actions: stretching and studying ----------
stretch_until, arms_hidden = 0.0, []

def stretch():
    global stretch_until
    stretch_until = time.time() + 8
    say("Streeetch! Arms up with me.")

def act(now):
    global arms_hidden
    for item in arms_hidden:
        c.itemconfigure(item, state="normal")
    arms_hidden = []
    c.delete("act")
    if now < lie_until:
        return
    if now < stretch_until:
        arms_hidden = list(c.find_enclosed(29, 100, 51, 132)) + list(c.find_enclosed(89, 100, 111, 132))
        for item in arms_hidden:
            c.itemconfigure(item, state="hidden")
        c.delete("paws")
        reach = 6 if frame % 16 < 8 else 0          # reach up, relax, reach up
        for start, end in ((46, 13), (94, 127)):
            c.create_line(start, 110, end, 62 - reach * 4, width=17, fill=INK, capstyle="round", tags="act")
            c.create_line(start, 110, end, 62 - reach * 4, width=12, fill=BODY, capstyle="round", tags="act")
    elif focus and focus[0] == "focus":             # reading glasses while studying
        for x in (52, 88):
            c.create_oval(x - 13, 55, x + 13, 81, outline=INK, width=2, tags="act")
        c.create_line(65, 66, 75, 66, width=2, fill=INK, tags="act")

ACTIONS.update({"stretch": stretch, "study": start_focus})
fun.add_command(label="Stretch", command=stretch)
fun.add_command(label="Study with me", command=start_focus)

# ---------- clothes: full outfits for the Dress up menu ----------
CLOTHES = {"black A jacket": "#26242B", "orange hoodie": "#F28C28", "striped shirt": "#FFFFFF",
           "bell sleeve sweater": "#F6C944", "green hoodie": "#3E9B63", "bear pyjamas": "#8FB8EE"}
old_wear = wear

def wear(kind):
    if kind not in CLOTHES:
        return old_wear(kind)
    colour = CLOTHES[kind]
    def piece(points, fill, **extra):
        c.create_polygon(*points, fill=fill, outline=INK, width=2, tags="more", **extra)
    def line(points, width, fill):
        c.create_line(*points, width=width, fill=fill, capstyle="round", tags="more")
    piece((44, 106, 56, 111, 70, 113, 84, 111, 96, 106, 100, 126, 94, 137, 70, 141, 46, 137, 40, 126), colour)
    if kind == "striped shirt":
        for x in (52, 61, 70, 79, 88):
            line((x, 115, x, 137), 4, "#2E8B57")
        piece((60, 112, 70, 121, 80, 112), "white")
    elif kind.endswith("hoodie"):
        piece((54, 127, 86, 127, 91, 138, 49, 138), colour)
        for x in (64, 76):
            line((x, 113, x, 124), 2, "white")
    elif kind == "black A jacket":
        line((70, 113, 70, 139), 2, "#9A96A6")
        c.create_text(57, 127, text="A", fill="white", font=("Segoe UI", -14, "bold"), tags="more")
    elif kind == "bear pyjamas":
        for x, y in ((53, 119), (87, 119), (70, 127), (55, 134), (85, 134)):
            for dx in (-3, 3):                       # tiny bear: two ears and a face
                c.create_oval(x + dx - 2, y - 5, x + dx + 2, y - 1, fill="white", outline="", tags="more")
            c.create_oval(x - 4, y - 4, x + 4, y + 4, fill="white", outline="", tags="more")
            for dx in (-1.5, 1.5):
                c.create_oval(x + dx - 0.7, y - 1, x + dx + 0.7, y + 0.5, fill=INK, outline="", tags="more")
    if time.time() < globals().get("stretch_until", 0):
        return                                       # raised arms are drawn elsewhere
    c.delete("paws")
    for side, shoulder, hand in ((-1, 45, 38), (1, 95, 102)):
        line((shoulder, 112, hand, 123), 15, INK)
        line((shoulder, 112, hand, 123), 11, colour)
        if kind == "bell sleeve sweater":            # sleeve flares out at the wrist
            piece((hand - 4, 117, hand + 5, 119, hand + 10 * side + 6, 130, hand + 10 * side - 7, 129), colour)
        c.create_oval(hand - 6, 123, hand + 6, 135, fill=BODY, outline=INK, width=2, tags="more")

for name in CLOTHES:
    wardrobe.add_command(label=name.capitalize() if "A" not in name else "Black A jacket",
                         command=lambda k=name: set_outfit(k))

# ---------- optional specs: on/off, worn with any outfit ----------
old_dress = dress
specs_on = tk.BooleanVar(value=bool(done.get("specs")))

def dress(d, now):
    old_dress(d, now)
    if done.get("specs"):
        wear("glasses")

def toggle_specs():
    done["specs"] = specs_on.get()
    save()

wardrobe.add_separator()
wardrobe.add_checkbutton(label="Specs (optional)", variable=specs_on, command=toggle_specs)

# ---------- four extra outfits (added; the original ones are unchanged) ----------
NEW_OUTFITS = {"bright orange hood": "#FF6A00", "white night suit": "#FFFFFF",
               "dark green hoodie": "#1B5E3A", "baggy jacket and pants": "#26242B"}
CLOTHES.update(NEW_OUTFITS)
first_wear = wear

def pants(colour, width):              # follows his feet, so it swings with them
    feet = [c.coords(i) for i in c.find_withtag("legs") if c.itemcget(i, "fill") == "#E8A598"]
    for x0, y0, x1, y1 in feet:
        fx, fy = (x0 + x1) / 2, (y0 + y1) / 2
        hip = 58 if fx < 70 else 82
        for w, col in ((width, INK), (width - 4, colour)):
            c.create_line(hip, 134, fx, fy - 5, width=w, fill=col, capstyle="round", tags="more")
        c.create_oval(x0, y0 + 6, x1, y1, fill="#E8A598", outline=INK, width=2, tags="more")

def hood(colour):
    for x in (27, 113):                # hood ears
        c.create_oval(x - 15, 18, x + 15, 48, fill=colour, outline=INK, width=3, tags="more")
    ring = []
    for cx, cy, rx, ry, way in ((70, 66, 62, 49, 1), (70, 72, 45, 35, -1)):
        for i in range(73):
            a = way * i * math.pi / 36 - math.pi / 2
            ring += [cx + rx * math.cos(a), cy + ry * math.sin(a)]
    c.create_polygon(*ring, fill=colour, outline="", tags="more")
    c.create_oval(8, 17, 132, 115, outline=INK, width=3, tags="more")
    c.create_oval(25, 37, 115, 107, outline=INK, width=3, tags="more")
    c.create_line(70, 24, 70, 17, width=3, fill=INK, tags="more")
    c.create_polygon(70, 22, 55, 10, 62, 2, 70, 9, 78, 2, 85, 10, smooth=True,
                     fill="#FF9FB2", outline=INK, width=2, tags="more")
    c.create_polygon(99, 42, 102, 33, 109, 30, 112, 25, 115, 30, 122, 33, 125, 42, 112, 46,
                     smooth=True, fill="#FFF3DE", outline=INK, width=2, tags="more")
    for x in (108, 116):
        c.create_oval(x - 1.5, 36.5, x + 1.5, 39.5, fill="#4A4266", outline="", tags="more")

def night_details():
    c.create_line(70, 115, 70, 139, width=3, fill="#FF9FB2", tags="more")
    for x, y, col in ((53, 125, "#6FA8EE"), (87, 125, "#FF8FB0"),
                      (58, 135, "#FF8FB0"), (82, 135, "#6FA8EE")):
        for d in (-2.4, 2.4):          # little bears
            c.create_oval(x + d - 1.6, y - 4.2, x + d + 1.6, y - 1, fill=col, outline="", tags="more")
        c.create_oval(x - 3.2, y - 3.2, x + 3.2, y + 3.2, fill=col, outline="", tags="more")
        for d in (-1.2, 1.2):
            c.create_oval(x + d - 0.6, y - 0.8, x + d + 0.6, y + 0.4, fill=INK, outline="", tags="more")
    for side in (55, 85):              # collar
        c.create_polygon(70, 119, side, 110, side + (3 if side < 70 else -3), 121,
                         fill="#FF9FB2", outline=INK, width=2, tags="more")
    for y in (123, 130, 137):
        c.create_oval(68, y - 2, 72, y + 2, fill="#6FA8EE", outline=INK, tags="more")

def baggy_set():
    colour = NEW_OUTFITS["baggy jacket and pants"]
    pants("#4A4A50", 27)
    c.create_polygon(42, 106, 56, 111, 70, 113, 84, 111, 98, 106, 108, 124, 104, 132, 70, 135,
                     36, 132, 32, 124, fill=colour, outline=INK, width=2, tags="more")
    c.create_line(70, 113, 70, 133, width=2, fill="#9A96A6", tags="more")
    c.create_text(57, 126, text="A", fill="white", font=("Segoe UI", -15, "bold"), tags="more")
    if time.time() < globals().get("stretch_until", 0):
        return
    c.delete("paws")
    for shoulder, hand in ((44, 33), (96, 107)):
        for w, col in ((20, INK), (16, colour)):
            c.create_line(shoulder, 113, hand, 120, width=w, fill=col, capstyle="round", tags="more")
        c.create_oval(hand - 6, 122, hand + 6, 134, fill=BODY, outline=INK, width=2, tags="more")

def wear(kind):
    if kind == "baggy jacket and pants":
        return baggy_set()
    if kind == "white night suit":
        pants("#FFFFFF", 19)
    first_wear(kind)
    if kind == "white night suit":
        night_details()
    if kind == "bright orange hood":
        first_hoodie_details(NEW_OUTFITS[kind])
        hood(NEW_OUTFITS[kind])

def first_hoodie_details(colour):      # front pocket and drawstrings
    c.create_polygon(54, 127, 86, 127, 91, 138, 49, 138, fill=colour, outline=INK, width=2, tags="more")
    for x in (64, 76):
        c.create_line(x, 113, x, 124, width=2, fill="white", tags="more")

for name in NEW_OUTFITS:
    wardrobe.add_command(label=name.capitalize(), command=lambda k=name: set_outfit(k))

# ---------- keep six outfits: hats and festival extras stay as they are ----------
SWAPS = {"black A jacket": "baggy jacket and pants", "orange hoodie": "bright orange hood",
         "green hoodie": "dark green hoodie", "bear pyjamas": "white night suit"}
for label in ("Black A jacket", "Orange hoodie", "Green hoodie", "Bear pyjamas"):
    wardrobe.delete(label)             # hides it from the Dress up menu only
six_wear = wear

def wear(kind):                        # an old saved choice shows its new version
    six_wear(SWAPS.get(kind, kind))

# ---------- striped shirt, a little baggy ----------
shirt_wear = wear

def baggy_shirt():
    c.create_polygon(43, 106, 56, 111, 70, 113, 84, 111, 97, 106, 106, 126, 102, 137, 70, 141,
                     38, 137, 34, 126, fill="#FFFFFF", outline=INK, width=2, tags="more")
    for x in (46, 58, 70, 82, 94):
        c.create_line(x, 116, x, 136, width=4, fill="#2E8B57", capstyle="round", tags="more")
    c.create_polygon(60, 112, 70, 121, 80, 112, fill="white", outline=INK, width=2, tags="more")
    if time.time() < globals().get("stretch_until", 0):
        return
    c.delete("paws")
    for shoulder, hand in ((44, 34), (96, 106)):
        for w, col in ((19, INK), (15, "#FFFFFF")):
            c.create_line(shoulder, 113, hand, 122, width=w, fill=col, capstyle="round", tags="more")
        c.create_oval(hand - 6, 124, hand + 6, 136, fill=BODY, outline=INK, width=2, tags="more")

def wear(kind):
    if kind == "striped shirt":
        return baggy_shirt()
    shirt_wear(kind)

# ---------- striped shirt: a little baggy, with pants and a collar ----------
collar_wear = wear

def collar_shirt():
    pants("#4A4A50", 27)
    c.create_polygon(42, 106, 56, 111, 70, 113, 84, 111, 98, 106, 108, 124, 104, 132, 70, 135,
                     36, 132, 32, 124, fill="white", outline=INK, width=2, tags="more")
    for x in (46, 58, 70, 82, 94):
        c.create_line(x, 116, x, 131, width=4, fill="#2E8B57", capstyle="round", tags="more")
    for side in (50, 90):              # collar
        c.create_polygon(70, 113, side, 111, side + (7 if side < 70 else -7), 127,
                         fill="#BFE3CE", outline=INK, width=2, tags="more")
    if time.time() < globals().get("stretch_until", 0):
        return
    c.delete("paws")
    for shoulder, hand in ((44, 33), (96, 107)):
        for w, col in ((20, INK), (16, "white")):
            c.create_line(shoulder, 113, hand, 120, width=w, fill=col, capstyle="round", tags="more")
        c.create_line((shoulder + hand) / 2, 111, (shoulder + hand) / 2, 122, width=3,
                      fill="#2E8B57", capstyle="round", tags="more")
        c.create_oval(hand - 6, 122, hand + 6, 134, fill=BODY, outline=INK, width=2, tags="more")

def wear(kind):
    if kind == "striped shirt":
        return collar_shirt()
    collar_wear(kind)

root.bind_all("<Button>", wake, add="+")
menu.insert_command(0, label="What time is it?", command=lambda: queue.append((time_now(), False)))
# ---------- eyes follow the cursor while "Follow my cursor" is on ----------
EYES = [i for i in c.find_all() if c.type(i) == "oval" and c.coords(i)[0] < 100
        and 55 < c.coords(i)[1] and c.coords(i)[3] <= 79
        and c.itemcget(i, "fill") in ("#4A4266", "white")]
eye_at = (0, 0)

def look():
    global eye_at
    want = (0, 0)                  # normal eyes when off, blinking, smiling or asleep
    if time.time() < chase_until and not (asleep or c.find_withtag("lid") or c.find_withtag("smile")):
        dx = root.winfo_pointerx() - (root.winfo_x() + W // 2)
        dy = root.winfo_pointery() - (root.winfo_y() + 68)
        far = max(math.hypot(dx, dy), 60)          # small moves when the cursor is very close
        want = (round(5 * dx / far), round(4 * dy / far))
    for item in EYES:
        c.move(item, want[0] - eye_at[0], want[1] - eye_at[1])
    eye_at = want
    root.after(50, look)

look()
# ---------- size: a little smaller to a little bigger ----------
SIZES = {"Small": 0.8, "A little small": 0.9, "Normal": 1.0, "A little big": 1.15, "Big": 1.3}
scale = 1.0
plain_create, plain_coords, plain_move, plain_enclosed = c._create, c.coords, c.move, c.find_enclosed
FONTS = {i: root.tk.splitlist(c.itemcget(i, "font")) for i in c.find_all() if c.type(i) == "text"}

def sized_font(font, k):
    if len(font) < 2:
        return font
    size = int(font[1])
    return (font[0], int(math.copysign(max(1, round(abs(size) * k)), size))) + tuple(font[2:])

def scaled_create(kind, args, kw):
    pts = [float(v) * scale for v in tk._flatten(args)]
    if kind != "text":
        kw["width"] = float(kw.get("width", 1)) * scale
    elif "font" in kw:
        base = tuple(kw["font"])
        kw["font"] = sized_font(base, scale)
    item = plain_create(kind, pts, kw)
    if kind == "text" and "font" in kw:
        FONTS[item] = base
    return item

c._create = scaled_create
c.coords = lambda item, *a: [v / scale for v in plain_coords(item)] if not a else plain_coords(item, *[v * scale for v in a])
c.move = lambda item, dx, dy: plain_move(item, dx * scale, dy * scale)
c.find_enclosed = lambda *box: plain_enclosed(*[v * scale for v in box])

def set_size(name):
    global scale, W, H
    new = SIZES.get(name, 1.0)
    ratio = new / scale
    alive = set(c.find_all())
    for item in alive:
        if c.type(item) != "text":
            c.itemconfigure(item, width=float(c.itemcget(item, "width")) * ratio)
    for item in list(FONTS):
        if item in alive:
            c.itemconfigure(item, font=sized_font(FONTS[item], new))
        else:
            del FONTS[item]
    c.scale("all", 0, 0, ratio, ratio)
    scale, W, H = new, round(140 * new), round(160 * new)
    POSTURE_OFFSET["sit"] = round(34 * new)
    c.config(width=W, height=H)
    root.geometry(f"{W}x{H}")
    done["size"] = name
    save()

# ---------- faces: expressions he pulls now and then ----------
FACES = ["happy", "surprised", "wink", "tongue", "love", "thinking"]
face, face_until, next_face = "happy", 0.0, time.time() + 10

def express(name, seconds=4):
    global face, face_until
    face, face_until = name, time.time() + seconds

def draw_face():
    def cover(box):
        c.create_oval(*box, fill=BODY, outline="", tags="face")
    def curve(*pts):
        c.create_line(*pts, smooth=True, width=3, fill=INK, tags="face")
    if face in ("happy", "love", "wink"):
        for x in ((52, 88) if face != "wink" else (88,)):
            cover((x - 10, 56, x + 10, 80))
            if face == "love":
                c.create_text(x, 68, text="\u2665", fill="#FF4F7B", font=("Segoe UI", -22), tags="face")
            elif face == "happy":
                curve(x - 8, 70, x, 61, x + 8, 70)
            else:
                curve(x - 8, 68, x, 71, x + 8, 68)
    cover((59, 84, 81, 98))
    if face == "surprised":
        c.create_oval(65, 86, 75, 98, fill="#FF9FB2", outline=INK, width=2, tags="face")
        for x in (52, 88):
            curve(x - 8, 52, x, 47, x + 8, 52)
    elif face == "thinking":
        curve(63, 92, 70, 90, 78, 89)
        curve(44, 53, 52, 51, 60, 53)
        curve(80, 50, 88, 45, 96, 50)
    elif face == "tongue":
        c.create_oval(68, 88, 79, 100, fill="#FF7D97", outline=INK, width=2, tags="face")
        curve(61, 87, 70, 92, 79, 87)
    else:
        c.create_arc(60, 76, 80, 96, start=180, extent=180, fill="#FF9FB2", outline=INK, width=2, tags="face")

# ---------- typing along (only notices that a key is down, never which one is saved) ----------
TYPING_KEYS = [8, 13, 32, *range(48, 91), *range(96, 112), *range(186, 193), *range(219, 223)]
type_until = 0.0

def watch_keys():
    global type_until
    hits = [user32.GetAsyncKeyState(k) & 0x8001 for k in TYPING_KEYS]   # read all, so none linger
    if any(hits):
        type_until = time.time() + 1.5
    root.after(50, watch_keys)

def draw_laptop():
    c.delete("paws")
    c.create_rectangle(46, 112, 94, 138, fill="#B9B6C9", outline=INK, width=2, tags="typing")
    c.create_text(70, 125, text="\u2665", fill="#FF6F91", font=("Segoe UI", -13), tags="typing")
    c.create_rectangle(30, 138, 110, 146, fill="#8E8AA3", outline=INK, width=2, tags="typing")
    for x, up in ((38, frame % 2), (102, (frame + 1) % 2)):     # paws take turns
        y = 134 - up * 7
        c.create_oval(x - 9, y - 6, x + 9, y + 7, fill=BODY, outline=INK, width=2, tags="typing")

# ---------- roaming: hops around the screen while you work ----------
roaming = tk.BooleanVar(value=done.get("roam", True))
next_roam, held = time.time() + 15, False

def toggle_roam():
    global follow, next_roam
    done["roam"] = bool(roaming.get())
    save()
    follow, next_roam = not done["roam"], time.time() + 1

def hold_him(e):
    global held
    held = True

def drop_him(e):
    global held, next_roam
    held, next_roam = False, time.time() + 60      # stay where you put him for a minute

def roam(now):
    global next_roam, next_face, follow
    busy = (path or walking or dancing or held or asleep or now < type_until or now < lie_until
            or now < chase_until or (bubble and bubble.ask))
    working = idle_seconds() < 90
    if working and now >= next_face:
        next_face = now + random.uniform(20, 40)
        express(random.choice(FACES))
    if not done.get("roam", True) or busy or not working or now < next_roam:
        return
    next_roam = now + random.uniform(15, 40)
    x, y = root.winfo_x(), root.winfo_y()
    tx = random.randint(0, max(0, root.winfo_screenwidth() - W))
    ty = random.randint(0, max(0, root.winfo_screenheight() - H - 50))
    steps = max(10, int(math.hypot(tx - x, ty - y) / 18))
    follow = False
    move([(x + (tx - x) * i // steps,
           max(0, y + (ty - y) * i // steps - int(14 * abs(math.sin(i * math.pi / 4)))))
          for i in range(1, steps + 1)] + [(tx, ty)])
    express(random.choice(FACES), steps / 10 + 3)

calm_animate = animate

def animate():
    global follow, stood_since, path
    now = time.time()
    if done.get("roam", True):
        follow, stood_since = False, 0.0       # don't snap back to the window edge
    if now < type_until and path and not dancing:
        path = []                              # stop hopping while you type
    calm_animate()
    c.delete("face")
    c.delete("typing")
    if done.get("outfit") == "none":           # after a reset, no confetti either
        for item in c.find_withtag("more"):
            if c.type(item) == "rectangle" and c.itemcget(item, "fill") in ("#FF6F91", "#FFD166", "#7FD6C2"):
                c.delete(item)
    roam(now)
    if now < lie_until:
        return
    if (now < face_until and now >= chase_until and now >= angry_until and not asleep
            and not c.find_withtag("lid") and not c.find_withtag("smile")):
        draw_face()
    if now < type_until and now >= stretch_until:
        draw_laptop()

# ---------- tic tac toe: you are X, Momo is O ----------
LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
ttt = None

def winner(b):
    return next((b[x] for x, y, z in LINES if b[x] and b[x] == b[y] == b[z]), None)

def momo_pick(b):
    free = [i for i in range(9) if not b[i]]
    for mark, care_about_it in (("O", 1.0), ("X", 0.8)):     # win, else usually block you
        for i in free:
            trial = b[:]
            trial[i] = mark
            if winner(trial) == mark and random.random() < care_about_it:
                return i
    return 4 if 4 in free and random.random() < 0.6 else random.choice(free)

def tic_tac_toe():
    global ttt
    if ttt and ttt.winfo_exists():
        ttt.lift()
        return
    ttt = w = tk.Toplevel(root)
    w.title("Tic tac toe with Momo")
    w.attributes("-topmost", True)
    w.configure(bg="#FFF5F7", padx=10, pady=10)
    board, cells = [""] * 9, []
    status = tk.Label(w, text="Your turn (X)", bg="#FFF5F7", fg=INK, font=("Segoe Print", 11), width=22)
    status.grid(row=0, column=0, columnspan=3)

    def put(i, mark):
        board[i] = mark
        cells[i].config(text=mark)

    def over():
        won = winner(board)
        if not won and all(board):
            status.config(text="It's a draw!")
            express("thinking", 5)
        elif won:
            status.config(text="You win!" if won == "X" else "I win!")
            express("surprised" if won == "X" else "tongue", 5)
        else:
            return False
        return True

    def play_at(i):
        if board[i] or winner(board):
            return
        put(i, "X")
        if not over():
            put(momo_pick(board), "O")
            if not over():
                status.config(text="Your turn (X)")

    def again():
        for i in range(9):
            put(i, "")
        status.config(text="Your turn (X)")

    for i in range(9):
        b = tk.Button(w, width=4, height=2, bg=BODY, fg=INK, font=("Segoe UI", 16, "bold"),
                      command=lambda i=i: play_at(i))
        b.grid(row=1 + i // 3, column=i % 3, padx=2, pady=2)
        cells.append(b)
    tk.Button(w, text="New game", command=again, bg="#B5E8D5", relief="flat").grid(
        row=4, column=0, columnspan=3, sticky="ew", pady=(8, 0))

# ---------- reset: take off outfits and stop games, keeps your lists and diary ----------
def reset_momo():
    global hold, hold_until, lie_until, angry_until, stretch_until, chase_until, face_until
    global dancing, home, path, visitor_until, meteors, prop_win, follow, next_roam
    done["outfit"], done["specs"] = "none", False
    specs_on.set(False)
    save()
    for w in root.winfo_children():
        if isinstance(w, tk.Toplevel) and w.title() in ("Tic tac toe with Momo", "Rock, paper, scissors"):
            w.destroy()
    if prop_win:
        prop_win.destroy()
        prop_win = None
    hold, path = "", []
    hold_until = lie_until = angry_until = stretch_until = chase_until = face_until = visitor_until = 0.0
    dancing = meteors = 0
    home, follow, next_roam = None, not done.get("roam", True), time.time() + 20
    say("All fresh! Back to just me.")

ACTIONS.update({"reset": reset_momo, "tic tac toe": tic_tac_toe})
size_menu = tk.Menu(menu, tearoff=0)
size_choice = tk.StringVar(value=done.get("size", "Normal"))
for name in SIZES:
    size_menu.add_radiobutton(label=name, variable=size_choice, value=name,
                              command=lambda n=name: set_size(n))
menu.insert_command(0, label="Reset Momo", command=reset_momo)
menu.insert_cascade(0, label="Size", menu=size_menu)
menu.insert_command(0, label="Tic tac toe", command=tic_tac_toe)
menu.insert_checkbutton(0, label="Roam around my screen", variable=roaming, command=toggle_roam)
c.bind("<Button-1>", hold_him, add="+")
c.bind("<ButtonRelease-1>", drop_him, add="+")
set_size(done.get("size", "Normal"))
watch_keys()

# ---------- cursor play: watching eyes, lazy patting, rubber limbs, popcorn, hops ----------
watching_cursor = True                # eyes always follow the cursor
pat_travel, pat_last, pat_at, last_xy, ease = 0.0, 0.0, 70, None, 0.0
squish_x, squish_y, wiggle = 0.0, 0.0, 0.0
limb, rubber, pet_hidden = None, None, []
video_seen, popcorn_until, pop_start, next_video_check = 0.0, 0.0, 0.0, 0.0
moving, hop_id = False, 0
VIDEO_APPS = ("youtube", "netflix", "prime video", "hotstar", "jiocinema", "sonyliv", "zee5",
              "twitch", "vlc", "media player", "movies & tv")
# name: (where it joins the body, where the hand / foot / body / cheek rests)
LIMBS = {"left hand": ((44, 112), (36, 125)), "right hand": ((96, 112), (104, 125)),
         "left leg": ((57, 130), (55, 150)), "right leg": ((83, 130), (85, 150)),
         "body": ((70, 102), (70, 130)),
         "left cheek": ((70, 68), (70, 68)), "right cheek": ((70, 68), (70, 68))}

def look():
    global eye_at
    want = eye_at
    try:
        if asleep:
            want = (0, 0)
        elif watching_cursor:
            dx = root.winfo_pointerx() - (root.winfo_x() + W // 2)
            dy = root.winfo_pointery() - (root.winfo_y() + 68 * scale)
            far = max(math.hypot(dx, dy), 60 * scale)
            want = (round(5 * dx / far), round(4 * dy / far))
        if want != eye_at:
            for item in EYES:
                c.move(item, want[0] - eye_at[0], want[1] - eye_at[1])
            eye_at = want
    except Exception:
        pass
    root.after(50, look)

plain_express = express

def express(name, seconds=4):
    if watching_cursor and name in ("happy", "love", "wink"):   # these would cover his eyes
        name = random.choice(("surprised", "tongue", "thinking"))
    plain_express(name, seconds)

# --- patting (squishes and wiggles with your cursor movement) ---
def petting():
    return pat_travel > 55 and time.time() - pat_last < 1.2

def pat(e):
    global pat_travel, pat_last, pat_at, last_xy, squish_x, squish_y, wiggle
    now, x, y = time.time(), e.x / scale, e.y / scale
    if now - pat_last > (1.2 if petting() else 0.4):
        pat_travel, last_xy = 0.0, None
    if not petting() and y > 108:             # start on his head; after that anywhere on him
        return
    if last_xy:
        dx, dy = x - last_xy[0], y - last_xy[1]
        step = math.hypot(dx, dy)
        if step < 1:
            return
        pat_travel += step
        squish_x = max(-7.0, min(7.0, squish_x + dx * 0.25))
        squish_y = max(-6.0, min(6.0, squish_y + dy * 0.22 + abs(dx) * 0.06))
        wiggle = min(1.0, wiggle + step * 0.03)
    last_xy, pat_last, pat_at = (x, y), now, x
    wake()

def draw_lazy(k):                             # k: 0 = sitting up, 1 = fully flopped
    global squish_x, squish_y, wiggle
    def mix(a, b):
        return a + (b - a) * k
    def egg(x, y, rx, ry, fill, width=3, outline=INK):
        c.create_oval(x - rx, y - ry, x + rx, y + ry, fill=fill, outline=outline, width=width, tags="pet")
    def line(*pts, width=3, fill=INK):
        c.create_line(*pts, smooth=True, width=width, fill=fill, capstyle="round", tags="pet")
    coat = CLOTHES.get(done.get("outfit"), "#26242B")
    # springy mochi squish + happy wiggle driven by cursor movement
    sx, sy, wg = squish_x, squish_y, wiggle
    squish_x *= 0.80
    squish_y *= 0.80
    wiggle *= 0.90
    if abs(squish_x) < 0.05:
        squish_x = 0.0
    if abs(squish_y) < 0.05:
        squish_y = 0.0
    if wiggle < 0.02:
        wiggle = 0.0
    jiggle = math.sin(frame * 1.45) * 4.5 * wg * k
    bounce = abs(math.sin(frame * 1.1)) * 2.5 * wg * k
    breathe, kick = 2 * math.sin(frame * 0.35), math.sin(frame * (0.5 + 0.35 * wg))
    lean = max(-6, min(6, (pat_at - 70) / 6)) * k       # he nuzzles into your cursor
    for side, lift in ((0, max(0, kick)), (1, max(0, -kick))):          # lazy kicking feet
        fx = mix(57 + side * 26, 112 + side * 12) + jiggle * 0.3
        fy = mix(150, 150 - lift * (24 + 8 * wg) - side * 4)
        line(mix(57 + side * 26, 98), mix(130, 142), fx, fy, width=17 * scale)
        line(mix(57 + side * 26, 98), mix(130, 142), fx, fy, width=12 * scale, fill=BODY)
        egg(fx, fy, 10, 8, "#E8A598")
    bx = mix(70, 82) + sx * 0.45 * k - jiggle * 0.55
    by = mix(118, 138) - breathe / 2 + sy * 0.4 * k
    brx = max(20, mix(28, 40) + sy * 0.9 * k)
    bry = max(12, mix(22, 17) + breathe / 2 - sy * 0.7 * k)
    egg(bx, by, brx, bry, coat)
    hx = mix(70, 48) + lean + sx * 0.9 * k + jiggle
    hy = mix(68, 110) + breathe + sy * 0.65 * k - bounce
    rx = max(28, mix(54, 40) + (sy * 1.35 + abs(jiggle) * 0.35) * k)
    ry = max(20, mix(43, 31) - breathe / 2 - (sy * 1.1 + abs(jiggle) * 0.2) * k)
    for side in (-1, 1):
        egg(hx + side * rx * 0.75 + jiggle * 0.35, hy - ry * 0.7, 11, 11, BODY)
    egg(hx, hy, rx, ry, BODY)
    for side in (-1, 1):
        x = hx + side * rx * 0.34
        line(x - 7, hy + 1, x, hy - 6, x + 7, hy + 1)                   # blissful eyes
        egg(x + side * 7, hy + 10, 7, 4, "#FFADBE", 0, "")
    line(hx - 8, hy + 12, hx - 4, hy + 17, hx, hy + 13, hx + 4, hy + 17, hx + 8, hy + 12, width=2)
    egg(hx + 4, hy + 6, 1.5, 1.5, "#6B4536", 0, "")
    for x in (hx - 20, hx + 22):                                        # paws under his chin
        egg(x, mix(125, hy + ry - 2), 10, 8, BODY)
    for i in range(3):
        rise = (frame * 3 + i * 25) % 75
        c.create_text(30 + i * 40 + 5 * math.sin((frame + i * 7) * 0.3), 90 - rise, text="\u2665",
                      fill="#FF4F7B", font=("Segoe UI", -(10 + i * 2)), tags="pet")
    if frame % 40 < 24:
        c.create_text(105, 30, text="purrr~", fill="#E0527A", font=("Segoe Print", -12, "bold"), tags="pet")

# --- popcorn ---
def video_on(now):
    global video_seen, next_video_check
    if now >= next_video_check:
        next_video_check = now + 0.5
        title = ctypes.create_unicode_buffer(256)
        user32.GetWindowTextW(user32.GetForegroundWindow(), title, 256)
        name = str(title.value).lower()
        if any(a in name for a in VIDEO_APPS) and "youtube music" not in name and peak() > 0.01:
            video_seen = now
    return now < popcorn_until or now - video_seen < 8

def movie_time():
    global popcorn_until
    popcorn_until = time.time() + 30
    say("Movie time! I brought popcorn.")

def draw_popcorn(now):
    up = min(1.0, (now - pop_start) / 0.8)              # he lifts the basket into his lap
    y = 160 - 46 * up
    def egg(x, yy, r, fill, width=2):
        c.create_oval(x - r, yy - r, x + r, yy + r, fill=fill, outline=INK, width=width, tags="pet")
    for i, (px, py) in enumerate(((52, 0), (62, -5), (72, -1), (82, -6), (89, 1), (67, 2), (78, 3))):
        egg(px, y + py, 6, "#FFF1B8" if i % 2 else "#FFFBE8")
    c.create_polygon(46, y + 3, 94, y + 3, 87, y + 40, 53, y + 40, fill="white", outline=INK, width=2, tags="pet")
    for x in (54, 70, 86):
        c.create_line(x, y + 7, 70 + (x - 70) * 0.8, y + 37, width=7 * scale, fill="#E5484D", tags="pet")
    egg(48, y + 18, 8, BODY)                            # hand holding the basket
    t = (frame % 12) / 12                               # other hand: basket -> mouth -> basket
    reach = math.sin(math.pi * t) if up == 1 else 0
    hx, hy = 94 - 20 * reach, y + 16 - (y + 16 - 94) * reach
    egg(hx, hy, 8, BODY)
    if reach > 0.15 and t < 0.6:
        egg(hx - 4, hy - 6, 4, "#FFF1B8", 1)
    if 0.6 <= t < 0.95:                                 # munching
        c.create_text(112, 84, text="nom", fill=INK, font=("Segoe Print", -11, "bold"), tags="pet")
        egg(70, 90, 3 + frame % 2 * 2, "#FF9FB2")

# --- rubber band arms, legs, body and cheeks ---
def limb_at(x, y):
    if y >= 138 and 38 <= x <= 102:
        return "left leg" if x < 70 else "right leg"
    if 108 <= y <= 138:
        if 22 <= x <= 50:
            return "left hand"
        if 90 <= x <= 118:
            return "right hand"
        if 50 < x < 90:
            return "body"
    if 74 <= y <= 98:
        if 16 <= x <= 56:
            return "left cheek"
        if 84 <= x <= 124:
            return "right cheek"

def hide_limb(name):
    tx, ty = LIMBS[name][1]
    for item in c.find_all():
        box = plain_coords(item)
        if not box:
            continue
        mx, my = sum(box[0::2]) / len(box[0::2]) / scale, sum(box[1::2]) / len(box[1::2]) / scale
        tags = c.gettags(item)
        is_leg_or_pant = ("paws" not in tags) and (
            "legs" in tags or ("more" in tags and 36 <= mx <= 104 and my >= 134)
        )
        if name == "body":
            hit = is_leg_or_pant or (
                abs(mx - 70) <= 26 and 106 <= my <= 145
                and c.type(item) in ("polygon", "rectangle", "line", "oval", "text")
            )
        elif name in ("left leg", "right leg"):
            same_side = mx < 70 if name == "left leg" else mx >= 70
            hit = (is_leg_or_pant and same_side and 36 <= mx <= 104) or (
                abs(mx - tx) <= 18 and abs(my - ty) <= 20
            )
        elif name in ("left cheek", "right cheek"):
            hit = my < 100 and "legs" not in tags and "paws" not in tags
        else:
            hit = abs(mx - tx) <= 16 and abs(my - ty) <= 17
        if hit and c.itemcget(item, "state") != "hidden":
            c.itemconfigure(item, state="hidden")
            pet_hidden.append(item)

def rubber_window():
    w = tk.Toplevel(root)
    w.overrideredirect(True)
    w.attributes("-topmost", True)
    w.attributes("-transparentcolor", KEY)
    cv = tk.Canvas(w, width=900, height=900, bg=KEY, highlightthickness=0)
    cv.pack()
    jx, jy = LIMBS[limb][0]
    left, top = root.winfo_x() + int(jx * scale) - 450, root.winfo_y() + int(jy * scale) - 450
    w.geometry(f"900x900+{left}+{top}")
    return w, cv

def draw_rubber(dx, dy, word):               # dx, dy: tip position seen from the joint, in pixels
    cv = rubber[1]
    cv.delete("all")
    long = math.hypot(dx, dy)
    tx, ty = 450 + dx, 450 + dy
    nx, ny = (-dy / long, dx / long) if long else (0, 0)
    sag = math.sin(frame * 1.7) * min(8, long / 25)
    mid = (450 + dx / 2 + nx * sag, 450 + dy / 2 + ny * sag)
    if limb == "body":
        coat = CLOTHES.get(done.get("outfit"), "#26242B")
        stretch = max(0.0, dy / scale - 28)
        top_hw, bot_hw = 20 * scale, 26 * scale
        mid_hw = max(13, 24 - stretch / 22) * scale
        mx, my = 450 + dx / 2 + nx * sag * 0.6, 450 + dy / 2 + ny * sag * 0.6
        # legs stay joined right to the bottom of the elongated torso
        for lx, side in ((-13, 1), (13, -1)):
            hip_x, hip_y = tx + lx * scale, ty
            if posture == "sit":
                fx = hip_x + side * (4 + 6 * math.sin(frame * 0.3 + (0 if side > 0 else 3.14))) * scale
                fy = hip_y + 18 * scale
                cv.create_line(hip_x, hip_y, fx, fy, width=17 * scale, fill=INK, capstyle="round")
                cv.create_line(hip_x, hip_y, fx, fy, width=12 * scale, fill=BODY, capstyle="round")
                cv.create_oval(fx - 12 * scale, fy - 5 * scale, fx + 12 * scale, fy + 13 * scale,
                               fill="#E8A598", outline=INK, width=3 * scale)
                cv.create_oval(fx - 5 * scale, fy + 3 * scale, fx + 5 * scale, fy + 10 * scale,
                               fill="#FF9FB2", outline="")
            else:
                fy = hip_y + 20 * scale
                cv.create_line(hip_x, hip_y, hip_x, fy, width=19 * scale, fill=INK, capstyle="round")
                cv.create_line(hip_x, hip_y, hip_x, fy, width=13 * scale, fill="#6B5A4E", capstyle="round")
                cv.create_oval(hip_x - 12 * scale, fy - 4 * scale, hip_x + 12 * scale, fy + 10 * scale,
                               fill="#E8A598", outline=INK, width=3 * scale)
        # elongated torso overlapping hip joints smoothly, starting just under his chin
        cv.create_polygon(
            450 - top_hw, 450 + 6 * scale,
            mx - mid_hw, my,
            tx - bot_hw, ty + 2 * scale,
            tx, ty + 10 * scale,
            tx + bot_hw, ty + 2 * scale,
            mx + mid_hw, my,
            450 + top_hw, 450 + 6 * scale,
            smooth=True, fill=coat, outline=INK, width=3 * scale
        )
        r = 12 * scale
        if word:
            cv.create_text(tx + bot_hw + 48 * scale, ty, text=word, fill="#E0527A", font=("Segoe Print", 13, "bold"))
        return
    elif limb in ("left cheek", "right cheek"):
        # Natural single-piece mochi head with the pulled cheek bulging smoothly outward
        side = -1 if limb == "left cheek" else 1
        theta_c = (math.pi - 0.30) if side < 0 else 0.30
        k = scale
        cx, cy = 450, 450
        def oval(x, y, rx, ry, fill, width=3, outline=INK):
            cv.create_oval(cx + (x - rx) * k, cy + (y - ry) * k, cx + (x + rx) * k, cy + (y + ry) * k,
                           fill=fill, outline=outline, width=width * k)
        # ears & antenna heart behind the head
        pull_mag = min(1.0, long / (70 * k))
        oval(-40 + dx / k * 0.04, -30 + dy / k * 0.03, 14, 14, BODY)
        oval(40 + dx / k * 0.04, -30 + dy / k * 0.03, 14, 14, BODY)
        cv.create_line(cx, cy - 38 * k, cx, cy - 50 * k, width=3 * k, fill=INK, capstyle="round")
        cv.create_polygon(cx, cy - 46 * k, cx - 15 * k, cy - 58 * k, cx - 8 * k, cy - 66 * k,
                          cx, cy - 59 * k, cx + 8 * k, cy - 66 * k, cx + 15 * k, cy - 58 * k,
                          smooth=True, fill="#FF9FB2", outline=INK, width=2 * k)
        # single seamless pulled head contour
        pts = []
        sq = 1.0 - 0.04 * pull_mag
        for i in range(36):
            th = 2 * math.pi * i / 36
            dth = math.atan2(math.sin(th - theta_c), math.cos(th - theta_c))
            w = math.exp(-((dth / 0.52) ** 2))
            px = 54 * sq * math.cos(th) + (dx / k) * w
            py = 43 * math.sin(th) + (dy / k) * w
            pts.extend((cx + px * k, cy + py * k))
        cv.create_polygon(*pts, smooth=True, fill=BODY, outline=INK, width=3 * k)
        # tiny momo clip on right ear
        cv.create_polygon(cx + 29 * k, cy - 26 * k, cx + 32 * k, cy - 35 * k, cx + 39 * k, cy - 38 * k,
                          cx + 42 * k, cy - 43 * k, cx + 45 * k, cy - 38 * k, cx + 52 * k, cy - 35 * k,
                          cx + 55 * k, cy - 26 * k, cx + 42 * k, cy - 22 * k,
                          smooth=True, fill="#FFF3DE", outline=INK, width=2 * k)
        for ex in (38, 46):
            oval(ex, -30, 1.5, 1.5, "#4A4266", 0, "")
        # rosy cheeks (pulled side stretches smoothly with the bulge)
        blush = "#FF96AE" if long > 55 * k else "#FFADBE"
        for s in (-1, 1):
            is_pulled = s == side
            bx = s * 25 + ((dx / k) * 0.70 if is_pulled else (dx / k) * 0.03)
            by = 16 + ((dy / k) * 0.70 if is_pulled else (dy / k) * 0.02)
            brx = 8 + (min(7, long / (16 * k)) if is_pulled else 0)
            bry = 5 + (min(3, long / (35 * k)) if is_pulled else 0)
            oval(bx, by, brx, bry, blush if is_pulled else "#FFADBE", 0, "")
        # eyes stay open & follow your cursor, with subtle tug on the pulled side
        ex_off, ey_off = eye_at[0], eye_at[1]
        for s in (-1, 1):
            tug = 0.06 if s == side else 0.02
            ec_x = s * 18 + (dx / k) * tug + ex_off
            ec_y = (dy / k) * tug + ey_off
            oval(ec_x, ec_y, 8, 10, "#4A4266", 0, "")
            oval(ec_x + 3, ec_y - 4, 3, 3, "white", 0, "")
        if done.get("specs"):
            for s in (-1, 1):
                oval(s * 18, 0, 13, 13, "", 2, INK)
            cv.create_line(cx - 5 * k, cy - 2 * k, cx + 5 * k, cy - 2 * k, width=2 * k, fill=INK)
        # nose, mole, and gently tugged original smile
        nx_s, ny_s = (dx / k) * 0.06, (dy / k) * 0.04
        oval(nx_s, 11 + ny_s, 6, 4.5, "#FFC2D1", 2)
        oval(3 + nx_s, 9.5 + ny_s, 1.8, 1.8, "#6B4536", 0, "")
        mdx, mdy = (dx / k) * 0.14, (dy / k) * 0.09
        cv.create_line(cx + (-9 + mdx) * k, cy + (19 + mdy) * k,
                       cx + (-5 + mdx) * k, cy + (24 + mdy) * k,
                       cx + mdx * k, cy + (20 + mdy) * k,
                       cx + (5 + mdx) * k, cy + (24 + mdy) * k,
                       cx + (9 + mdx) * k, cy + (19 + mdy) * k,
                       smooth=True, width=2 * k, fill=INK, capstyle="round")
        if word:
            cv.create_text(cx + side * 44 * k + dx, cy + 16 * k + dy - 28 * k,
                           text=word, fill="#E0527A", font=("Segoe Print", 13, "bold"))
        return
    else:
        thick = max(5, 15 - long / (25 * scale)) * scale
        for width, colour in ((thick + 5 * scale, INK), (thick, BODY)):
            cv.create_line(450, 450, *mid, tx, ty, smooth=True, width=width, fill=colour, capstyle="round")
        r = (11 if "leg" in limb else 8) * scale
        cv.create_oval(tx - r, ty - r, tx + r, ty + r, fill="#E8A598" if "leg" in limb else BODY,
                       outline=INK, width=2)
    if word:
        cv.create_text(tx, ty - r - 14, text=word, fill="#E0527A", font=("Segoe Print", 13, "bold"))

def pull(e):
    global rubber
    jx, jy = LIMBS[limb][0]
    dx = e.x_root - (root.winfo_x() + jx * scale)
    dy = e.y_root - (root.winfo_y() + jy * scale)
    if limb == "body":
        dx = max(-90 * scale, min(90 * scale, dx * 0.45))
        dy = max(24 * scale, min(340, dy))
        k = 1.0
    elif limb in ("left cheek", "right cheek"):
        side = -1 if limb == "left cheek" else 1
        dx = e.x_root - (root.winfo_x() + (70 + side * 42) * scale)
        dy = e.y_root - (root.winfo_y() + (68 + 16) * scale)
        k = min(1, 120 * scale / max(1, math.hypot(dx, dy)))
    else:
        k = min(1, 380 / max(1, math.hypot(dx, dy)))
    rubber = rubber or rubber_window()
    long = math.hypot(dx, dy) * k
    msg = ("OW OW OWww!" if long > (95 * scale if "cheek" in limb else 300)
           else "streeetch~" if long > (40 * scale if "cheek" in limb else 120) else "")
    draw_rubber(dx * k, dy * k, msg)
    pull.tip = (dx * k, dy * k)

def snap_back(start):
    global limb, rubber, face_until
    if not rubber:
        limb = None
        return
    t = time.time() - start
    (jx, jy), (tx, ty) = LIMBS[limb]
    rx, ry = (tx - jx) * scale, (ty - jy) * scale
    wobble = math.exp(-4.5 * t) * math.cos(20 * t)
    if t < 1.0:
        draw_rubber(rx + (pull.tip[0] - rx) * wobble, ry + (pull.tip[1] - ry) * wobble, "boing!")
        root.after(20, snap_back, start)
    else:
        was = limb
        rubber[0].destroy()
        limb, rubber, face_until = None, None, 0.0
        if "cheek" in was:
            say(random.choice(("Ow ow! My cheeks aren't mochi!", "Hehe, squishy!",
                               "Boing! Stop pinching my cheeks!", "My cheeks got even rounder!")))
        else:
            say(random.choice(("Boing! I'm made of dumpling dough.", "Hehe, again!",
                               "My tummy is NOT chewing gum!" if was == "body" else "My arm is NOT a chewing gum!",
                               "I think I got taller.")))

# --- mouse buttons ---
def mouse_down(e):
    global limb, pat_travel, hang_until, hang_pinned
    if rubber:
        return
    pat_travel, hang_until, hang_pinned = 0.0, 0.0, False
    limb = None if asleep or time.time() < lie_until else limb_at(e.x / scale, e.y / scale)
    if limb:
        pull.tip = (0, 0)
        wake()
        hide_limb(limb)
        pull(e)
    else:
        press(e)
        grab_start(e)
        hold_him(e)

def mouse_drag(e):
    if limb:
        if rubber:
            pull(e)
    else:
        drag(e)
        cancel_move(e)

def mouse_up(e):
    if limb:
        if rubber:
            snap_back(time.time())
    elif not rubber:
        let_go(e)
        drop_him(e)

# --- continuous border roaming and hanging from the top edge by one hand ---
border_leg, hang_until, hang_side, next_hang = 0, 0.0, 1, time.time() + random.uniform(8, 16)
hang_pinned = False

def draw_hang(side):
    def egg(x, y, rx, ry, fill, width=3, outline=INK):
        c.create_oval(x - rx, y - ry, x + rx, y + ry, fill=fill, outline=outline, width=width, tags="pet")
    def line(*pts, width=3, fill=INK):
        c.create_line(*pts, smooth=True, width=width, fill=fill, capstyle="round", tags="pet")
    coat = CLOTHES.get(done.get("outfit"), "#26242B")
    sway = 0.13 * math.sin(frame * 0.35)
    def ox(y):
        return (y - 8) * math.sin(sway)
    hx, hy = 70 + ox(64), 64
    # hanging arm reaching up to the top screen edge
    sx, sy = 70 + ox(84) + side * 16, 84
    line(sx, sy, 70, 8, width=15 * scale, fill=INK)
    line(sx, sy, 70, 8, width=10 * scale, fill=BODY)
    egg(70, 8, 9, 7, BODY)
    # dangling legs and feet
    for lx in (-11, 11):
        kick = 4 * math.sin(frame * 0.45 + (0 if lx < 0 else 2.2))
        fx, fy = 70 + ox(142) + lx * 1.15 + kick * 0.4, 142 - abs(kick)
        line(70 + ox(116) + lx, 116, fx, fy, width=15 * scale, fill=INK)
        line(70 + ox(116) + lx, 116, fx, fy, width=10 * scale, fill=BODY)
        egg(fx, fy, 10, 8, "#E8A598")
    # free arm waving gently
    wave = 5 * math.sin(frame * 0.5)
    line(70 + ox(92) - side * 17, 92, 70 + ox(114) - side * 32, 114 + wave, width=14 * scale, fill=INK)
    line(70 + ox(92) - side * 17, 92, 70 + ox(114) - side * 32, 114 + wave, width=9 * scale, fill=BODY)
    egg(70 + ox(114) - side * 32, 114 + wave, 7, 6, BODY)
    # body
    egg(70 + ox(102), 102, 22, 19, coat)
    # ears and head
    for es in (-1, 1):
        egg(hx + es * 32, hy - 22, 10, 10, BODY)
    egg(hx, hy, 40, 32, BODY)
    # tiny momo clip
    c.create_polygon(hx + 22, hy - 18, hx + 24, hy - 26, hx + 29, hy - 28, hx + 31, hy - 32,
                     hx + 34, hy - 28, hx + 39, hy - 26, hx + 41, hy - 18, hx + 31, hy - 15,
                     smooth=True, fill="#FFF3DE", outline=INK, width=2, tags="pet")
    for cx in (hx + 28, hx + 34):
        egg(cx, hy - 22, 1.2, 1.2, "#4A4266", 0, "")
    # eyes follow your cursor while hanging
    ex, ey = eye_at[0] * 0.75, eye_at[1] * 0.75
    for es in (-1, 1):
        ecx = hx + es * 14
        egg(ecx + ex, hy + ey, 6, 7.5, "#4A4266", 0, "")
        egg(ecx + 2.2 + ex, hy - 3 + ey, 2.2, 2.2, "white", 0, "")
        egg(ecx + es * 5, hy + 11, 6.5, 4, "#FFADBE", 0, "")
    egg(hx, hy + 8, 4.5, 3.5, "#FFC2D1", 2)
    egg(hx + 2.2, hy + 6.8, 1.3, 1.3, "#6B4536", 0, "")
    line(hx - 7, hy + 15, hx - 3.5, hy + 19, hx, hy + 16, hx + 3.5, hy + 19, hx + 7, hy + 15, width=2)

def stop_roaming():
    global hop_id, moving, hang_until, hang_pinned, path, walking
    hop_id += 1
    moving, hang_until, hang_pinned, path, walking = False, 0.0, False, [], 0

def hang_top():
    global hang_pinned, hang_until, hang_side, follow, lie_until
    if hang_pinned:
        hang_pinned, hang_until = False, 0.0
        say("Whew, down again!")
        return
    wake()
    done["roam"] = False
    roaming.set(False)
    stop_roaming()
    follow, lie_until = False, 0.0
    wide = max(0, root.winfo_screenwidth() - W)
    x = max(0, min(wide, root.winfo_x()))
    root.geometry(f"+{int(x)}+0")
    hang_side = random.choice((-1, 1))
    hang_pinned, hang_until = True, float("inf")
    save()
    say("Hanging up here! Drag me down or click again.")

def toggle_roam():
    global follow, next_roam, next_hang
    done["roam"] = bool(roaming.get())
    save()
    follow = False
    if done["roam"]:
        next_roam = time.time()
        next_hang = time.time() + random.uniform(6, 12)
        roam(time.time())
    else:
        stop_roaming()

def border_tick(me):
    global moving, border_leg, hang_until, hang_side, next_hang
    if me != hop_id or not done.get("roam", True):
        moving = False
        return
    now = time.time()
    if held or limb or petting() or now < lie_until or (bubble and bubble.ask):
        root.after(50, border_tick, me)
        return
    wide = max(0, root.winfo_screenwidth() - W)
    high = max(0, root.winfo_screenheight() - H - 40)
    x, y = root.winfo_x(), root.winfo_y()
    if now < hang_until:
        root.geometry(f"+{max(0, min(wide, x))}+0")
        root.after(30, border_tick, me)
        return
    step = 4
    if border_leg == 0:                      # top edge: left -> right
        y = 0
        x += step
        if now >= next_hang and wide * 0.2 <= x <= wide * 0.8:
            hang_until = now + random.uniform(4.5, 6.5)
            hang_side = random.choice((-1, 1))
            next_hang = hang_until + random.uniform(12, 22)
        if x >= wide:
            x, border_leg = wide, 1
    elif border_leg == 1:                    # right edge: top -> bottom
        x = wide
        y += step
        if y >= high:
            y, border_leg = high, 2
    elif border_leg == 2:                    # bottom edge: right -> left
        y = high
        x -= step
        if x <= 0:
            x, border_leg = 0, 3
    else:                                    # left edge: bottom -> top
        x = 0
        y -= step
        if y <= 0:
            y, border_leg = 0, 0
    root.geometry(f"+{int(max(0, min(wide, x)))}+{int(max(0, min(high, y)))}")
    root.after(30, border_tick, me)

def roam(now):
    global next_roam, next_face, next_stroll, moving, hop_id, follow, border_leg
    if moving:
        next_stroll = max(next_stroll, now + 30)
        return
    busy = (path or walking or dancing or held or limb or petting()
            or now < max(lie_until, chase_until) or (bubble and bubble.ask))
    if not done.get("roam", True) or busy or now < next_roam:
        return
    wide = max(0, root.winfo_screenwidth() - W)
    high = max(0, root.winfo_screenheight() - H - 40)
    x, y = root.winfo_x(), root.winfo_y()
    # snap to the nearest screen edge and begin walking clockwise
    dists = [(y, 0, max(0, min(wide, x)), 0), (wide - x, 1, wide, max(0, min(high, y))),
             (high - y, 2, max(0, min(wide, x)), high), (x, 3, 0, max(0, min(high, y)))]
    _, border_leg, sx, sy = min(dists)
    root.geometry(f"+{int(sx)}+{int(sy)}")
    hop_id += 1
    follow, moving = False, True
    border_tick(hop_id)

# --- tie it all together ---
base_animate = animate

def animate():
    global ease, pop_start, loud
    for item in pet_hidden:
        c.itemconfigure(item, state="normal")
    pet_hidden.clear()
    c.delete("pet")
    base_animate()
    now = time.time()
    patting = petting()
    ease = min(1.0, ease + 0.17) if patting else max(0.0, ease - 0.25)
    video = video_on(now) and not asleep and now >= type_until and now >= lie_until
    if video:
        loud = 0                                  # no music dancing during a film
        pop_start = pop_start or now
    else:
        pop_start = 0.0
    if limb:
        hide_limb(limb)
    elif ease:
        for item in c.find_all():
            if c.itemcget(item, "state") != "hidden":
                c.itemconfigure(item, state="hidden")
                pet_hidden.append(item)
        draw_lazy(ease * ease * (3 - 2 * ease))
    elif (hang_pinned or now < hang_until) and not (asleep or now < lie_until or held):
        for item in c.find_all():
            if c.itemcget(item, "state") != "hidden":
                c.itemconfigure(item, state="hidden")
                pet_hidden.append(item)
        draw_hang(hang_side)
    elif video:
        c.delete("paws")
        draw_popcorn(now)

plain_follow_me, plain_reset = follow_me, reset_momo

def follow_me():
    global watching_cursor
    watching_cursor = True
    plain_follow_me()

def reset_momo():
    global watching_cursor, pat_travel, popcorn_until, video_seen, hop_id, moving, hang_until, hang_pinned, follow, face_until
    global squish_x, squish_y, wiggle
    watching_cursor, pat_travel, popcorn_until, video_seen, moving, hang_until, hang_pinned = True, 0.0, 0.0, 0.0, False, 0.0, False
    squish_x, squish_y, wiggle = 0.0, 0.0, 0.0
    face_until = 0.0
    done["roam"] = False
    roaming.set(False)
    stop_roaming()
    plain_reset()
    follow = False
    stats["love"] = max(stats["love"], 50)
    save()

fun.entryconfigure("Follow my cursor", command=follow_me)
fun.add_command(label="Movie time (popcorn)", command=movie_time)
fun.add_command(label="Hang from top (one hand)", command=hang_top)
menu.entryconfigure("Reset Momo", command=reset_momo)
menu.entryconfigure("Roam around my screen", command=toggle_roam)
ACTIONS.update({"reset": reset_momo, "popcorn": movie_time, "hang": hang_top, "hang from top": hang_top})
for event in ("<Button-1>", "<B1-Motion>", "<ButtonRelease-1>"):
    c.unbind(event)
c.bind("<Button-1>", mouse_down)
c.bind("<B1-Motion>", mouse_drag)
c.bind("<ButtonRelease-1>", mouse_up)
c.bind("<Motion>", pat)

# ---------- sulking and crying: pat him to make it up (anger resets smiling after 10 s) ----------
sulk, cry, cosy, joy_until, sulk_since = False, False, 0.0, 0.0, 0.0   # cosy = seconds of patting so far
ANGRY_FOR = 10.0

def start_sulk():
    global sulk, cry, cosy, joy_until, sulk_since
    sulk, cry, cosy, joy_until, sulk_since = True, False, 0.0, 0.0, time.time()
    say("Hmph. I'm not talking to you.")

def start_cry():
    global sulk, cry, cosy, joy_until, sulk_since
    sulk, cry, cosy, joy_until, sulk_since = False, True, 0.0, 0.0, 0.0
    say("*sniff* ... waaah!")

def draw_mood(now):
    def egg(x, y, rx, ry, fill, width=0, outline=""):
        c.create_oval(x - rx, y - ry, x + rx, y + ry, fill=fill, outline=outline, width=width, tags="pet")
    def line(*pts, width=3, fill=INK):
        c.create_line(*pts, smooth=True, width=width, fill=fill, capstyle="round", tags="pet")
    happy = now < joy_until
    stage = 3 if happy else 0 if cosy == 0 else 1 if cosy < 1.5 else 2
    egg(70, 91, 14, 8, BODY)                                    # cover the old mouth
    if happy or (cry and stage == 0):
        for x in (52, 88):
            egg(x, 68, 11, 12, BODY)
    if happy:
        for x in (52, 88):
            line(x - 8, 70, x, 61, x + 8, 70)
            egg(x + (-9 if x < 70 else 9), 83, 10, 6, "#FF8FAB")
        c.create_arc(57, 72, 83, 100, start=180, extent=180, fill="#FF7D97", outline=INK, width=2, tags="pet")
        for i in range(3):
            heart_y = 45 - (frame * 3 + i * 15) % 40
            c.create_text(20 + i * 50, heart_y, text="\u2665", fill="#FF4F7B", font=("Segoe UI", -15), tags="pet")
        return
    if sulk:
        if stage < 2:                                           # puffed cheeks and cross brows
            for x in (36, 104):
                egg(x, 86, 12, 10, "#FF8FAB", 2, INK)
            line(42, 50, 62, 58)
            line(78, 58, 98, 50)
        if stage == 1:                                          # one eye stays shut, one peeks
            egg(52, 68, 11, 12, BODY)
            line(44, 69, 52, 70, 60, 69)
        if stage == 0:
            line(63, 93, 70, 86, 77, 93)                        # pout
            c.create_text(120, 30, text="\U0001F4A2", fill="#E5484D", font=("Segoe UI", -16), tags="pet")
        elif stage == 1:
            line(63, 91, 70, 90, 77, 91)
        else:
            line(62, 89, 70, 94, 78, 89)                        # tiny smile he tries to hide
    else:                                                       # crying, calming as you pat
        line(43, 57, 52, 53, 60, 49)
        line(80, 49, 88, 53, 97, 57)
        if stage == 0:
            for x in (52, 88):
                line(x - 8, 66, x, 71, x + 8, 66)
            egg(70, 93, 9, 6 + frame % 4, "#FF7D97", 2, INK)    # wailing mouth
        else:
            line(63, 93, 67, 89, 70, 92, 73, 89, 77, 93)        # wobbly lip
        for x in (46, 94):
            for i in range(3 if stage == 0 else 1):
                y = 74 + (frame * 5 + i * 14) % 42
                egg(x + (-i if x < 70 else i) * 2, y, 3.5, 5.5, "#8FD3FF", 1, INK)

mood_base = animate

def animate():
    global cosy, sulk, cry, joy_until, angry_until, sulk_since, ease, next_roam, next_face, face_until, pat_travel
    now = time.time()
    if now < angry_until:                       # any "get angry" turns into a sulk
        angry_until, sulk, cry, cosy, sulk_since = 0.0, True, False, 0.0, now
    upset = sulk or cry
    if upset or now < joy_until:
        next_roam, next_face, face_until = max(next_roam, now + 3), max(next_face, now + 3), 0.0
    mood_base()
    now = time.time()
    if not (upset or now < joy_until) or limb or now < lie_until or now < hang_until or asleep:
        return
    if sulk and sulk_since and now - sulk_since >= ANGRY_FOR:
        sulk, cosy, sulk_since, joy_until, face_until, pat_travel = False, 0.0, 0.0, now + 5, 0.0, 0.0
        stats["love"] = max(stats["love"], 40)
        save()
        say("Okay okay... I'm smiling again! \u2665")
    elif upset and petting():
        cosy += 0.1
        if cosy >= 3.5:
            sulk, cry, cosy, sulk_since, joy_until, face_until, pat_travel = False, False, 0.0, 0.0, now + 5, 0.0, 0.0
            stats["love"] = max(stats["love"], 40)
            care(10)
            say("Okay okay... I'm happy now. \u2665")
    draw_mood(now)

pet_lazy = draw_lazy

def draw_lazy(k):                                # no lazy flop while he is still upset
    global ease
    if sulk or cry or time.time() < joy_until:
        ease = 0.0
        for item in pet_hidden:
            c.itemconfigure(item, state="normal")
        pet_hidden.clear()
    else:
        pet_lazy(k)

mood_reset = reset_momo

def reset_momo():
    global sulk, cry, cosy, joy_until, sulk_since
    sulk, cry, cosy, joy_until, sulk_since = False, False, 0.0, 0.0, 0.0
    mood_reset()

angry = start_sulk
fun.entryconfigure("Get angry", command=start_sulk)
fun.add_command(label="Cry", command=start_cry)
menu.entryconfigure("Reset Momo", command=reset_momo)
ACTIONS.update({"reset": reset_momo, "cry": start_cry, "angry": start_sulk})

animate()
tick()
root.mainloop()
