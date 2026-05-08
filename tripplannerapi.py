import streamlit as st
import requests
import googlemaps
from openai import OpenAI
from dotenv import load_dotenv
import os


# Setup
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


gmaps = googlemaps.Client(key=os.getenv("GMAPS_API_KEY"))


# 2. Helper functions
def get_weather(city, days):
    url = f"http://api.openweathermap.org/data/2.5/forecast?q={city}&units=metric&appid={os.getenv("WEATHER_API_KEY")}"
    response = requests.get(url)
    data = response.json()

    if "list" not in data:
        return ["Weather unavailable"] * days

    daily_forecast = []
    for i in range(days):
        if i*8 < len(data['list']):
            weather = data['list'][i*8]['weather'][0]['description']
            temp = data['list'][i*8]['main']['temp']
            daily_forecast.append(f"Day {i+1}: {weather}, avg temp {temp}°C")
    return daily_forecast


def get_poi(city, interests, max_results=5):
    poi_list = []
    type_mapping = {
        "museums": "museum",
        "parks": "park",
        "food": "restaurant",
        "cafes": "cafe",
        "shopping": "shopping_mall",
        "art galleries": "art_gallery",
        "amusement": "amusement_park",
        "aquarium": "aquarium",
        "historic sites": "tourist_attraction"
    }
    for interest in interests:
        place_type = type_mapping.get(interest, "")
        results = gmaps.places(query=f"{interest} in {city}", type=place_type)
        for place in results.get('results', [])[:max_results]:
            poi_list.append(place['name'])
    return poi_list


def generate_itinerary(city, days, interests, weather_forecast, poi_list):
    prompt = f"""
         you are a warm trip planner, please pay attentionto uder requests.
         the destination is {city}.
         the number of days if {days}. Please do not rush them and balance the thigns to do in a day.
         the interests are {interests}.
         the weather is {weather_forecast}. Please plan according to the weather.
         the point of interests is {poi_list}. You can also suggest some otehr ones not in the list.
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
        max_tokens=2000
    )
    return response.choices[0].message.content.strip()



# 3. Streamlit UI

#interface user input
st.title("Trip planner using AI")
st.write("I will give you an itenerary for your trip. Relax and enjoy!")

st.sidebar.title("Please customize your preference")
destination = st.sidebar.text_area("Destination")
interests = st.sidebar.multiselect(
    "Select your interests",
    [
    "museums",
    "parks",
    "food",
    "cafes",
    "shopping",
    "art galleries",
    "amusement",
    "aquarium",
    "historic sites"
    ],
    default=["museums", "food"]
)


num_days = st.sidebar.number_input("How many days?", min_value=1, max_value=20, value=3)

if st.button("Generate Itinerary"):
    with st.spinner("Fetching weather..."):
        weather = get_weather(destination, num_days)

    with st.spinner("Fetching point of interest"):
        poi = get_poi(destination, interests)

    with st.spinner("generate your trip itenerary."):
        itenerary = generate_itinerary(destination, num_days, interests, weather, poi)
        st.subheader("This is the inteinerary. Enjoy!")
        st.write(itenerary)
#call APIs
