from dotenv import load_dotenv
import requests
from geopy.geocoders import Nominatim

import streamlit as st
from pydantic_ai import Agent
from pydantic_ai.models.google import GoogleModel

load_dotenv()

model = GoogleModel('gemini-1.5-flash')
agent = Agent(model)

def init_page():
    st.set_page_config(
        page_title="PYC ACTIONS",
        page_icon="🦜"
    )
    st.header("PYDANTIC-AI ACTIONS TEST")
    # st.sidebar.title("Opções")

@agent.tool_plain()
def get_city_geolocation(city: str) -> dict:
    geolocator = Nominatim(user_agent="pydantic-ai-demo")
    try:
        location = geolocator.geocode(city)
        if location:
            latitude = location.latitude
            longitude = location.longitude
        else:
            return {"error": f"Could not find location for city: {city}"}
    except Exception as e:
        return {"error": f"An error occurred during geocoding: {e}"}

    return {
        "latitude": location.latitude,
        "longitude": location.longitude
    }

@agent.tool_plain()
def get_weather_info(latitude: float, longitude:float) -> str:
    url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current=temperature_2m,weather_code"
    responses = requests.get(url)
    return responses.json()

def clear_messages():
    st.session_state.messages = []

def init_messages():
    clear_button = st.sidebar.button("Limpar conversas",
                                     on_click=clear_messages)
    if "messages" not in st.session_state:
        st.session_state.messages = []


def main():
    init_page()
    init_messages()

    if user_input := st.chat_input("Pergunte aqui:"):
        # st.session_state.messages.append(user_input)
        with st.spinner("Pesquisando..."):
            with st.chat_message('user'):
                st.markdown(user_input)
            result = agent.run_sync(user_input, message_history=st.session_state.messages)
            st.session_state.messages = result.all_messages()
            with st.chat_message('assistant'):
                st.markdown(result.output)
                # st.session_state.messages.append(result.output)

    # messages = st.session_state.get('messages', [])
    # for message in messages:
    #     with st.chat_message('user'):
    #         st.markdown(message)


    # Monitor user input
    # if user_input := st.chat_input("Pergunte aqui:"):
    #     st.session_state.messages.append(user_input)
    #     if st.session_state.get("retriever"):
    #         with st.spinner("Pesquisando..."):
    #             response = query_llm(st.session_state.retriever, user_input,
    #                                  model
    #                                  )
    #         st.session_state.messages.append(response)
    #
    # messages = st.session_state.get('messages', [])

    # for message in messages:
    #     if isinstance(message, AIMessage):
    #         with st.chat_message('assistant'):
    #             st.markdown(message.content)
    #     elif isinstance(message, HumanMessage):
    #
    #             st.markdown(message.content)

if __name__ == '__main__':
    main()
