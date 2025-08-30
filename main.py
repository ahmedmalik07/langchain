import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Load environment variables from .env file
load_dotenv()

# Get the Gemini API key from environment variables
gemini_api_key = os.getenv("GEMINI_API_KEY")

if not gemini_api_key:
    print("Error: GEMINI_API_KEY not found in .env file")
    exit(1)

# Initialize the Gemini model - try different model names
models_to_try = [
    "models/gemini-1.5-flash-latest",  # Latest flash model
    "models/gemini-1.5-flash",         # Stable flash model
    "models/gemini-1.5-pro-latest",    # Latest pro model
    "models/gemini-1.5-pro"            # Stable pro model
]
llm = None

for model_name in models_to_try:
    try:
        print(f"Trying model: {model_name}")
        llm = ChatGoogleGenerativeAI(model=model_name, google_api_key=gemini_api_key)
        # Test the model with a simple call
        test_response = llm.invoke("Hello")
        print(f"Successfully connected to model: {model_name}")
        break
    except Exception as e:
        print(f"Error with {model_name}: {e}")
        continue

if llm is None:
    print("Failed to connect to any Gemini model. Please check your API key and model availability.")
    exit(1)

# Ask a question
response = llm.invoke("What is the capital of Pakistan?")
print("\nResponse:")
print(response.content)



