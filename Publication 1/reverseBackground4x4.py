import tkinter as tk
import random
import numpy as np
from PIL import Image, ImageDraw, ImageTk

# Function to convert wavelength to RGB color
def wavelength_to_rgb(wavelength):
    gamma = 0.8
    intensity_max = 255
    factor = 0.0
    R = G = B = 0

    if 380 <= wavelength <= 440:
        R = -(wavelength - 440) / (440 - 380)
        G = 0.0
        B = 1.0
    elif 440 <= wavelength <= 490:
        R = 0.0
        G = (wavelength - 440) / (490 - 440)
        B = 1.0
    elif 490 <= wavelength <= 510:
        R = 0.0
        G = 1.0
        B = -(wavelength - 510) / (510 - 490)
    elif 510 <= wavelength <= 580:
        R = (wavelength - 510) / (580 - 510)
        G = 1.0
        B = 0.0
    elif 580 <= wavelength <= 645:
        R = 1.0
        G = -(wavelength - 645) / (645 - 580)
        B = 0.0
    elif 645 <= wavelength <= 780:
        R = 1.0
        G = 0.0
        B = 0.0
    else:
        R = G = B = 0.0

    # Adjust intensity
    if 380 <= wavelength <= 419:
        factor = 0.3 + 0.7 * (wavelength - 380) / (420 - 380)
    elif 420 <= wavelength <= 645:
        factor = 1.0
    elif 646 <= wavelength <= 780:
        factor = 0.3 + 0.7 * (780 - wavelength) / (780 - 700)
    else:
        factor = 0.0

    R = round(intensity_max * ((R * factor) ** gamma))
    G = round(intensity_max * ((G * factor) ** gamma))
    B = round(intensity_max * ((B * factor) ** gamma))

    return (R, G, B)

# Function to generate a schlieren-like effect with fewer dark spaces
def generate_schlieren_background(width, height, color=(255, 255, 255)):
    # Create a background with the specified color
    background = np.ones((height, width, 3), dtype=np.uint8) * np.array(color, dtype=np.uint8)
    
    # Loop through each 4x4 section of the screen
    for y in range(0, height, 4):
        for x in range(0, width, 4):
            # Choose a random position within the 4x4 section for the dark pixel
            rand_x = random.randint(0, 3)
            rand_y = random.randint(0, 3)
            if x + rand_x < width and y + rand_y < height:
                background[y + rand_y, x + rand_x] = (0, 0, 0)
    
    # Convert numpy array to PIL Image
    image = Image.fromarray(background)
    return image

# Function to update the dot colors
def update_color():
    try:
        wavelength = float(entry.get())
        rgb = wavelength_to_rgb(wavelength)
        new_image = np.array(schlieren_image)
        dark_pixel_indices = np.where((new_image == [0, 0, 0]).all(axis=-1))
        new_image[dark_pixel_indices] = rgb
        updated_image = Image.fromarray(new_image)
        schlieren_photo = ImageTk.PhotoImage(updated_image)
        canvas.create_image(0, 0, anchor=tk.NW, image=schlieren_photo)
        canvas.image = schlieren_photo
    except ValueError:
        pass

# Setup the tkinter window
root = tk.Tk()
root.attributes('-fullscreen', True)
root.config(cursor="none")

# Create a canvas to cover the entire screen
canvas = tk.Canvas(root, bg='black')
canvas.pack(fill=tk.BOTH, expand=True)

# Generate initial schlieren effect and set as background
width, height = root.winfo_screenwidth(), root.winfo_screenheight()
schlieren_image = generate_schlieren_background(width, height)
schlieren_photo = ImageTk.PhotoImage(schlieren_image)
canvas.create_image(0, 0, anchor=tk.NW, image=schlieren_photo)
canvas.image = schlieren_photo

# Add a small entry box for wavelength input
entry = tk.Entry(root, width=10, font=('Arial', 12))
entry.place(relx=0, rely=1, anchor='sw')
entry.bind('<Return>', lambda event: update_color())

# Run the application
root.mainloop()
