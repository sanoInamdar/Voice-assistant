import os
import pyttsx3
import speech_recognition as sr
import datetime
import webbrowser
import sys
import requests
import eel

# Initialize Eel
eel.init("www")

# Initialize pyttsx3 for speech synthesis
engine = pyttsx3.init()
r = sr.Recognizer()
voices = engine.getProperty('voices')

def speak(text):
    """Speak the given text."""
    engine.setProperty('voice', voices[0].id)  # Use a python male voice
    engine.setProperty('rate', 135)  # Set speech rate
    engine.setProperty('volume', 1.0)  # Set volume to max
    engine.say(text)
    engine.runAndWait()

def takecommand():
    """Capture a voice command from the user."""
    with sr.Microphone() as source:
        print("Adjusting for ambient noise...")
        r.adjust_for_ambient_noise(source, duration=1)
        print("Listening...")
        try:
            audio = r.listen(source, timeout=3, phrase_time_limit=5)
            print("Recognizing...")
            command = r.recognize_google(audio, language='en-in')
            print(f"User said: {command}\n")
            return command.lower()
        except sr.UnknownValueError:
            speak("Sorry, I didn't catch that. Please try again.")
            return "none"
        except sr.RequestError as e:
            speak("Sorry, my speech service is down.")
            return f"Could not request results; {e}"
        except Exception as e:
            print(f"An error occurred: {e}")
            return "none"

def fetch_wikipedia_summary(query):
    """Fetch a summary from Wikipedia."""
    article_title = query.replace(" ", "_")
    url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{article_title}"
    response = requests.get(url)
 
    if response.status_code == 200:
        data = response.json()
        if 'extract' in data:
            summary = data['extract']
            summary_words = summary.split()[:50]  # Limit to 50 words
            return ' '.join(summary_words) + '...'
        else:
            return "Summary not available."
    else:
        return "Error: Unable to fetch data from Wikipedia."

@eel.expose
def process_command(user_command=None):
    """Process the given command, either from voice or text."""
    if user_command:
        command = user_command.lower()
    else:
        command = takecommand()

    if command == "none":
        return "none"

    if 'time' in command:
        current_time = datetime.datetime.now().strftime("%I:%M %p")
        response = f"The current time is {current_time}"
        speak(response)

    elif 'open google' in command:
        speak("Opening Google")
        webbrowser.open("https://www.google.com")
        response = "Opening Google"

    elif 'open youtube' in command:
        speak("Opening YouTube")
        webbrowser.open("https://www.youtube.com")
        response = "Opening YouTube"

    elif 'play music' in command:
        music_dir = 'C:\\Users'
        if os.path.exists(music_dir):
            songs = os.listdir(music_dir)
            if songs:
                speak("Playing music")
                os.startfile(os.path.join(music_dir, songs[0]))
                response = "Playing music"
            else:
                speak("No music files found.")
                response = "No music files found."
        else:
            response = "Music directory not found."
            speak(response)

    elif 'who is' in command or 'what is' in command:
        query = command.replace('who is', '').replace('what is', '').strip()
        if query:
            speak(f"Searching for {query}")
            summary = fetch_wikipedia_summary(query)
            speak(summary)
            response = summary
        else:
            speak("Please specify who or what you want to know about.")
            response = "Please specify who or what you want to know about."

    elif 'exit' in command or 'quit' in command or 'stop' in command:
        speak("Goodbye! Have a nice day.")
        sys.exit()

    else:
        response = "I'm sorry, I can't help with that yet. Please try something else."
        speak(response)

    return response

def main():
    """Start the Eel app."""
    eel.start('index.html', mode='edge', host='localhost', block=True)

if __name__ == "__main__":
    main()
