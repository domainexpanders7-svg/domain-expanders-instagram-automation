import os
from io import BytesIO
from google import genai
from google.genai import types
from PIL import Image
from dotenv import load_dotenv

def test_image_generation():
    # Load environment variables
    load_dotenv()
    
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY is not set in environment.")
        return

    print("Initializing Google GenAI client...")
    try:
        client = genai.Client(api_key=api_key)
        
        prompt = "A high-tech digital marketing dashboard glowing in neon cyber aesthetics, showing dynamic charts and AI node connections, 4k resolution, premium style."
        print(f"Requesting image generation with prompt: '{prompt}'...")
        
        response = client.models.generate_images(
            model='imagen-3.0-generate-002',
            prompt=prompt,
            config=types.GenerateImagesConfig(
                number_of_images=1,
                output_mime_type='image/png'  # Generating a PNG file
            )
        )
        
        if not response.generated_images:
            print("Failed: No images were returned in the response.")
            return
            
        print("Success! Image generated successfully. Saving PNG...")
        for i, generated_image in enumerate(response.generated_images):
            image = Image.open(BytesIO(generated_image.image.image_bytes))
            filename = f"generated_marketing_dashboard_{i}.png"
            image.save(filename)
            print(f"Saved generated image to: {os.path.abspath(filename)}")
            
    except Exception as e:
        print(f"Error during image generation: {e}")

if __name__ == "__main__":
    test_image_generation()
