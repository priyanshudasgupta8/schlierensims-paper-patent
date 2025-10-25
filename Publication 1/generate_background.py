import numpy as np
from PIL import Image, ImageDraw
import random

def generate_schlieren_background(width=800, height=600, dot_density=0.05, max_dot_size=5, line_density=0.01, cluster_density=0.02):
    # Create a white background
    background = np.ones((height, width), dtype=np.uint8) * 255
    
    # Calculate the number of dots, lines, and clusters to draw based on the densities
    num_dots = int(width * height * dot_density)
    num_lines = int(width * height * line_density)
    num_clusters = int(width * height * cluster_density)
    
    # Draw random dots
    for _ in range(num_dots):
        dot_size = random.randint(1, max_dot_size)
        x = random.randint(0, width - dot_size)
        y = random.randint(0, height - dot_size)
        
        # Draw the dot with sharp edges
        background[y:y + dot_size, x:x + dot_size] = 0
    
    # Draw random lines
    for _ in range(num_lines):
        x1, y1 = random.randint(0, width - 1), random.randint(0, height - 1)
        x2, y2 = random.randint(0, width - 1), random.randint(0, height - 1)
        line_thickness = random.randint(1, max_dot_size)
        
        ImageDraw.Draw(Image.fromarray(background)).line((x1, y1, x2, y2), fill=0, width=line_thickness)
    
    # Draw random clusters
    for _ in range(num_clusters):
        cluster_size = random.randint(2, max_dot_size)
        cluster_points = [(random.randint(0, width - 1), random.randint(0, height - 1)) for _ in range(cluster_size)]
        
        for point in cluster_points:
            x, y = point
            dot_size = random.randint(1, max_dot_size)
            if x + dot_size < width and y + dot_size < height:
                background[y:y + dot_size, x:x + dot_size] = 0
    
    # Convert numpy array to PIL Image
    image = Image.fromarray(background)
    return image

# Generate the background image
image = generate_schlieren_background()
image.show()
image.save('schlieren_background.png')
