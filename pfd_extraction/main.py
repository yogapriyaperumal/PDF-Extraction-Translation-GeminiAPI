import os
from google import genai
from dotenv import load_dotenv

# Load the API key from your .env file
load_dotenv()
client = genai.Client()

def process_petition_document(pdf_path, target_language="English"):
    """
    End-to-end pipeline for extracting, tagging, and translating petitions.
    """
    print(f"🚀 Initializing Extraction Pipeline for: {pdf_path}")
    print(f"🌐 Target Output Language: {target_language}\n")
    
    # --- PHASE 1: CLOUD UPLOAD ---
    print("☁️ Uploading document to Google Cloud...")
    
    # Uploading the untouched PDF prevents metadata corruption and file-lock errors
    gemini_file = client.files.upload(
        file=pdf_path,
        config={
            "mime_type": "application/pdf",
            "display_name": "Petition_Document"
        }
    )
    print("✅ Upload successful. Analyzing visual and textual data...")

    # --- PHASE 2: THE OMNI-PROMPT ---
    # This prompt is engineered specifically for legal petitions and mixed artifacts
    prompt = f"""
    You are a professional legal translator and archivist. 
    Review this document and extract its contents accurately based on the following guidelines.
    
    Output strictly in {target_language}. Do not include or echo the original source language text unless the source language is already {target_language}.
    
    1. Translation: Translate all typed text, headings, and paragraphs into formal {target_language}.
    2. Native Text: If the original text is already in {target_language}, extract it exactly as written.
    3. Images & Photos: If there is a photograph or graphic, insert a descriptive tag translated into {target_language}, formatted like: [Photograph: Description].
    4. Fingerprints: If a thumbprint is present, insert a tag translated into {target_language}, formatted like: [Thumbprint Detected].
    5. Ink Stamps: If there is an official stamp, transcribe its text in {target_language} inside brackets. If unreadable, output: [Official Stamp: Illegible].
    6. Signatures: Preserve signature lines in their original layout and label them with the translated word for "Signature", formatted like: [Signature].
    7. Layout: Format the final output in clean Markdown. Separate pages using a localized page divider, formatted like: '## Page [Number]'.
    8. Incomplete/Cut-Off Text: If a page ends abruptly mid-sentence, or the document is physically torn or cropped, DO NOT guess the missing words. Terminate the translation exactly where the text ends and append the tag: [Text Cut Off].
    
    Provide only the formatted Markdown document without any conversational filler.
    """
    
    # --- PHASE 3: EXTRACTION & TRANSLATION ---
    response = client.models.generate_content(
        model='gemini-3.1-flash-lite',
        contents=[gemini_file, prompt]
    )
    input_tokens = response.usage_metadata.prompt_token_count
    output_tokens = response.usage_metadata.candidates_token_count
    
    print(f"📊 EXACT METRICS:")
    print(f"Input Tokens: {input_tokens}")
    print(f"Output Tokens: {output_tokens}")

    # --- PHASE 4: CLEANUP & SAVING ---
    print("🧹 Cleaning up cloud storage to maintain privacy...")
    client.files.delete(name=gemini_file.name)
    
    # Generate a clean output filename
    output_filename = os.path.basename(pdf_path).replace(".pdf", f"_{target_language}_Processed.md")
    output_path = os.path.join(os.path.dirname(pdf_path), output_filename)
    
    print(f"💾 Saving final document to {output_filename}...")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(response.text)
        
    print("\n✅ Pipeline execution finished successfully!")

if __name__ == "__main__":
    # Point this to a sample petition in your folder
    INPUT_PDF = "C:/Users/DELL/Downloads/Sample.pdf"  
    
    # Set your translation target
    LANGUAGE_REQUEST = "English"  # Change to "Tamil", "English", etc. as needed
    
    process_petition_document(INPUT_PDF, LANGUAGE_REQUEST)