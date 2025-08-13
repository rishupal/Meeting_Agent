import os
import json
import pandas as pd
import google.generativeai as genai

# --- CONFIGURATION ---
gemini_api_key = os.environ.get("GEMINI_API_KEY", "GEMINI_API_KEY")
gemini_model_name = "gemini-2.5-flash"

# --- INITIALIZE THE GEMINI CLIENT ---
genai.configure(api_key=gemini_api_key)


# --- FUNCTION 1: TRANSCRIBE AUDIO (Placeholder) ---
def transcribe_audio(audio_file_path):
    """Placeholder for future audio transcription using Gemini."""
    return None


# --- FUNCTION 2: EXTRACT ACTION ITEMS USING GEMINI LLM ---
def extract_action_items(transcript):
    """
    Uses a Gemini LLM to analyze a raw transcript and extract action items and decisions.
    """
    prompt = f"""
    You are a meticulous project manager's assistant. Your task is to analyze a raw meeting transcript and extract all action items and decisions. The conversation is messy, with interruptions and incomplete thoughts. Look for tasks and commitments made by specific individuals.

    For each action item, identify:
    1. The summary of the task to be performed.
    2. The person responsible for the task (assignee).
    3. Any relevant details or context that would be helpful for a developer.

    For each decision, identify:
    1. A summary of the decision.
    2. The context or reason for the decision.

    The output must be a valid JSON object with the following structure:
    {{
      "action_items": [
        {{
          "summary": "...",
          "assignee": "...",
          "details": "..."
        }}
      ],
      "decisions": [
        {{
          "summary": "...",
          "context": "..."
        }}
      ]
    }}

    Here is the meeting transcript to analyze:
    {transcript}
    """

    try:
        model = genai.GenerativeModel(
            gemini_model_name,
            system_instruction="You are a helpful assistant that outputs JSON."
        )

        response = model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json"
            )
        )
        
        return json.loads(response.text)
    except Exception as e:
        print(f"Error during LLM extraction with Gemini: {e}")
        return {"action_items": [], "decisions": []}


# --- FUNCTION 3: SAVE TO FILE ---
def save_output(extracted_data, output_format="text"):
    """Saves the extracted data to a file in the specified format."""
    action_items = extracted_data.get("action_items", [])
    
    if output_format == "json":
        with open("meeting_summary.json", "w") as f:
            json.dump(extracted_data, f, indent=4)
        print("Output saved to meeting_summary.json")
    
    elif output_format == "excel":
        if not action_items:
            print("No action items to save to Excel.")
            return

        df = pd.DataFrame(action_items)
        df.to_excel("meeting_summary.xlsx", index=False)
        print("Output saved to meeting_summary.xlsx")

    elif output_format == "text":
        with open("meeting_summary.txt", "w") as f:
            f.write("--- Action Items ---\n")
            if not action_items:
                f.write("No action items found.\n")
            for item in action_items:
                f.write(f"Summary: {item['summary']}\n")
                f.write(f"Assignee: {item.get('assignee', 'N/A')}\n")
                f.write(f"Details: {item.get('details', 'N/A')}\n\n")

            f.write("\n--- Decisions ---\n")
            decisions = extracted_data.get("decisions", [])
            if not decisions:
                f.write("No decisions found.\n")
            for item in decisions:
                f.write(f"Summary: {item['summary']}\n")
                f.write(f"Context: {item.get('context', 'N/A')}\n\n")
        print("Output saved to meeting_summary.txt")

    else:
        print("Invalid output format specified.")


# --- MAIN WORKFLOW ---
def main():
    """Main function to run the entire process."""
    
    transcript = """
    Sarah: So, the user story for the new search bar... are we good to go on that?

    Mark: The search? Yeah, I mean... I'm a little worried about the performance. Like, on the client side.

    Sarah: Okay, performance. So, what's the hang-up there? Is it the API or the UI?

    Mark: Both, kinda. The API is a bit slow. And on the front end, if we're constantly hitting the API as they type, that's gonna... that's gonna slow things down.

    Sarah: Right, right. So what if we... what if we add a debounce? We talked about that, right? A debounce on the input.

    Mark: Yeah, we could do that. That'll help. But the API itself... like, I think Alex needs to look at the database queries. They're just not optimized for this.

    Sarah: Alex... okay. I'll flag that for him. So, for you, Mark, the debounce... that's a go?

    Mark: Yeah, I'll build the debounce. That's a task for me. But can you... can you just confirm that we're using a single endpoint? Because the last time we did this, we had, like, three different ones for search.

    Sarah: Oh, good catch. Okay. I'll make a note to check with the API docs to make sure it's a single endpoint.

    Mark: Cool. And also, for the UI, for the design... when the search bar is empty, what's supposed to be there? Because right now, it's just blank.

    Sarah: It should show a list of recent searches. We have the designs for that, right? Maria sent them over.

    Mark: Oh, did she? Okay. I didn't see that. Can you resend them to me?

    Sarah: Yeah, I'll do that. So, three things for me, then: flag the database query for Alex, check the API docs, and resend the designs to you. And for you, Mark, you're building the debounce.

    Mark: Sounds like a plan.
    """
    
    output_format = "excel"  # Change to "json" or "text" as needed

    print("Step 1: Using hardcoded transcript.")
    if not transcript:
        print("Transcript is empty. Exiting.")
        return

    print("Transcript loaded successfully.")

    print("\nStep 2: Extracting action items...")
    extracted_data = extract_action_items(transcript)
    
    if not extracted_data.get("action_items") and not extracted_data.get("decisions"):
        print("No action items or decisions found.")
        return

    print(f"\nFound {len(extracted_data.get('action_items', []))} action item(s) and {len(extracted_data.get('decisions', []))} decision(s).")
    
    print("\nStep 3: Saving output...")
    save_output(extracted_data, output_format)


if __name__ == "__main__":
    main()