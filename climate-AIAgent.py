import gradio as gr
import requests
import cohere

# Replace with your real API keys
COHERE_API_KEY = "I8WmNDcx4a8te4XoIq7vlWKgUTd6HNrOclQy8HE4"
OPENWEATHER_API_KEY = "a296b4b91f5633a6f5d182fa459cd4f9"

def get_weather_emoji(description):
    description = description.lower()
    if "clear" in description:
        return "☀️"
    elif "cloud" in description:
        return "☁️"
    elif "rain" in description:
        return "🌧️"
    elif "thunder" in description:
        return "⛈️"
    elif "snow" in description:
        return "❄️"
    elif "fog" in description or "mist" in description:
        return "🌫️"
    elif "haze" in description:
        return "🌁"
    elif "storm" in description:
        return "🌩️"
    else:
        return "🌍"  # Default

# Weather API function
def get_weather(country):
    url = f"http://api.openweathermap.org/data/2.5/weather?q={country}&appid={OPENWEATHER_API_KEY}&units=metric"
    response = requests.get(url).json()

    if response.get("cod") != 200:
        return None, f"⚠️ Could not get weather for {country.title()}."
    
    description = response["weather"][0]['description']
    temp = response["main"]["temp"]
    humidity = response["main"]["humidity"]
    wind = response["wind"]["speed"]
    
    emoji = get_weather_emoji(description)  # 👈 use emoji mapper here

    weather_report = (
        f"{emoji} Description: {description}\n"
        f"🌡️ Temperature: {temp} °C\n"
        f"💧 Humidity: {humidity}%\n"
        f"🌬️ Wind Speed: {wind} m/s\n"
    )

    return (description, temp, humidity, wind), weather_report

def chatbot(country):
    weather_data, weather_report = get_weather(country)
    if not weather_data:
        return weather_report

    description, temp, humidity, wind = weather_data

    prompt = (
        f"The current temperature in {country} is {temp}°C, "
        f"humidity is {humidity}%, and wind speed is {wind} m/s.\n\n"
        "Suggest up to 3 climate solutions suitable for this country's current climate."
    )

    try:
        co = cohere.Client(COHERE_API_KEY)
        response = co.generate(prompt=prompt, max_tokens=300)
        suggestions = response.generations[0].text.strip()
    except Exception as e:
        suggestions = f"⚠️ Error fetching suggestions: {e}"

    return f"{weather_report}\n🌱 Climate Solutions:\n{suggestions}"

# Custom CSS for background image
custom_css = """
.gradio-container {
    background-image: url("https://media.istockphoto.com/id/1280037511/photo/half-alive-and-half-dead-tree-standing-in-the-areas-of-landscape-the-concept-of-climate-has.jpg?s=612x612&w=0&k=20&c=DTHEcGpVQs8bBYeBVsiYZR4RKpsQHRkIZ8GxzZx4cnw=");
    background-size: cover;
    background-repeat: no-repeat;
    background-attachment: fixed;
    background-position: center;
    padding: 20px;
}

.output_class, .input_class {
    background-color: rgba(255, 255, 255, 0.85);  /* translucent background for text */
    border-radius: 10px;
    padding: 10px;
}
"""

# Gradio Interface
gr.Interface(
    fn=chatbot,
    inputs="text",
    outputs=gr.Textbox(lines=10, label="Response"),
    title="🌍 Climate Chatbot",
    description="Enter a country name to get live climate data and eco-solutions!",
    theme="default",
    css=custom_css
).launch(share=True)