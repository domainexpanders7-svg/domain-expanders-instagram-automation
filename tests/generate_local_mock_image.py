import os
from PIL import Image, ImageDraw, ImageFont

def generate_local_png():
    print("Generating brand-aligned marketing banner PNG...")
    
    # 1. Create a dark premium canvas (1200x630 - standard banner size)
    width, height = 1200, 630
    image = Image.new("RGBA", (width, height), (10, 15, 30, 255)) # Ultra-dark navy
    draw = ImageDraw.Draw(image)
    
    # 2. Draw a modern glowing grid background
    grid_spacing = 60
    for x in range(0, width, grid_spacing):
        draw.line([(x, 0), (x, height)], fill=(0, 240, 255, 15), width=1) # Neon cyan
    for y in range(0, height, grid_spacing):
        draw.line([(0, y), (width, y)], fill=(240, 0, 255, 15), width=1) # Neon magenta
        
    # 3. Draw a glowing trend/growth chart representing "AI Automation Growth"
    chart_points = [
        (100, 500), (250, 480), (400, 390), (550, 320), 
        (700, 280), (850, 180), (1000, 120), (1100, 80)
    ]
    # Draw line with thickness and neon color
    for i in range(len(chart_points) - 1):
        draw.line([chart_points[i], chart_points[i+1]], fill=(0, 255, 128, 255), width=5) # Neon green
        # Draw glowing data nodes
        x, y = chart_points[i]
        draw.ellipse([x-6, y-6, x+6, y+6], fill=(0, 240, 255, 255), outline=(255, 255, 255, 255), width=2)
    # Draw last node
    xl, yl = chart_points[-1]
    draw.ellipse([xl-8, yl-8, xl+8, yl+8], fill=(240, 0, 255, 255), outline=(255, 255, 255, 255), width=2)
    
    # 4. Draw card containers
    draw.rounded_rectangle([50, 50, 450, 200], radius=10, fill=(20, 30, 60, 200), outline=(0, 240, 255, 100), width=2)
    
    # 5. Add text labels (using default font fallback)
    try:
        font_large = ImageFont.load_default()
    except IOError:
        font_large = None
        
    draw.text((70, 70), "DOMAIN EXPANDERS", fill=(255, 255, 255, 255))
    draw.text((70, 100), "Instagram Automation Engine", fill=(0, 240, 255, 255))
    draw.text((70, 130), "Status: Supabase Connected", fill=(0, 255, 128, 255))
    draw.text((70, 160), "System Mode: Groq-Powered", fill=(240, 200, 0, 255))
    
    # Text along the chart nodes
    draw.text((1050, 95), "Conversion +300%", fill=(0, 255, 128, 255))
    
    # Save the image
    filename = "domain_expanders_brand_banner.png"
    image.save(filename, "PNG")
    print(f"Success! Local PNG generated and saved to: {os.path.abspath(filename)}")

if __name__ == "__main__":
    generate_local_png()
