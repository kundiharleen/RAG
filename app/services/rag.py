
from google import genai

from app.config import GEMINI_API_KEY
from app.services.embedding import generate_embeddings
from app.services.retrieval import retrieve

MODEL = "gemini-3.6-flash"

client = genai.Client(api_key=GEMINI_API_KEY)


def answer_question(question, index, metadata,document_id=None):

    # 1. Generate query embedding
    query = generate_embeddings(
        [question],
        task_type="RETRIEVAL_QUERY"
    )[0]

    # 2. Retrieve relevant passages
    passages = retrieve(
        question,
        query,
        index,
        metadata,
        top_k=2,
        document_id=document_id
    )

    # 3. Build context
    context = "\n\n".join(
        f"[Page {p['page_number']}]\n{p['text']}"
        for p in passages
    )

    # 4. Construct prompt
    prompt = f"""
You are DocuMind AI, an assistant specialising in
the European Union AI Act.

Answer the user's question using ONLY the provided passages.

Follow these guidelines:

1. Answer the question directly in 2-4 sentences.
2. Keep the answer concise and avoid unnecessary explanations.
3. Do not use Markdown formatting and use bullet points only when listing multiple distinct items.
4. Include relevant Article and page references.
5. Preserve important legal terminology.
6. Do not introduce information beyond the provided passages.
7. If the answer is not available in the passages,
   clearly say so.
8. Avoid excessive line breaks. 
    Keep the answer in one compact paragraph unless a longer answer genuinely requires multiple paragraphs.

DOCUMENT PASSAGES:
{context}

USER QUESTION:
{question}

Provide a well-structured answer.
"""

    # 5. Generate answer
    response = client.models.generate_content(
        model=MODEL,
        contents=prompt
    )

    return response.text, passages
