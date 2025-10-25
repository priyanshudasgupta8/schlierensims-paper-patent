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

# Function to generate a schlieren-like effect
def generate_schlieren_background(width, height, color=(255, 255, 255), dot_density=0.05, max_dot_size=5, line_density=0.01, cluster_density=0.02):
    # Create a background with the specified color
    background = np.ones((height, width, 3), dtype=np.uint8) * np.array(color, dtype=np.uint8)
    
    # Calculate the number of dots, lines, and clusters to draw based on the densities
    num_dots = int(width * height * dot_density)
    num_lines = int(width * height * line_density)
    num_clusters = int(width * height * cluster_density)
    
    # Draw random dots
    for _ in range(num_dots):
        dot_size = random.randint(1, max_dot_size)
        x = random.randint(0, width - dot_size)
        y = random.randint(0, height - dot_size)
        background[y:y + dot_size, x:x + dot_size] = (0, 0, 0)
    
    # Draw random lines
    for _ in range(num_lines):
        x1, y1 = random.randint(0, width - 1), random.randint(0, height - 1)
        x2, y2 = random.randint(0, width - 1), random.randint(0, height - 1)
        line_thickness = random.randint(1, max_dot_size)
        ImageDraw.Draw(Image.fromarray(background)).line((x1, y1, x2, y2), fill=(0, 0, 0), width=line_thickness)
    
    # Draw random clusters
    for _ in range(num_clusters):
        cluster_size = random.randint(2, max_dot_size)
        cluster_points = [(random.randint(0, width - 1), random.randint(0, height - 1)) for _ in range(cluster_size)]
        for point in cluster_points:
            x, y = point
            dot_size = random.randint(1, max_dot_size)
            if x + dot_size < width and y + dot_size < height:
                background[y:y + dot_size, x:x + dot_size] = (0, 0, 0)
    
    # Convert numpy array to PIL Image
    image = Image.fromarray(background)
    return image

# Function to update the background color
def update_color():
    try:
        wavelength = float(entry.get())
        rgb = wavelength_to_rgb(wavelength)
        new_image = np.array(schlieren_image)
        new_image[np.all(new_image == (255, 255, 255), axis=-1)] = rgb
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
