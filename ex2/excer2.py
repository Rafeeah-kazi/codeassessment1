import os
import random
from tkinter import *
from tkinter import messagebox, ttk

# I'ts for setting the whole page
WIDTH, HEIGHT = 640, 480 #the size of application
BASE_DIR = os.path.dirname(os.path.abspath(__file__)) #directory where this python file
JOKE_FILE = os.path.join(BASE_DIR, "resources", "randomJokes.txt") #creating path
LOADING_BLUE = "#2BBBF2" #colour

# A list of jokes 
BUILTIN_JOKES = [
    ("Why did the chicken cross the road?", "To get to the other side."),
    ("What happens if you boil a clown?", "You get a laughing stock."),
    ("Why do birds fly south?", "Because it's too far to walk."),
    ("What do you call a fly with a sore throat?", "A hoarse fly."),
    ("How do you fix a broken tomato?", "With tomato paste."),
    ("Why should you never trust stairs?", "They're always up to something."),
    ("Do you want to hear a construction joke?", "Sorry, I'm still working on it."),
]

# variables
jokes = [] #all jokes in txt file
current_joke = None
loading_progress = 0
loading_photo = None #stores images
joke_photo = None



def loadJokes():
    """Load jokes from file if present, otherwise use the built-in jokes."""
    global jokes


    jokes = []
    if os.path.exists(JOKE_FILE):
        with open(JOKE_FILE, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if "?" not in line:
                    continue
                setup, punchline = line.split("?", 1)
                if setup and punchline.strip():
                    jokes.append((setup.strip() + "?", punchline.strip()))
    if not jokes:
        jokes = list(BUILTIN_JOKES)

#select a random joke without repeating
def chooseJoke():
    """Pick a random joke, avoiding the same one twice in a row."""
    global current_joke
    choice = random.choice(jokes)
    while len(jokes) > 1 and choice == current_joke:
        choice = random.choice(jokes)
    current_joke = choice
    return choice

#find a PNG image
def findImage():
    """Find loading.png (or any .png) inside resources/ or next to this script."""
    candidates = [
        os.path.join(BASE_DIR, "resources", "loading.png"),
        os.path.join(BASE_DIR, "resources", "loading.png."),
        os.path.join(BASE_DIR, "resources", "loading.png.png"),
        os.path.join(BASE_DIR, "loading.png"),
        os.path.join(BASE_DIR, "loading.png."),
        os.path.join(BASE_DIR, "loading.png.png"),
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path

#search for any PNG image
    for folder in (os.path.join(BASE_DIR, "resources"), BASE_DIR):
        if os.path.isdir(folder):
            for name in os.listdir(folder):
                if name.lower().endswith(".png"):
                    return os.path.join(folder, name)
    return None

#Resize image to fit
def scalePhoto(raw_img, target_w, target_h):
    """Resize a Tkinter PhotoImage using built-in zoom/subsample (no PIL needed)."""
    w, h = raw_img.width(), raw_img.height()
    if w <= 0 or h <= 0:
        return raw_img

    best_num, best_den, best_err = 1, 1, float("inf")
    for num in range(1, 5):
        for den in range(1, 13):
            scaled_w = w * num / den
            scaled_h = h * num / den
            err = abs(scaled_w - target_w) + abs(scaled_h - target_h)
            if err < best_err:
                best_err = err
                best_num, best_den = num, den

    img = raw_img.zoom(best_num, best_num) if best_num > 1 else raw_img
    if best_den > 1:
        img = img.subsample(best_den, best_den)
    return img


# switch between application
def switch_to_frame(frame):
    frame.tkraise()

#Update the loading bar
def animateLoading():
    """Runs every 40 ms: fills the progress bar and changes the message."""
    global loading_progress
    loading_progress += 1
    progress_bar["value"] = loading_progress

    messages = [
        "Warming up the giggles...",
        "Polishing the punchlines...",
        "Tickling the funny bone...",
        "Almost ready!",
    ]
    loading_text.config(text=messages[min(loading_progress // 26, 3)])

    if loading_progress >= 100:
        displayJokeScreen()
    else:
        root.after(40, animateLoading)

# Display the joke screen
def displayJokeScreen():
    switch_to_frame(joke_frame)
    tellJoke()


# Display a new rondom joke
def tellJoke():
    setup, _ = chooseJoke()
    setup_label.config(text=setup)
    punchline_label.config(text="")
    punchline_button.config(state=NORMAL)
    next_button.config(state=NORMAL)
    joke_button.config(text="Alexa tell me a Joke")

#revealing answer
def showPunchline():
    if current_joke:
        punchline_label.config(text=current_joke[1])
        punchline_button.config(state=DISABLED)


def quitApp():
    if messagebox.askyesno("Quit", "Leaving already? Want to quit the app?"):
        root.destroy()


# Creating main application
root = Tk()
root.title("Alexa Tell Me a Joke!")
root.geometry(f"{WIDTH}x{HEIGHT}")
root.resizable(0, 0)

loadJokes()

container = Frame(root)
container.pack(fill=BOTH, expand=True)

# ---- loading screen
loading_frame = Frame(container)
loading_frame.place(x=0, y=0, width=WIDTH, height=HEIGHT)
loading_canvas = Canvas(loading_frame, width=WIDTH, height=HEIGHT, highlightthickness=0)
loading_canvas.pack()
loading_canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill=LOADING_BLUE, outline=LOADING_BLUE)
#loading background image
img_path = findImage()
if img_path:
    try:
        raw_photo = PhotoImage(file=img_path)
        loading_photo = scalePhoto(raw_photo, WIDTH, WIDTH * 9 // 16)
        loading_canvas.create_image(
            WIDTH // 2, (WIDTH * 9 // 16) // 2, image=loading_photo, anchor=CENTER
        )
        joke_photo = scalePhoto(raw_photo, WIDTH, HEIGHT)
    except TclError as err:
        messagebox.showerror("Image Error", f"Found {img_path}, but Tkinter could not open it:\n{err}")
else:
    messagebox.showwarning(
        "Image Not Found",
        f"Put your PNG image inside:\n{os.path.join(BASE_DIR, 'resources')}\nor next to this script:\n{BASE_DIR}",
    )


style = ttk.Style()
style.theme_use("clam")
style.configure(
    "Kids.Horizontal.TProgressbar",
    troughcolor="white",
    background="#FF595E",
    bordercolor="#7B2CBF",
    lightcolor="#FF9AA2",
    darkcolor="#FF595E",
    thickness=26,
)
progress_bar = ttk.Progressbar(
    loading_frame,
    style="Kids.Horizontal.TProgressbar",
    length=380,
    maximum=100,
    mode="determinate",
)
loading_canvas.create_window(WIDTH // 2, 400, window=progress_bar)
loading_text = Label(
    loading_frame,
    text="Loading...",
    font=("Comic Sans MS", 15, "bold"),
    bg=LOADING_BLUE,
    fg="white",
)
loading_canvas.create_window(WIDTH // 2, 443, window=loading_text)

# ---- joke screen
joke_frame = Frame(container)
joke_frame.place(x=0, y=0, width=WIDTH, height=HEIGHT)
joke_canvas = Canvas(joke_frame, width=WIDTH, height=HEIGHT, highlightthickness=0)
joke_canvas.pack()
joke_canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill=LOADING_BLUE, outline=LOADING_BLUE)

if joke_photo is not None:
    joke_canvas.create_image(WIDTH // 2, HEIGHT // 2, image=joke_photo, anchor=CENTER)

joke_canvas.create_text(
    WIDTH // 2,
    35,
    text="Alexa, Tell Me a Joke!",
    font=("Comic Sans MS", 28, "bold"),
    fill="#7B2CBF",
)

BTN = dict(font=("Comic Sans MS", 13, "bold"), fg="white", bd=0, cursor="hand2", padx=14, pady=6)

joke_button = Button(
    joke_frame,
    text="Alexa tell me a Joke",
    bg="#FF595E",
    activebackground="#e04348",
    command=tellJoke,
    **BTN,
)
joke_canvas.create_window(WIDTH // 2, 90, window=joke_button)

# speech bubble for setup + punchline
joke_canvas.create_rectangle(70, 130, 570, 300, fill="white", outline="#7B2CBF", width=4)
setup_label = Label(
    joke_frame,
    text="",
    font=("Comic Sans MS", 17, "bold"),
    bg="white",
    fg="#1982C4",
    wraplength=450,
    justify=CENTER,
)
joke_canvas.create_window(WIDTH // 2, 185, window=setup_label)
punchline_label = Label(
    joke_frame,
    text="",
    font=("Comic Sans MS", 17, "bold"),
    bg="white",
    fg="#FF595E",
    wraplength=450,
    justify=CENTER,
)
joke_canvas.create_window(WIDTH // 2, 255, window=punchline_label)

punchline_button = Button(
    joke_frame,
    text="Show Punchline",
    bg="#1982C4",
    activebackground="#136a9f",
    command=showPunchline,
    **BTN,
)
joke_canvas.create_window(210, 345, window=punchline_button)

next_button = Button(
    joke_frame,
    text="Next Joke",
    bg="#8AC926",
    activebackground="#76ad1f",
    command=tellJoke,
    **BTN,
)
joke_canvas.create_window(380, 345, window=next_button)

quit_button = Button(
    joke_frame,
    text="Quit",
    bg="#7B2CBF",
    activebackground="#621f9b",
    command=quitApp,
    **BTN,
)
joke_canvas.create_window(520, 345, window=quit_button)

# ---- start with the loading screen
switch_to_frame(loading_frame)
root.after(300, animateLoading)
root.mainloop()