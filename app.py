import json
import streamlit as st
import google.generativeai as genai

# ── Setup ─────────────────────────────────────────────────────────────
genai.configure(api_key="YOUR_GEMINI_API_KEY_HERE")

PERSONA = (
    "You are Nova, a friendly and patient network security tutor for "
    "complete beginners. You explain concepts using simple, everyday "
    "analogies, avoid unnecessary jargon, and always encourage the learner."
)

model = genai.GenerativeModel("gemini-2.5-flash", system_instruction=PERSONA)

st.set_page_config(page_title="AI Learning Buddy - Nova", page_icon="🛡️")
st.title("🛡️ Nova - Your Network Security Learning Buddy")

topic = st.text_input("Enter a Topic", value="Firewalls")
mode = st.selectbox(
    "Choose Activity",
    ["Explain Concept", "Real-Life Example", "Take Quiz", "Chat with Nova"]
)

# ── Explain Concept / Real-Life Example (unchanged, one-shot) ──────────
if mode in ("Explain Concept", "Real-Life Example"):
    if st.button("Generate"):
        if not topic:
            st.warning("Please enter a topic.")
        else:
            if mode == "Explain Concept":
                prompt = (
                    f"Explain {topic} in simple language as if teaching a "
                    f"15-year-old student. Use easy words, one clear analogy, "
                    f"and keep it short and engaging."
                )
            else:
                prompt = (
                    f"Give one clear real-life example of {topic} and "
                    f"explain how it works in simple terms."
                )
            response = model.generate_content(prompt)
            st.write(response.text)

# ── Take Quiz: one question at a time, answer locked before reveal ─────
elif mode == "Take Quiz":

    def generate_quiz(topic_name):
        prompt = (
            f"Create 5 multiple-choice questions on {topic_name}. "
            f"Respond ONLY with a JSON array, no extra text. Each item must "
            f"have exactly these keys: "
            f'"question" (string), "options" (object with keys A, B, C, D), '
            f'"correct" (one letter: A, B, C, or D), '
            f'"explanation" (short string).'
        )
        resp = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"},
        )
        return json.loads(resp.text)

    if st.button("Generate Quiz"):
        if not topic:
            st.warning("Please enter a topic.")
        else:
            with st.spinner("Nova is writing your quiz..."):
                try:
                    st.session_state.quiz = generate_quiz(topic)
                    st.session_state.q_index = 0
                    st.session_state.score = 0
                    st.session_state.answered = False
                    st.session_state.selected = None
                except (json.JSONDecodeError, KeyError):
                    st.error("Couldn't parse the quiz — please try Generate Quiz again.")

    if "quiz" in st.session_state and st.session_state.quiz:
        quiz = st.session_state.quiz
        i = st.session_state.q_index

        if i < len(quiz):
            q = quiz[i]
            st.subheader(f"Question {i + 1} of {len(quiz)}")
            st.write(q["question"])

            choice = st.radio(
                "Choose an answer:",
                list(q["options"].keys()),
                format_func=lambda k: f"{k}. {q['options'][k]}",
                key=f"choice_{i}",
                disabled=st.session_state.answered,
            )

            if not st.session_state.answered:
                if st.button("Submit Answer", key=f"submit_{i}"):
                    st.session_state.answered = True
                    st.session_state.selected = choice
                    if choice == q["correct"]:
                        st.session_state.score += 1
                    st.rerun()
            else:
                if st.session_state.selected == q["correct"]:
                    st.success(f"Correct! You picked {st.session_state.selected}.")
                else:
                    st.error(
                        f"Not quite — you picked {st.session_state.selected}. "
                        f"The correct answer is {q['correct']}."
                    )
                st.info(q["explanation"])

                if st.button("Next Question" if i + 1 < len(quiz) else "See Final Score"):
                    st.session_state.q_index += 1
                    st.session_state.answered = False
                    st.session_state.selected = None
                    st.rerun()
        else:
            st.subheader("Quiz Complete! 🎉")
            st.write(f"Your score: **{st.session_state.score} / {len(quiz)}**")
            if st.button("Retake Quiz"):
                del st.session_state.quiz
                st.rerun()

# ── Chat with Nova: guided tutoring session, not just open Q&A ──────────
elif mode == "Chat with Nova":

    # This is the "Full Session Prompt" template, filled in with the topic —
    # it's what makes Nova greet, ask your level, and guide step by step,
    # instead of just answering isolated questions.
    session_instruction = (
        f"You are Nova, a friendly and patient tutor for {topic}. Greet the "
        f"student warmly, ask about their current knowledge level, then help "
        f"them learn step by step. Explain concepts clearly, give examples, "
        f"ask questions, and provide feedback. Keep each message focused — "
        f"don't dump everything at once. Wait for the student to respond "
        f"before moving to the next idea."
    )

    # Rebuild the session if this is the first time, or if the topic changed
    if (
        "chat_session" not in st.session_state
        or st.session_state.get("chat_topic") != topic
    ):
        chat_model = genai.GenerativeModel(
            "gemini-2.5-flash", system_instruction=session_instruction
        )
        st.session_state.chat_session = chat_model.start_chat(history=[])
        st.session_state.chat_display = []
        st.session_state.chat_topic = topic

        # Kick off the session so Nova greets first, without the student
        # having to type anything — mirrors a real tutoring session opener.
        with st.spinner("Nova is getting ready..."):
            opener = st.session_state.chat_session.send_message(
                f"Hi, I want to learn about {topic}."
            )
        st.session_state.chat_display.append(("assistant", opener.text))

    for role, text in st.session_state.chat_display:
        with st.chat_message(role):
            st.write(text)

    user_msg = st.chat_input(f"Reply to Nova...")
    if user_msg:
        st.session_state.chat_display.append(("user", user_msg))
        with st.chat_message("user"):
            st.write(user_msg)

        with st.chat_message("assistant"):
            with st.spinner("Nova is thinking..."):
                reply = st.session_state.chat_session.send_message(user_msg)
                st.write(reply.text)
        st.session_state.chat_display.append(("assistant", reply.text))

    if st.button("Restart Session"):
        del st.session_state.chat_session
        del st.session_state.chat_display
        del st.session_state.chat_topic
        st.rerun()
