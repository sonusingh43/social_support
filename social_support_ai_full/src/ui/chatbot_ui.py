import streamlit as st
import requests
from uuid import uuid4

API_BASE = 'http://localhost:5010/api'

st.set_page_config(page_title='Social Support AI - Chatbot', layout='wide')
st.title('Social Support AI — Chatbot Interface')

if 'application_id' not in st.session_state:
    st.session_state.application_id = None
if 'messages' not in st.session_state:
    st.session_state.messages = []

st.sidebar.header('Application control')
if st.sidebar.button('New application'):
    st.session_state.application_id = str(uuid4())
    st.sidebar.success('Created id: ' + st.session_state.application_id)

st.sidebar.write('Or paste existing application id:')
appid = st.sidebar.text_input('Application id', value=st.session_state.application_id or '')
if appid:
    st.session_state.application_id = appid

st.sidebar.markdown('---')
files = st.sidebar.file_uploader('Upload files (PDF, Excel, Resume)', accept_multiple_files=True)

if st.sidebar.button('Upload and process'):
    if not st.session_state.application_id:
        st.sidebar.error('Create or enter application id first')
    else:
        files_payload = []
        for f in files:
            files_payload.append(('files', (f.name, f.read(), f.type)))
        data = {'applicant_name': 'chat_user', 'applicant_email': 'chat@example.com', 'application_id': st.session_state.application_id}
        r = requests.post(f"{API_BASE}/applications/submit", data=data, files=files_payload)
        if r.ok:
            st.sidebar.success('Uploaded and processed')
        else:
            st.sidebar.error('Upload failed: ' + str(r.status_code))

st.markdown('### Chat')
for m in st.session_state.messages:
    if m['role'] == 'user':
        st.markdown(f"**You:** {m['text']}")
    else:
        st.markdown(f"**Assistant:** {m['text']}")
with st.form('msg_form', clear_on_submit=True):
    q = st.text_input('Ask a question about your uploaded documents')
    submitted = st.form_submit_button('Send')
if submitted and q:
    st.session_state.messages.append({'role':'user','text':q})
    resp = requests.post(f"{API_BASE}/chat", data={'application_id': st.session_state.application_id, 'message': q})
    if resp.ok:
        ans = resp.json().get('answer','')
    else:
        ans = 'Server error: ' + str(resp.status_code)
    st.session_state.messages.append({'role':'assistant','text':ans})
    st.experimental_rerun()
