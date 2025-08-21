import tkinter as tk
from tkinter import scrolledtext
from PIL import Image, ImageTk
import threading
import time
import speech_recognition as sr
from gtts import gTTS
import playsound
import os
import requests
from bs4 import BeautifulSoup
import itertools

# Initialize the main window
root = tk.Tk()
root.title("JARVIS AI Assistant")
root.geometry("1000x700")

# Load and display background image
image_path = "C:\\Users\\Arif\\Downloads\\jarvis.jpg"  # Update with your local image path
image = Image.open(image_path)
image = image.resize((1000, 700), Image.Resampling.LANCZOS)
background_image = ImageTk.PhotoImage(image)
background_label = tk.Label(root, image=background_image)
background_label.place(x=0, y=0, relwidth=1, relheight=1)

# Overlay panels
top_panel = tk.Frame(root, bg='black', width=1000, height=50)
top_panel.place(x=0, y=0)

left_panel = tk.Frame(root, bg='black', width=200, height=700)
left_panel.place(x=0, y=0)

right_panel = tk.Frame(root, bg='black', width=200, height=700)
right_panel.place(x=800, y=0)

bottom_panel = tk.Frame(root, bg='black', width=1000, height=50)
bottom_panel.place(x=0, y=650)

# Create UI components
output_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=70, height=15, font=("Consolas", 12), bg='black', fg='lime')
output_box.place(x=220, y=350)

clock_label = tk.Label(root, text="", font=("Arial", 18), bg="black", fg="cyan")
clock_label.place(x=850, y=10)

# Animated loading label
loading_label = tk.Label(root, text="", font=("Arial", 14), bg="black", fg="lime")
loading_label.place(x=220, y=310)

# Voice output with custom sound
custom_sound_path = r"C:\Users\Arif\jarvis.py\custom_sound.mp3"  # Use absolute path

def speak(text):
    if os.path.exists(custom_sound_path):
        playsound.playsound(custom_sound_path)  # Play custom sound before response
    else:
        print(f"Custom sound not found at {custom_sound_path}")
    tts = gTTS(text=text, lang='en')
    filename = "voice.mp3"
    tts.save(filename)
    playsound.playsound(filename)
    os.remove(filename)

# Real-time clock
def update_clock():
    while True:
        current_time = time.strftime("%H:%M:%S")
        clock_label.config(text=current_time)
        time.sleep(1)

# Animated widget function
def animate_loading():
    loading_frames = itertools.cycle(["Listening.", "Listening..", "Listening..."])
    while True:
        current_frame = next(loading_frames)
        loading_label.config(text=current_frame)
        time.sleep(0.5)

# Wikipedia search
def fetch_wikipedia(query):
    search_term = query.replace('search', '').strip()
    url = f"https://en.wikipedia.org/wiki/{search_term.replace(' ', '_')}"
    response = requests.get(url)
    if response.status_code == 200:
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(response.text, 'html.parser')
        paragraphs = soup.find_all('p')
        for para in paragraphs:
            if para.text.strip():
                return para.text.strip()
    return "Sorry, I couldn't find information on that topic."

# Weather (using OpenWeatherMap API)
def get_weather():
    api_key = "YOUR_OPENWEATHERMAP_API_KEY"  # Replace with your API key
    city = "Chennai"
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
    response = requests.get(url)
    if response.status_code == 200:
        data = response.json()
        temp = data['main']['temp']
        desc = data['weather'][0]['description']
        weather_info = f"Weather in {city}: {temp}°C, {desc}"
        return weather_info
    return "Unable to retrieve weather information."

# Command processing
def process_command(command):
    if 'exit' in command:
        speak("Goodbye!")
        root.destroy()
    elif 'search' in command:
        result = fetch_wikipedia(command)
        output_box.insert(tk.END, f"{result}\n\n")
        speak(result)
    elif 'time' in command:
        current_time = time.strftime("%H:%M:%S")
        response = f"The current time is {current_time}"
        output_box.insert(tk.END, f"{response}\n\n")
        speak(response)
    elif 'weather' in command:
        weather_info = get_weather()
        output_box.insert(tk.END, f"{weather_info}\n\n")
        speak(weather_info)
    else:
        response = "I can help you search topics, tell the time, or get the weather."
        output_box.insert(tk.END, f"{response}\n\n")
        speak(response)

# Voice recognition
def listen():
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        output_box.insert(tk.END, "Listening...\n")
        audio = recognizer.listen(source)

    try:
        command = recognizer.recognize_google(audio)
        output_box.insert(tk.END, f"You said: {command}\n\n")
        process_command(command.lower())
    except sr.UnknownValueError:
        speak("Sorry, I didn't catch that.")
    except sr.RequestError:
        speak("Speech service is unavailable.")

# Start voice recognition in a thread
def start_listening():
    threading.Thread(target=listen).start()

# Start clock and animation in threads
timer_thread = threading.Thread(target=update_clock)
timer_thread.daemon = True
timer_thread.start()

animation_thread = threading.Thread(target=animate_loading)
animation_thread.daemon = True
animation_thread.start()

# Buttons
listen_button = tk.Button(left_panel, text="Start Listening", command=start_listening, font=("Arial", 14), bg="cyan", fg="black")
listen_button.place(x=20, y=100)

exit_button = tk.Button(left_panel, text="Exit", command=root.quit, font=("Arial", 14), bg="red", fg="white")
exit_button.place(x=20, y=160)

root.mainloop()