import os
import requests
from crewai.tools import BaseTool
from typing import Type
from pydantic import BaseModel, Field

class ImageGenerationInput(BaseModel):
    """Input schema for ImageGenerationTool."""
    prompt: str = Field(..., description="A detailed description of the image to generate.")
    article_title: str = Field(..., description="The title of the article this image is for.")

class ImageGenerationTool(BaseTool):
    name: str = "Generate Article Image"
    description: str = (
        "Generates a high-quality AI image for an article using Cloudflare Workers AI (Stable Diffusion XL Lightning). "
        "Use this when an article needs a visual representation. "
        "Returns the URL or path of the generated image."
    )
    args_schema: Type[BaseModel] = ImageGenerationInput

    def _run(self, prompt: str, article_title: str) -> str:
        """
        Generates an image using Cloudflare API and returns it as a base64 string.
        """
        account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
        api_token = os.getenv("CLOUDFLARE_API_TOKEN")
        
        if not account_id or not api_token:
            return "Error: CLOUDFLARE_ACCOUNT_ID or CLOUDFLARE_API_TOKEN not set."

        url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/@cf/bytedance/stable-diffusion-xl-lightning"
        headers = {
            "Authorization": f"Bearer {api_token}",
            "Content-Type": "application/json"
        }
        
        # Enhance prompt for better style
        enhanced_prompt = f"futuristic, high tech, editorial illustration, {prompt}, 8k resolution, cinematic lighting, detailed, trending on artstation, neon accents, dark background"

        payload = {
            "prompt": enhanced_prompt
        }

        try:
            print(f"🎨 Generating image for '{article_title}' with prompt: {enhanced_prompt[:50]}...")
            response = requests.post(url, headers=headers, json=payload)
            
            if response.status_code != 200:
                return f"Error generating image: {response.status_code} - {response.text}"
            
            # Convert binary content to base64
            import base64
            image_b64 = base64.b64encode(response.content).decode('utf-8')
            
            # Return as data URI
            data_uri = f"data:image/png;base64,{image_b64}"
            print(f"✅ Image generated successfully (Base64)")
            
            return data_uri

        except Exception as e:
            return f"Exception during image generation: {str(e)}"

# Create an instance
image_gen_tool = ImageGenerationTool()
