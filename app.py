import streamlit as st
import os
import tempfile
import json
from utils.pipelinev2 import process_pdf_to_chunks
from utils.summarizer import summarize_full_text
from utils.term_extractor import extract_key_terms
from utils.quiz_generator import generate_quiz, parse_quiz

def friendly_error(error_text) -> str:
    text = str(error_text)
    low = text.lower()
    if "not set" in low:
        return "Enter your Groq API key in the sidebar."
    if "invalid_api_key" in low or "401" in low:
        return "Invalid API key. Check your Groq key in the sidebar."
    if "429" in low or "rate_limit" in low:
        return "API limit reached. Please try again later."
    return text[:200]

MAX_PAGES = 20

st.set_page_config(
    page_title="RevisAI - PDF Study Assistant",
    page_icon="📚",
    layout="wide"
)

st.title("📚 RevisAI: PDF Processing & Study Assistant")
st.markdown("Upload a PDF document to extract text, create chunks, generate summaries, extract key terms, and test your knowledge!")

# Sidebar controls
st.sidebar.header("Configuration")
chunk_size = st.sidebar.slider("Chunk Size", min_value=500, max_value=8000, value=6000, step=100)
chunk_overlap = st.sidebar.slider("Chunk Overlap", min_value=50, max_value=500, value=250, step=25)
summary_length = st.sidebar.selectbox("Summary Length", options=["short", "medium", "detailed"], index=1)
user_key = st.sidebar.text_input("Groq API key", type="password")
# File upload
uploaded_file = st.file_uploader("Upload a PDF file", type=["pdf"])

if st.button("Try the sample (no API key needed)"):
    st.session_state.show_demo = True

