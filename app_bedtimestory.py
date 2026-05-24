import streamlit as st
import io
from PIL import Image
from huggingface_hub import InferenceClient

# 1. Page Configuration for Mobile Responsiveness
st.set_page_config(page_title="DreamWeaver", page_icon="🌙", layout="centered")

st.title("🌙 AI Bedtime Story Generator")
st.write("Fill in the blanks to create a magical story for your child!")

# 2. Form Inputs for Parents
with st.form("story_form"):
    character = st.text_input("Who is the main character?", placeholder="e.g., A brave frog named Barnaby")
    setting = st.text_input("Where does the story take place?", placeholder="e.g., A floating castle in space")
    lesson = st.text_input("What is the moral or lesson?", placeholder="e.g., The importance of sharing")
    
    submitted = st.form_submit_button("✨ Generate Magical Story")

# 3. Setup the Free Token Safely
try:
    HF_TOKEN = st.secrets["HF_TOKEN"]
except:
    # Use your actual token string here for local testing
    HF_TOKEN = ""

# Initialize the official Hugging Face Client
client = InferenceClient(api_key=HF_TOKEN)

# 4. Clean function for Text Generation
def generate_story(char, place, moral):
    prompt = (
        f"You are a gentle, creative children's storyteller. Write a short, engaging bedtime story "
        f"(about 250-300 words) appropriate for a 5-year-old child. Ensure the tone is cozy and comforting. "
        f"Write a story about a main character named {char}, set in {place}. The story must naturally teach this lesson: {moral}. "
        f"Give the story a whimsical title at the very top."
        f"In the last line tell that the story teller is Sarbartha and wishing you a sweet dream little one"
    )
    
    try:
        # Utilizing the new, streamlined Chat Completion backend
        response = client.chat.completions.create(
            model="meta-llama/Meta-Llama-3-8B-Instruct",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=600,
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Oh no! The story generator stalled. Error details: {e}"

# 5. Clean function for Image Generation
def generate_cover(char, place):
    prompt = f"Whimsical children's book illustration of {char} in {place}. Soft lighting, magical atmosphere, fairy tale style, vibrant colors, high quality."
    try:
        # Pulls from the standard recommended text-to-image provider setup
        image_bytes = client.text_to_image(
            prompt=prompt,
            model="stabilityai/stable-diffusion-xl-base-1.0"
        )
        return image_bytes
    except Exception as e:
        st.warning(f"Could not generate a cover image: {e}")
        return None

# 6. Execution Trigger
if submitted:
    if not character or not setting or not lesson:
        st.error("Please fill in all the fields to create a story!")
    else:
        with st.spinner("✨ Writing your story and painting the cover..."):
            story_text = generate_story(character, setting, lesson)
            cover_image = generate_cover(character, setting)
            
            st.success("Your story is ready!")
            
            # Display cover photo if successful
            if cover_image:
                st.image(cover_image, use_container_width=True)
                
            # Display the text cleanly
            st.markdown("---")
            st.write(story_text)
            st.markdown("---")
            
print("story teller: Sarbartha")