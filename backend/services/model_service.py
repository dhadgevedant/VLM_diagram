import ollama
import os

# Can use 'llava:7b' or 'llava'
MODEL_NAME = "llava:7b"

class ModelService:
    @staticmethod
    def ask_vision_model(image_path: str, question: str) -> str:
        """
        Sends the image and question to Ollama LLaVA model.
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found at {image_path}")

        try:
            response = ollama.chat(
                model=MODEL_NAME,
                messages=[
                    {
                        "role": "user",
                        "content": question,
                        "images": [image_path]
                    }
                ]
            )
            return response.get('message', {}).get('content', '')
        except Exception as e:
            print(f"Error calling ollama: {e}")
            raise Exception(f"Error connecting to vision model: {str(e)}")

    @staticmethod
    def generate_summary(image_path: str) -> str:
        prompt = "Provide a concise explanation of this entire diagram. Explain the workflow, components, and purpose clearly."
        return ModelService.ask_vision_model(image_path, prompt)

    @staticmethod
    def generate_quiz(image_path: str) -> str:
        prompt = """Based solely on this uploaded diagram, generate exactly:
1. 5 Multiple Choice Questions (with 4 options each and indicate the correct answer).
2. 5 Viva Questions (with short, direct answers).

Format the output clearly using Markdown."""
        return ModelService.ask_vision_model(image_path, prompt)
