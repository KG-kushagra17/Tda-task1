from PIL import Image, ImageDraw, ImageFont

img = Image.new("RGB", (600, 350), color="#1E293B")
draw = ImageDraw.Draw(img)

# Title
draw.text((20, 20), "Artificial Neural Network Architecture", fill="#38BDF8")

# Input layer nodes
draw.text((60, 60), "Input Layer (X)", fill="#94A3B8")
for y in [120, 180, 240]:
    draw.ellipse([80, y, 120, y + 40], fill="#3B82F6", outline="#93C5FD", width=2)

# Hidden layer nodes
draw.text((230, 60), "Hidden Layer (W1, b1)", fill="#94A3B8")
for y in [90, 150, 210, 270]:
    draw.ellipse([270, y, 310, y + 40], fill="#10B981", outline="#A7F3D0", width=2)

# Output layer node
draw.text((430, 60), "Output (y_hat)", fill="#94A3B8")
draw.ellipse([460, 180, 500, 220], fill="#F59E0B", outline="#FDE68A", width=2)

# Connections
for y1 in [140, 200, 260]:
    for y2 in [110, 170, 230, 290]:
        draw.line([(120, y1), (270, y2)], fill="#475569", width=1)

for y2 in [110, 170, 230, 290]:
    draw.line([(310, y2), (460, 200)], fill="#475569", width=1)

img.save("sample_materials/neural_network_diagram.png")
print("Saved sample_materials/neural_network_diagram.png")
