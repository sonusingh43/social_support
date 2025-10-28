import streamlit as st
import requests

API_ADMIN = 'http://localhost:5010/admin'

st.set_page_config(page_title='Social Support AI - Reviewer')
st.title('Reviewer Dashboard')

if st.button('Load next for review'):
    r = requests.get(f"{API_ADMIN}/review/next")
    if r.ok:
        st.session_state.current = r.json()
    else:
        st.error('No items or server error')

if 'current' in st.session_state:
    data = st.session_state.current
    st.subheader('Application: ' + data.get('application_id',''))
    st.markdown('**Validation**')
    st.json(data.get('validation'))
    st.markdown('**Eligibility**')
    st.json(data.get('eligibility'))
    st.markdown('**Recommendation**')
    st.text(data.get('recommendation',''))
    st.markdown('**Explanation**')
    st.json(data.get('explanation',{}))
    override = st.selectbox('Override decision', options=[0,1], format_func=lambda x: 'Decline' if x==0 else 'Approve')
    notes = st.text_area('Notes')
    reviewer = st.text_input('Reviewer', value='reviewer@example.com')
    if st.button('Submit review'):
        payload = {'application_id': data.get('application_id'), 'reviewer': reviewer, 'override_label': override, 'notes': notes}
        r = requests.post(f"{API_ADMIN}/review/submit", json=payload)
        if r.ok:
            st.success('Review saved')
            st.session_state.pop('current', None)
