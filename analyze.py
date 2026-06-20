import google.generativeai as genai
import json
import PIL.Image

keys = json.load(open('data/ai_keys.json'))
genai.configure(api_key=keys.get('gemini'))
model = genai.GenerativeModel('gemini-2.0-flash')
import glob
img = PIL.Image.open(glob.glob("*.webp")[0])
prompt = "Describe the GUI shown in this image in extreme, meticulous detail. What are the exact colors, shapes, layout structure, typography, glow effects? Provide specific details on how to build this in Python tkinter."
response = model.generate_content([img, prompt])
print(response.text)
