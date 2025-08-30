import os
import json
from dotenv import load_dotenv
from dataclasses import dataclass
from typing import List, Dict, Optional
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate
import time

# Load environment variables
load_dotenv()

@dataclass
class Scene:
    """Represents a single scene in the story"""
    scene_number: int
    narrative_text: str
    visual_description: str
    characters_present: List[str]
    setting: str
    mood: str
    image_prompt: str

@dataclass
class Story:
    """Represents the complete story"""
    title: str
    genre: str
    theme: str
    scenes: List[Scene]
    characters: Dict[str, str]  # name -> description
    
class VisualStoryGenerator:
    """Advanced Visual Story Generator using OpenAI and Gemini"""
    
    def __init__(self):
        self.openai_model = ChatOpenAI(
            model="gpt-4o-mini",
            api_key=os.getenv("OPENAI_API_KEY"),
            temperature=0.8
        )
        
        self.gemini_model = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            api_key=os.getenv("GOOGLE_API_KEY"),
            temperature=0.9
        )
        
    def generate_story_outline(self, prompt: str, genre: str = "fantasy") -> Dict:
        """Generate the basic story structure using Gemini"""
        
        outline_prompt = f"""
        Create a compelling story outline based on this prompt: "{prompt}"
        Genre: {genre}
        
        Please provide a JSON response with the following structure:
        {{
            "title": "Story Title",
            "theme": "Main theme/message",
            "characters": {{
                "character_name": "brief description"
            }},
            "scenes": [
                {{
                    "scene_number": 1,
                    "setting": "Location description",
                    "main_action": "What happens in this scene",
                    "characters_present": ["character1", "character2"],
                    "mood": "emotional tone"
                }}
            ]
        }}
        
        Create 4-6 scenes that form a complete narrative arc.
        Make the story visually rich and cinematic.
        """
        
        messages = [
            SystemMessage(content="You are a master storyteller who creates visually stunning narratives."),
            HumanMessage(content=outline_prompt)
        ]
        
        response = self.gemini_model.invoke(messages)
        
        try:
            # Extract JSON from response
            content = response.content
            if "```json" in content:
                json_start = content.find("```json") + 7
                json_end = content.find("```", json_start)
                json_content = content[json_start:json_end].strip()
            else:
                json_content = content
                
            return json.loads(json_content)
        except:
            # Fallback if JSON parsing fails
            return self._create_fallback_outline(prompt, genre)
    
    def _create_fallback_outline(self, prompt: str, genre: str) -> Dict:
        """Fallback outline if JSON parsing fails"""
        return {
            "title": f"The {genre.title()} Adventure",
            "theme": "A journey of discovery and growth",
            "characters": {
                "Hero": "A brave protagonist on a quest",
                "Mentor": "A wise guide who helps the hero"
            },
            "scenes": [
                {
                    "scene_number": 1,
                    "setting": "A peaceful village",
                    "main_action": "The hero receives a call to adventure",
                    "characters_present": ["Hero", "Mentor"],
                    "mood": "hopeful"
                }
            ]
        }
    
    def generate_scene_narrative(self, scene_outline: Dict, story_context: Dict) -> str:
        """Generate detailed narrative for a scene using OpenAI"""
        
        narrative_prompt = f"""
        Write a detailed narrative for this scene:
        
        Story Context:
        - Title: {story_context['title']}
        - Genre: {story_context.get('genre', 'fantasy')}
        - Theme: {story_context['theme']}
        
        Scene Details:
        - Scene {scene_outline['scene_number']}
        - Setting: {scene_outline['setting']}
        - Action: {scene_outline['main_action']}
        - Characters: {', '.join(scene_outline['characters_present'])}
        - Mood: {scene_outline['mood']}
        
        Write 2-3 paragraphs of engaging narrative that:
        - Brings the scene to life with vivid details
        - Shows character emotions and interactions
        - Advances the plot meaningfully
        - Sets up visual elements for illustration
        
        Focus on sensory details and cinematic description.
        """
        
        messages = [
            SystemMessage(content="You are a skilled novelist who writes vivid, engaging prose with rich sensory details."),
            HumanMessage(content=narrative_prompt)
        ]
        
        response = self.openai_model.invoke(messages)
        return response.content
    
    def generate_visual_description(self, scene_outline: Dict, narrative: str) -> tuple[str, str]:
        """Generate visual description and image prompt using Gemini"""
        
        visual_prompt = f"""
        Based on this scene narrative and outline, create:
        1. A detailed visual description (for readers)
        2. A concise image generation prompt (for AI art tools)
        
        Scene Setting: {scene_outline['setting']}
        Mood: {scene_outline['mood']}
        Characters: {', '.join(scene_outline['characters_present'])}
        
        Narrative:
        {narrative}
        
        Provide your response in this format:
        
        VISUAL DESCRIPTION:
        [Detailed description of the visual scene - lighting, colors, composition, character positions, environmental details, atmosphere]
        
        IMAGE PROMPT:
        [Concise, specific prompt for AI image generation - include art style, lighting, composition, key visual elements]
        """
        
        messages = [
            SystemMessage(content="You are a visual artist and cinematographer who excels at describing scenes and creating image prompts."),
            HumanMessage(content=visual_prompt)
        ]
        
        response = self.gemini_model.invoke(messages)
        content = response.content
        
        # Parse the response
        visual_desc = ""
        image_prompt = ""
        
        if "VISUAL DESCRIPTION:" in content and "IMAGE PROMPT:" in content:
            parts = content.split("IMAGE PROMPT:")
            visual_desc = parts[0].replace("VISUAL DESCRIPTION:", "").strip()
            image_prompt = parts[1].strip()
        else:
            # Fallback parsing
            lines = content.split('\n')
            visual_desc = content[:len(content)//2]
            image_prompt = content[len(content)//2:]
        
        return visual_desc, image_prompt
    
    def generate_complete_story(self, prompt: str, genre: str = "fantasy") -> Story:
        """Generate a complete visual story"""
        
        print("🎬 Generating story outline...")
        outline = self.generate_story_outline(prompt, genre)
        
        print(f"📖 Creating story: {outline['title']}")
        
        scenes = []
        
        for scene_outline in outline['scenes']:
            print(f"✍️  Writing Scene {scene_outline['scene_number']}...")
            
            # Generate narrative
            narrative = self.generate_scene_narrative(scene_outline, outline)
            
            print(f"🎨 Creating visuals for Scene {scene_outline['scene_number']}...")
            
            # Generate visual descriptions
            visual_desc, image_prompt = self.generate_visual_description(scene_outline, narrative)
            
            # Create scene object
            scene = Scene(
                scene_number=scene_outline['scene_number'],
                narrative_text=narrative,
                visual_description=visual_desc,
                characters_present=scene_outline['characters_present'],
                setting=scene_outline['setting'],
                mood=scene_outline['mood'],
                image_prompt=image_prompt
            )
            
            scenes.append(scene)
            
            # Small delay to avoid rate limiting
            time.sleep(1)
        
        # Create complete story
        story = Story(
            title=outline['title'],
            genre=genre,
            theme=outline['theme'],
            scenes=scenes,
            characters=outline['characters']
        )
        
        return story
    
    def display_story(self, story: Story):
        """Display the complete story in a formatted way"""
        
        print("\n" + "="*80)
        print(f"📚 {story.title.upper()}")
        print("="*80)
        print(f"🎭 Genre: {story.genre.title()}")
        print(f"💭 Theme: {story.theme}")
        print("\n📋 CHARACTERS:")
        for name, desc in story.characters.items():
            print(f"  • {name}: {desc}")
        
        print("\n" + "="*80)
        print("📖 STORY")
        print("="*80)
        
        for scene in story.scenes:
            print(f"\n🎬 SCENE {scene.scene_number}")
            print("-" * 40)
            print(f"📍 Setting: {scene.setting}")
            print(f"😊 Mood: {scene.mood}")
            print(f"👥 Characters: {', '.join(scene.characters_present)}")
            
            print(f"\n📝 NARRATIVE:")
            print(scene.narrative_text)
            
            print(f"\n🎨 VISUAL DESCRIPTION:")
            print(scene.visual_description)
            
            print(f"\n🖼️  IMAGE PROMPT:")
            print(f"'{scene.image_prompt}'")
            
            print("\n" + "-"*80)
    
    def save_story(self, story: Story, filename: str = None):
        """Save story to a JSON file"""
        if filename is None:
            filename = f"{story.title.replace(' ', '_').lower()}_story.json"
        
        story_dict = {
            "title": story.title,
            "genre": story.genre,
            "theme": story.theme,
            "characters": story.characters,
            "scenes": [
                {
                    "scene_number": scene.scene_number,
                    "narrative_text": scene.narrative_text,
                    "visual_description": scene.visual_description,
                    "characters_present": scene.characters_present,
                    "setting": scene.setting,
                    "mood": scene.mood,
                    "image_prompt": scene.image_prompt
                }
                for scene in story.scenes
            ]
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(story_dict, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Story saved to {filename}")

def main():
    """Main interactive function"""
    print("🎭 Welcome to the Visual Story Generator!")
    print("This tool creates immersive stories with detailed visual descriptions.")
    print("-" * 60)
    
    # Check API keys
    if not os.getenv("OPENAI_API_KEY"):
        print("❌ OPENAI_API_KEY not found in .env file")
        return
    
    if not os.getenv("GOOGLE_API_KEY"):
        print("❌ GOOGLE_API_KEY not found in .env file")
        return
    
    generator = VisualStoryGenerator()
    
    # Get user input
    print("\n📝 Let's create your visual story!")
    story_prompt = input("Enter your story idea or prompt: ").strip()
    
    if not story_prompt:
        story_prompt = "A young mage discovers an ancient artifact that holds the power to reshape reality"
    
    print("\n🎭 Choose a genre:")
    print("1. Fantasy")
    print("2. Sci-Fi")
    print("3. Mystery")
    print("4. Adventure")
    print("5. Horror")
    print("6. Romance")
    
    genre_choice = input("Enter choice (1-6) or custom genre: ").strip()
    
    genre_map = {
        "1": "fantasy",
        "2": "sci-fi", 
        "3": "mystery",
        "4": "adventure",
        "5": "horror",
        "6": "romance"
    }
    
    genre = genre_map.get(genre_choice, genre_choice if genre_choice else "fantasy")
    
    print(f"\n🚀 Generating your {genre} story...")
    print("This may take a few minutes as we craft each scene...")
    
    try:
        # Generate the complete story
        story = generator.generate_complete_story(story_prompt, genre)
        
        # Display the story
        generator.display_story(story)
        
        # Offer to save
        save_choice = input("\n💾 Would you like to save this story? (y/n): ").strip().lower()
        if save_choice in ['y', 'yes']:
            generator.save_story(story)
        
        print("\n✨ Thank you for using the Visual Story Generator!")
        
    except Exception as e:
        print(f"❌ An error occurred: {e}")
        print("Please check your API keys and internet connection.")

if __name__ == "__main__":
    main()
