import json
import os
import sys
from pathlib import Path

class StoryReader:
    """Read and display visual stories from JSON files"""
    
    def __init__(self):
        self.console_width = 80
        
    def load_story(self, filename: str) -> dict:
        """Load a story from a JSON file"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"❌ Story file '{filename}' not found!")
            return None
        except json.JSONDecodeError:
            print(f"❌ Invalid JSON format in '{filename}'!")
            return None
    
    def print_separator(self, char="=", length=None):
        """Print a separator line"""
        if length is None:
            length = self.console_width
        print(char * length)
    
    def print_section_header(self, title: str, emoji: str = ""):
        """Print a formatted section header"""
        header = f"{emoji} {title}" if emoji else title
        print(f"\n{header}")
        self.print_separator("-", len(header))
    
    def wrap_text(self, text: str, width: int = None) -> str:
        """Simple text wrapping"""
        if width is None:
            width = self.console_width - 4
        
        words = text.split()
        lines = []
        current_line = []
        current_length = 0
        
        for word in words:
            if current_length + len(word) + 1 <= width:
                current_line.append(word)
                current_length += len(word) + 1
            else:
                if current_line:
                    lines.append(" ".join(current_line))
                current_line = [word]
                current_length = len(word)
        
        if current_line:
            lines.append(" ".join(current_line))
        
        return "\n".join(lines)
    
    def display_story(self, story_data: dict):
        """Display the complete story in a formatted way"""
        
        # Story header
        self.print_separator("=")
        title = story_data.get('title', 'Untitled Story').upper()
        print(f"📚 {title}")
        self.print_separator("=")
        
        # Story metadata
        genre = story_data.get('genre', 'Unknown').title()
        theme = story_data.get('theme', 'No theme provided')
        
        print(f"🎭 Genre: {genre}")
        print(f"💭 Theme: {theme}")
        
        # Characters
        characters = story_data.get('characters', {})
        if characters:
            self.print_section_header("CHARACTERS", "👥")
            for name, description in characters.items():
                print(f"• {name}: {description}")
        
        # Story scenes
        scenes = story_data.get('scenes', [])
        if scenes:
            self.print_separator("=")
            print("📖 THE STORY")
            self.print_separator("=")
            
            for scene in scenes:
                self.display_scene(scene)
        
        print(f"\n✨ End of Story: {story_data.get('title', 'Untitled')}")
        self.print_separator("=")
    
    def display_scene(self, scene: dict):
        """Display a single scene"""
        scene_num = scene.get('scene_number', '?')
        
        # Scene header
        print(f"\n🎬 SCENE {scene_num}")
        self.print_separator("-", 30)
        
        # Scene metadata
        setting = scene.get('setting', 'Unknown location')
        mood = scene.get('mood', 'Unknown mood')
        characters = scene.get('characters_present', [])
        
        print(f"📍 Setting: {setting}")
        print(f"😊 Mood: {mood}")
        print(f"👥 Characters: {', '.join(characters) if characters else 'None'}")
        
        # Narrative
        narrative = scene.get('narrative_text', '')
        if narrative:
            self.print_section_header("NARRATIVE", "📝")
            wrapped_narrative = self.wrap_text(narrative)
            print(wrapped_narrative)
        
        # Visual description
        visual_desc = scene.get('visual_description', '')
        if visual_desc:
            self.print_section_header("VISUAL DESCRIPTION", "🎨")
            wrapped_visual = self.wrap_text(visual_desc)
            print(wrapped_visual)
        
        # Image prompt
        image_prompt = scene.get('image_prompt', '')
        if image_prompt:
            self.print_section_header("IMAGE PROMPT", "🖼️")
            wrapped_prompt = self.wrap_text(image_prompt)
            print(f"'{wrapped_prompt}'")
        
        print("\n" + "-" * 60)
    
    def list_story_files(self):
        """List all JSON story files in the current directory"""
        story_files = list(Path('.').glob('*_story.json'))
        if story_files:
            print("📚 Available story files:")
            for i, file in enumerate(story_files, 1):
                print(f"  {i}. {file.name}")
            return story_files
        else:
            print("❌ No story files found in current directory.")
            print("   (Looking for files ending with '_story.json')")
            return []
    
    def interactive_mode(self):
        """Run in interactive mode to select and read stories"""
        print("🎭 Visual Story Reader")
        print("=" * 50)
        
        story_files = self.list_story_files()
        
        if not story_files:
            # Check for any JSON files
            json_files = list(Path('.').glob('*.json'))
            if json_files:
                print("\n📄 Other JSON files found:")
                for i, file in enumerate(json_files, 1):
                    print(f"  {i}. {file.name}")
                
                choice = input(f"\nEnter number (1-{len(json_files)}) to try reading as story, or 'q' to quit: ").strip()
                if choice.lower() == 'q':
                    return
                
                try:
                    file_index = int(choice) - 1
                    if 0 <= file_index < len(json_files):
                        selected_file = json_files[file_index]
                        story_data = self.load_story(selected_file)
                        if story_data:
                            self.display_story(story_data)
                        return
                except ValueError:
                    pass
                
                print("❌ Invalid selection!")
            return
        
        # Let user select a story file
        choice = input(f"\nEnter number (1-{len(story_files)}) to read a story, or 'q' to quit: ").strip()
        
        if choice.lower() == 'q':
            print("👋 Goodbye!")
            return
        
        try:
            file_index = int(choice) - 1
            if 0 <= file_index < len(story_files):
                selected_file = story_files[file_index]
                print(f"\n📖 Reading: {selected_file.name}")
                print("=" * 50)
                
                story_data = self.load_story(selected_file)
                if story_data:
                    self.display_story(story_data)
            else:
                print("❌ Invalid selection!")
        except ValueError:
            print("❌ Please enter a valid number!")

def main():
    """Main function"""
    reader = StoryReader()
    
    # Check if a filename was provided as argument
    if len(sys.argv) > 1:
        filename = sys.argv[1]
        print(f"📖 Reading story: {filename}")
        reader.print_separator("=")
        
        story_data = reader.load_story(filename)
        if story_data:
            reader.display_story(story_data)
    else:
        # Run in interactive mode
        reader.interactive_mode()

if __name__ == "__main__":
    main()
