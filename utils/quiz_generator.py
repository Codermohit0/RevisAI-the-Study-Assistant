from langchain_groq import ChatGroq 
from dotenv import load_dotenv
import os 

load_dotenv()
MODEL_NAME ="openai/gpt-oss-20b"
llm = ChatGroq(model=MODEL_NAME,api_key=os.getenv("GROQ_API_KEY"))

def generate_quiz(text,num_questions=5):
    if num_questions > 10:
        num_questions = 10

    prompt = f"""Generate {num_questions} multiple choice questions from the following text.
        For each question, give 4 options (A, B, C, D) and mention the correct answer.
        Format each question exactly like this:

        Q1: <question>
        A) <option>
        B) <option>
        C) <option>
        D) <option>
        Correct: <letter>

        Text:
        {text}
        """
    response = llm.invoke(prompt)
    return response.content

def parse_quiz(raw_text):
    """Split raw quiz text into a list of dicts with question, options, and correct answer."""
    import re
    questions = []
    blocks = re.split(r'\n\s*Q\d+[\.\:]\s*', raw_text)
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        lines = block.split('\n')
        question = lines[0].strip()
        options = {}
        correct = None
        for line in lines[1:]:
            line = line.strip()
            opt = re.match(r'^([A-D])[\)\.\:]\s*(.+)', line)
            if opt:
                options[opt.group(1)] = opt.group(2).strip()
            cor = re.match(r'Correct\s*(?:Answer)?\s*[\:\-]\s*([A-Da-d])', line, re.IGNORECASE)
            if cor:
                correct = cor.group(1).upper()
        if question and options:
            questions.append({"question": question, "options": options, "correct_answer": correct})
    return questions


if __name__ == "__main__":
    from utils.pdf_extractor import extract_text_from_pdf
    from utils.chunker import chunk_text
    from utils.summarizer import summarize_chunk

    pdf_data = extract_text_from_pdf("data/research_paper.pdf")
    chunks = chunk_text(pdf_data["text"])

    print("Total chunks:", len(chunks))

    # Generate quiz from a summary
    summary = summarize_chunk(chunks[0])
    print("\n--- Raw Quiz Output ---\n")
    raw_quiz = generate_quiz(summary, num_questions=5)
    print(raw_quiz)

    # Parse and display structured quiz
    print("\n--- Parsed Quiz ---\n")
    parsed = parse_quiz(raw_quiz)
    for i, q in enumerate(parsed, 1):
        print(f"Q{i}: {q['question']}")
        for letter, option in q["options"].items():
            print(f"  {letter}) {option}")
        print(f"  ✅ Correct: {q['correct_answer']}")
        print()