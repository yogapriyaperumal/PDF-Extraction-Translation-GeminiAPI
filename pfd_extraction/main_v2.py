import os
import json
from google import genai
from dotenv import load_dotenv

# Load the API key from your .env file
load_dotenv()
client = genai.Client()

def process_petition_document(pdf_path, target_language="English"):
    """
    End-to-end pipeline for extracting, tagging, translating, and outputting JSON.
    """
    print(f"🚀 Initializing JSON Extraction Pipeline for: {pdf_path}")
    print(f"🌐 Target Output Language: {target_language}\n")
    
    # --- PHASE 1: CLOUD UPLOAD ---
    print("☁️ Uploading document to Google Cloud...")
    gemini_file = client.files.upload(
        file=pdf_path,
        config={
            "mime_type": "application/pdf",
            "display_name": "Petition_Document"
        }
    )
    print("✅ Upload successful. Analyzing visual and textual data...")

    # --- PHASE 2: THE JSON-ENFORCED PROMPT ---
    prompt = f"""
    You are a professional legal translator and archivist. 
    Review this document and extract its contents accurately.
    
    Output strictly in {target_language}. Do not include the original source language text unless it is already {target_language}.
    
    1. Translation: Translate all typed text, headings, and paragraphs into formal {target_language}.
    2. Native Text: If the original text is already in {target_language}, extract it exactly as written.
    3. Images & Photos: Insert a descriptive tag translated into {target_language}, e.g., [Photograph: Description].
    4. Fingerprints: Insert a tag translated into {target_language}, e.g., [Thumbprint Detected].
    5. Ink Stamps: Transcribe text in {target_language} inside brackets. If unreadable, output: [Official Stamp: Illegible].
    6. Signatures: Preserve signature lines in their original layout and label them, e.g., [Signature].
    7. Incomplete/Cut-Off Text: Terminate the translation where text ends abruptly and append: [Text Cut Off].
    8. Strict Proper Nouns: NEVER guess the names of people, cities, or specific titles. If a handwritten proper noun is cursive, blurry, or ambiguous, do not use surrounding context to invent a name. Instead, output the exact tag: [Unreadable Name].
    9. JSON STRUCTURE ENFORCEMENT: 
    You must output a single, valid JSON object containing the translated Markdown text for each page. 
    Follow this exact schema:
    {{
      "document_metadata": {{
        "target_language": "{target_language}",
        "total_pages": <integer_count_of_pages>
      }},
      "pages": [
        {{
          "page_number": 1,
          "content_markdown": "<Extract and format all text, tables, and tags for page 1 in clean Markdown>"
        }}
      ]
    }}
    """
    
# --- PHASE 3: EXTRACTION & TRANSLATION ---
    print("🧠 Generating structured JSON payload...")
    response = client.models.generate_content(
        model='gemini-3.1-flash-lite',
        contents=[gemini_file, prompt],
        config={
            "response_mime_type": "application/json", 
        }
    )
    
    input_tokens = response.usage_metadata.prompt_token_count
    output_tokens = response.usage_metadata.candidates_token_count
    
    # --- COST CALCULATION ---
    input_cost = (input_tokens / 1_000_000) * 0.25
    output_cost = (output_tokens / 1_000_000) * 1.50
    total_cost = input_cost + output_cost
    
    print(f"📊 EXACT METRICS & LIVE COST:")
    print(f"   Input Tokens:  {input_tokens} (${input_cost:.6f})")
    print(f"   Output Tokens: {output_tokens} (${output_cost:.6f})")
    print(f"   Total Cost:    ${total_cost:.6f}")
    
    # --- PHASE 4: CLEANUP & SAVING ---
    print("🧹 Cleaning up cloud storage to maintain privacy...")
    client.files.delete(name=gemini_file.name)
    
    output_filename = os.path.basename(pdf_path).replace(".pdf", f"_{target_language}_Processed.json")
    output_path = os.path.join(os.path.dirname(pdf_path), output_filename)
    
    print(f"💾 Saving JSON document to {output_filename}...")
    
    # Parse and resave the JSON to ensure it is perfectly formatted locally
    parsed_json = json.loads(response.text)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(parsed_json, f, indent=4, ensure_ascii=False)
        
    print("\n✅ Pipeline execution finished successfully!")

if __name__ == "__main__":
    INPUT_PDF = r"tests\\sample_2.pdf"  
    LANGUAGE_REQUEST = "English"  
    
    process_petition_document(INPUT_PDF, LANGUAGE_REQUEST)