import streamlit as st
import os
import requests
import json
import base64

st.set_page_config(page_title="Voice Cloner Mini", page_icon="🎙️", layout="wide")
st.title("🎙️ Voice Cloner Mini")
st.caption("Record your voice, clone it, and generate speech with ElevenLabs API.")

EL_KEY = os.getenv("ELEVENLABS_API_KEY", "")

DEMO_VOICES = {
    "Rachel (Female, Calm)":   "21m00Tcm4TlvDq8ikWAM",
    "Antoni (Male, Warm)":     "ErXwobaYiN019PkySvjV",
    "Josh (Male, Deep)":       "TxGEqnHWrfWFTfGW9XjX",
    "Elli (Female, Emotional)":"MF3mGyEYCl7XYWbV9V6O",
    "Sam (Male, Raspy)":       "yoZ06aMxZJJ28mfd3POQ",
}

def generate_speech(text, voice_id, api_key, stability=0.5, similarity=0.75):
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {"xi-api-key": api_key, "Content-Type": "application/json"}
    data = {
        "text": text,
        "model_id": "eleven_monolingual_v1",
        "voice_settings": {"stability": stability, "similarity_boost": similarity}
    }
    try:
        resp = requests.post(url, headers=headers, json=data, timeout=30)
        if resp.status_code == 200:
            return resp.content, None
        else:
            return None, f"API Error {resp.status_code}: {resp.text[:200]}"
    except Exception as e:
        return None, str(e)

def clone_voice(name, audio_bytes, api_key):
    url = "https://api.elevenlabs.io/v1/voices/add"
    headers = {"xi-api-key": api_key}
    files = {"files": ("voice_sample.wav", audio_bytes, "audio/wav")}
    data = {"name": name, "description": "Cloned via Voice Cloner Mini"}
    try:
        resp = requests.post(url, headers=headers, files=files, data=data, timeout=30)
        if resp.status_code == 200:
            return resp.json().get("voice_id"), None
        else:
            return None, f"Clone Error: {resp.text[:200]}"
    except Exception as e:
        return None, str(e)

col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("Step 1: Voice Source")
    
    mode = st.radio("Mode", ["Use Pre-built Voice (Demo)", "Upload Audio File", "Clone Your Voice"])
    
    voice_id = None
    
    if mode == "Use Pre-built Voice (Demo)":
        selected = st.selectbox("Choose Voice", list(DEMO_VOICES.keys()))
        voice_id = DEMO_VOICES[selected]
        st.success(f"Using: {selected}")
    
    elif mode == "Upload Audio File":
        audio_file = st.file_uploader("Upload voice sample (.mp3, .wav, .m4a)", 
                                       type=['mp3','wav','m4a','ogg'])
        voice_name = st.text_input("Name this voice", "My Voice")
        if audio_file and EL_KEY:
            if st.button("Clone from Upload"):
                with st.spinner("Cloning voice..."):
                    vid, err = clone_voice(voice_name, audio_file.read(), EL_KEY)
                if vid:
                    st.session_state.cloned_voice_id = vid
                    st.success(f"Voice cloned! ID: {vid}")
                else:
                    st.error(err)
        elif audio_file and not EL_KEY:
            st.warning("ElevenLabs API key required for voice cloning.")
        voice_id = st.session_state.get('cloned_voice_id')
    
    elif mode == "Clone Your Voice":
        st.info("Record a 10-30 second audio clip of yourself speaking clearly.")
        st.write("**Tips for best results:**")
        st.write("- Speak clearly at normal pace")
        st.write("- Avoid background noise") 
        st.write("- Use a clear microphone")
        
        audio_file = st.file_uploader("Upload recorded audio (.wav or .mp3)", type=['wav','mp3'])
        voice_name = st.text_input("Name your cloned voice", "Puru's Voice")
        
        if audio_file and EL_KEY:
            if st.button("Clone Voice", type="primary"):
                with st.spinner("Processing voice clone..."):
                    vid, err = clone_voice(voice_name, audio_file.read(), EL_KEY)
                if vid:
                    st.session_state.cloned_voice_id = vid
                    st.success(f"Voice cloned successfully!")
                    voice_id = vid
                else:
                    st.error(f"Cloning failed: {err}")
        voice_id = st.session_state.get('cloned_voice_id', voice_id)

with col2:
    st.subheader("Step 2: Generate Speech")
    
    text_input = st.text_area("Text to speak", 
        "Hello! This is my AI cloned voice speaking. Pretty impressive right? I can say anything you type here.",
        height=120)
    
    col_s, col_b = st.columns([1,1])
    with col_s:
        stability = st.slider("Stability", 0.0, 1.0, 0.5, 0.05,
                               help="Higher = more consistent, Lower = more expressive")
    with col_b:
        similarity = st.slider("Clarity", 0.0, 1.0, 0.75, 0.05,
                                help="Higher = closer to original voice")
    
    if not EL_KEY:
        api_key_in = st.text_input("ElevenLabs API Key", type="password",
            help="Get free key at elevenlabs.io — 10,000 chars/month free")
        active_key = api_key_in
    else:
        active_key = EL_KEY
    
    gen_btn = st.button("Generate Speech", type="primary",
                        disabled=not (voice_id and text_input.strip()))
    
    if not voice_id:
        st.warning("Select a voice source in Step 1 first.")
    
    if gen_btn and voice_id and text_input and active_key:
        with st.spinner("Generating audio..."):
            audio_bytes, err = generate_speech(text_input, voice_id, active_key,
                                                stability, similarity)
        if audio_bytes:
            st.success("Audio generated!")
            st.audio(audio_bytes, format='audio/mp3')
            st.download_button("Download Audio", audio_bytes, 
                               file_name="cloned_voice.mp3", mime="audio/mp3")
        else:
            st.error(f"Generation failed: {err}")
    elif gen_btn and not active_key:
        st.error("Please enter your ElevenLabs API key.")

st.divider()
st.subheader("About ElevenLabs")
st.write("ElevenLabs offers **10,000 free characters/month** on the free tier. Get your key at [elevenlabs.io](https://elevenlabs.io)")
st.caption("Puru Mehra | github.com/purumehra1/voice-cloner-mini")