if uploaded_file is not None:
    st.session_state.show_demo = False
    # Clear stored results if file or configuration changes
    file_config_key = (uploaded_file.name, uploaded_file.size, chunk_size, chunk_overlap, summary_length)
    if st.session_state.get("file_config") != file_config_key:
        st.session_state.file_config = file_config_key
        st.session_state.summary = None
        st.session_state.chunk_errors = None
        st.session_state.key_terms = None
        st.session_state.quiz = None
        st.session_state.quiz_checked = False
        st.session_state.quiz_answers = {}

    # Save uploaded file to a temporary location
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        tmp_file.write(uploaded_file.getvalue())
        tmp_file_path = tmp_file.name

    try:
        with st.spinner("Extracting text and chunking PDF..."):
            pipeline_result = process_pdf_to_chunks(
                tmp_file_path,
                chunk_size=chunk_size,
                chunk_overlap=chunk_overlap
            )

        if not pipeline_result.get("success"):
            st.error(f"Error processing PDF: {pipeline_result.get('error', 'Unknown error')}")
        else:
            page_count = pipeline_result.get("page_count", 0)
            if page_count > MAX_PAGES:
                st.error(f"PDF page count ({page_count}) exceeds the maximum limit of {MAX_PAGES} pages.")
                st.stop()

            st.success(f"Successfully processed **{uploaded_file.name}**! ({page_count} pages, {pipeline_result.get('total_chunks', 0)} chunks)")

            # Build full_text once
            full_text = "\n\n".join([p["text"] for p in pipeline_result.get("pages", [])])

            # Tabs for different features
            tab1, tab2, tab3, tab4 = st.tabs(["📄 Extracted Text", "🧩 Chunks", "📝 Summary", "🎓 Quiz & Terms"])

            with tab1:
                st.subheader("Extracted Full Text")
                st.text_area("Full Text", full_text, height=400)

            with tab2:
                chunks = pipeline_result.get("chunks", [])
                st.subheader(f"Generated Chunks ({len(chunks)})")
                for i, chunk in enumerate(chunks):
                    with st.expander(f"Chunk {i+1} ({len(chunk)} chars)"):
                        st.write(chunk)

            with tab3:
                st.subheader("AI Summary")
                if st.session_state.get("summary"):
                    st.info("Summary already generated.")
                elif st.button("Generate Summary"):
                    progress_bar = st.progress(0.0)

                    def update_progress(done, total):
                        if total > 0:
                            progress_bar.progress(done / total)

                    with st.spinner("Generating summary across chunks..."):
                        summary_res = summarize_full_text(
                            pipeline_result.get("chunks", []),
                            length=summary_length,
                            progress_callback=update_progress,
                            api_key=user_key
                        )
                        progress_bar.empty()
                        if summary_res.get("error"):
                            st.error(friendly_error(summary_res['error']))
                        else:
                            st.session_state.summary = summary_res.get("summary")
                            st.session_state.chunk_errors = summary_res.get("chunk_errors")

                # Render summary outside button block if present
                if st.session_state.get("summary"):
                    if st.session_state.get("chunk_errors"):
                        first_err = st.session_state["chunk_errors"][0]
                        st.warning(friendly_error(first_err))
                    st.markdown(st.session_state.summary)

            with tab4:
                st.subheader("Key Terms & Quiz")
                col1, col2 = st.columns(2)

                with col1:
                    if st.button("Extract Key Terms"):
                        with st.spinner("Extracting key terms..."):
                            try:
                                terms = extract_key_terms(full_text)
                                st.session_state.key_terms = terms
                            except Exception as e:
                                st.error(f"Error extracting key terms: {e}")

                    # Render key terms outside button block if present
                    if st.session_state.get("key_terms") is not None:
                        if len(st.session_state.key_terms) > 0:
                            import pandas as pd
                            df = pd.DataFrame(st.session_state.key_terms)
                            # Rename columns to match expected "Term" and "Frequency"
                            df = df.rename(columns={"term": "Term", "frequency": "Frequency"})
                            st.dataframe(df, use_container_width=True, hide_index=True)
                        else:
                            st.info("No key terms found")
           
                with col2:
                    if st.session_state.get("quiz"):
                        st.info("Quiz already generated.")
                    elif st.button("Generate Quiz"):
                        if not st.session_state.get("summary"):
                            st.warning("Generate the summary first")
                        else:
                            with st.spinner("Generating quiz questions..."):
                                try:
                                    quiz_res = generate_quiz(st.session_state.summary, api_key=user_key)
                                    if isinstance(quiz_res, dict) and quiz_res.get("error"):
                                        st.error(friendly_error(quiz_res["error"]))
                                    else:
                                        st.session_state.quiz = quiz_res
                                        st.session_state.quiz_checked = False
                                        st.session_state.quiz_answers = {}
                                        # Clear old radio keys quiz_q0, quiz_q1... from st.session_state
                                        for key in list(st.session_state.keys()):
                                            if key.startswith("quiz_q"):
                                                del st.session_state[key]
                                except Exception as e:
                                    st.error(friendly_error(e))

                    # Render quiz outside button block if present
                    if st.session_state.get("quiz") is not None:
                        quiz_data = parse_quiz(st.session_state.quiz)
                        if not quiz_data:
                            st.warning("No valid questions found in the generated quiz.")
                        else:
                            st.markdown("### Test Your Knowledge")

                            # Initialize quiz answers if not present
                            if "quiz_answers" not in st.session_state:
                                st.session_state.quiz_answers = {}

                            correct_count = 0
                            for i, q in enumerate(quiz_data):
                                st.write(f"**Question {i+1}:** {q['question']}")

                                # Prepare options A) text
                                options = [f"{k}) {v}" for k, v in q['options'].items()]

                                # Use radio button for selection
                                choice = st.radio(
                                    label=f"q{i}",
                                    options=options,
                                    index=None,
                                    key=f"quiz_q{i}",
                                    label_visibility="collapsed"
                                )

                                # If checked, show feedback
                                if st.session_state.get("quiz_checked"):
                                    user_letter = choice[0] if choice else None
                                    correct_letter = q['correct_answer']

                                    if user_letter == correct_letter:
                                        st.success(f"Correct! ({correct_letter})")
                                        correct_count += 1
                                    elif user_letter is None:
                                        st.warning(f"Not answered. Correct answer was {correct_letter}.")
                                    else:
                                        st.error(f"Wrong. Your answer: {user_letter}. Correct: {correct_letter}.")
                                st.divider()

                            if not st.session_state.get("quiz_checked"):
                                if st.button("Check Answers"):
                                    st.session_state.quiz_checked = True
                                    st.rerun()
                            else:
                                st.info(f"**Your Score: {correct_count}/{len(quiz_data)}**")
                                if st.button("Reset Quiz"):
                                    st.session_state.quiz_checked = False
                                    # Clear radio button states via session_state
                                    for i in range(len(quiz_data)):
                                        if f"quiz_q{i}" in st.session_state:
                                            del st.session_state[f"quiz_q{i}"]
                                    st.rerun()

            if (st.session_state.get("summary")
                    and st.session_state.get("key_terms")
                    and st.session_state.get("quiz")):
                if st.button("Save as sample (dev only)"):
                    sample = {
                        "source": uploaded_file.name,
                        "summary": st.session_state.summary,
                        "key_terms": st.session_state.key_terms,
                        "quiz": st.session_state.quiz,
                    }  
                    os.makedirs("demo", exist_ok=True)
                    with open("demo/sample.json", "w", encoding="utf-8") as f:
                        json.dump(sample, f, indent=2, ensure_ascii=False)
                    st.success("Saved demo/sample.json")
            

    finally:
        # Clean up temporary file
        if os.path.exists(tmp_file_path):
            os.remove(tmp_file_path)
elif st.session_state.get("show_demo"):
    try:
        with open("demo/sample.json", "r", encoding="utf-8") as f:
            sample = json.load(f)
        st.info(f"This is a pre-generated sample result for **{sample['source']}**. No API call is made.")
        st.markdown(sample['summary'])
        import pandas as pd
        df = pd.DataFrame(sample['key_terms'])
        df = df.rename(columns={"term": "Term", "frequency": "Frequency"})
        st.dataframe(df, use_container_width=True, hide_index=True)
        if st.button("Close sample"):
            st.session_state.show_demo = False
            st.rerun()
    except Exception as e:
        st.error(f"Could not load demo sample: {e}")
else:
    st.info("Please upload a PDF file using the file uploader above to get started.")
