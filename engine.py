import time
import streamlit as st
from google import genai
from google.genai import types
from google.genai.errors import ServerError

def calculate_chaldean_number(name: str) -> dict:
    """Calculates the compound and single-digit Chaldean numerology number for a given name."""
    chaldean_map = {
        'A': 1, 'I': 1, 'J': 1, 'Q': 1, 'Y': 1,
        'B': 2, 'K': 2, 'R': 2,
        'C': 3, 'G': 3, 'L': 3, 'S': 3,
        'D': 4, 'M': 4, 'T': 4,
        'E': 5, 'H': 5, 'N': 5, 'X': 5,
        'U': 6, 'V': 6, 'W': 6,
        'O': 7, 'Z': 7,
        'F': 8, 'P': 8
    }
    
    clean_name = ''.join(char for char in name.upper() if char.isalpha())
    compound_total = sum(chaldean_map[char] for char in clean_name)
    
    single_digit = compound_total
    while single_digit > 9:
        single_digit = sum(int(digit) for digit in str(single_digit))
        
    return {
        "name": name,
        "compound_number": compound_total,
        "single_digit": single_digit
    }

def generate_verified_names(category: str, keywords: str, context: str, target_number: int, country: str = "Global") -> str:
    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    
    prompt = f"""
    You are an expert naming consultant and Chaldean numerologist.
    Task: Generate 8 creative, high-quality {category} suggestions.
    - Keywords: {keywords}
    - Context: {context}
    - Country/Origin: {country}
    - Target Chaldean Single-Digit Number: {target_number}

    CRITICAL INSTRUCTIONS:
    1. Brainstorm a list of 15-20 candidate names fitting the keywords, context, and country.
    2. You MUST call the `calculate_chaldean_number` tool on every single candidate name to verify its exact number.
    3. Discard any name whose `single_digit` does NOT equal {target_number}.
    4. If fewer than 8 names match, brainstorm more candidates and test them with the tool until you have 8 verified matches.
    5. Present the final 8 verified names in a clean table showing: Name, Compound Number, Single Digit ({target_number}), and Meaning/Fit.
    """
    
    # Try primary model first, then fallback models if one is overloaded
    models_to_try = ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-3-flash"]
    
    for model_name in models_to_try:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        tools=[calculate_chaldean_number],
                        temperature=0.7,
                    )
                )
                return response.text
            except ServerError:
                time.sleep(2)  # Wait 2 seconds before retrying
                continue
            except Exception:
                break  # Move to next model if model name is unsupported
                
    return "⚠️ Google's AI servers are currently experiencing heavy traffic. Please click the button again in a few seconds."
