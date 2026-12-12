import json
import streamlit as st
from openai import OpenAI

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
    client = OpenAI(
        base_url="https://openrouter.ai",
        api_key=st.secrets["OPENROUTER_API_KEY"],
    )
    
    prompt = f"""
    You are an expert naming consultant. Generate 45 diverse, creative, high-quality {category} ideas.
    - Keywords: {keywords}
    - Context: {context}
    - Country/Origin: {country}

    Return ONLY valid JSON with a single key "candidates" containing a list of objects.
    Each object must have:
    - "name": the proposed name (letters and spaces only)
    - "meaning": a short 1-sentence explanation of why it fits the keywords and context
    """
    
    # Primary free model + automatic OpenRouter free router fallback
    models_to_try = [
        "meta-llama/llama-3.3-70b-instruct:free",
        "openrouter/free"
    ]
    
    last_error = ""
    for model_name in models_to_try:
        try:
            completion = client.chat.completions.create(
                model=model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.8,
            )
            
            raw_text = completion.choices[0].message.content.strip()
            # Clean markdown code fences if the model wraps the JSON
            if raw_text.startswith("```"):
                raw_text = raw_text.strip("`").removeprefix("json").strip()
                
            data = json.loads(raw_text)
            candidates = data.get("candidates", [])
            
            verified = []
            for item in candidates:
                name = item.get("name", "").strip()
                meaning = item.get("meaning", "").strip()
                if not name:
                    continue
                calc = calculate_chaldean_number(name)
                if calc["single_digit"] == target_number:
                    verified.append((name, calc["compound_number"], calc["single_digit"], meaning))
                    
            if not verified:
                return f"No exact matches for Chaldean **{target_number}** appeared in this batch. Click Generate again to sample 45 fresh names!"
                
            table = "| Name | Compound Number | Single Digit | Meaning / Fit |\n"
            table += "| :--- | :---: | :---: | :--- |\n"
            for name, comp, single, meaning in verified[:10]:
                table += f"| **{name}** | {comp} | **{single}** | {meaning} |\n"
                
            return table
            
        except Exception as e:
            last_error = f"{model_name}: {e}"
            continue
            
    return f"⚠️ Error generating names: `{last_error}`"
