
import { useState, useEffect } from "react";

function App() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [documents, setDocuments] = useState([]);
  const [documentsLoading, setDocumentsLoading] = useState(true);
  const [selectedDocument, setSelectedDocument] = useState(null);

  // Fetch uploaded documents when the application loads
  useEffect(() => {
    async function fetchDocuments() {
      try {
        const response = await fetch("http://localhost:8000/documents/");

        if (!response.ok) {
          throw new Error("Failed to fetch documents");
        }

        const data = await response.json();
        setDocuments(data.documents);
      } catch (error) {
        console.error("Document loading error:", error);
      } finally {
        setDocumentsLoading(false);
      }
    }

    fetchDocuments();
  }, []);

  // Send a question to the FastAPI backend
  async function sendQuestion(text = question) {
    const userQuestion = text.trim();

    if (!userQuestion || loading) return;

    setMessages((previous) => [
      ...previous,
      { role: "user", content: userQuestion },
    ]);

    setQuestion("");
    setError("");
    setLoading(true);

    try {
      const response = await fetch("http://localhost:8000/chat/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          question: userQuestion,
          document_id: selectedDocument,
        }),
      });

      if (!response.ok) {
        throw new Error(`Request failed: ${response.status}`);
      }

      const data = await response.json();

      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: data.answer,
          sources: data.sources || [],
        },
      ]);
    } catch (err) {
      setError(
        "Unable to get a response. Please check that the backend is running and try again."
      );
      console.error("Chat error:", err);
    } finally {
      setLoading(false);
    }
  }

  // Select a document and start a fresh conversation
  function selectDocument(documentId) {
    if (loading) return;

    setSelectedDocument(documentId);
    setMessages([]);
    setError("");
    setQuestion("");
  }

  const selectedDocumentName = documents.find(
    (document) => document.document_id === selectedDocument
  )?.filename;

  return (
    <div className="flex h-screen bg-slate-950 text-white">

      {/* Sidebar */}
      <aside className="w-72 bg-slate-900 border-r border-slate-800 p-6 flex flex-col">

        <h1 className="text-xl font-bold mb-10">
          ✦ DocuMind AI
        </h1>

        <button
          onClick={() => {
            if (loading) return;
            setMessages([]);
            setError("");
            setQuestion("");
          }}
          disabled={loading}
          className="w-full bg-blue-600 hover:bg-blue-500 disabled:opacity-50 rounded-lg p-3 text-sm"
        >
          + New chat
        </button>

        <div className="mt-10 space-y-5 text-sm text-slate-300">
          <p>▤ Documents</p>
          <p>◷ Chat history</p>
        </div>

        {/* Document selection */}
        <div className="mt-10">

          <p className="text-xs text-slate-500 uppercase mb-4">
            Your documents
          </p>

          {/* All documents option */}
          <button
            onClick={() => selectDocument(null)}
            disabled={loading}
            className={`w-full text-left text-sm p-2 rounded-lg mb-3 transition ${
              selectedDocument === null
                ? "bg-blue-600/20 text-blue-400"
                : "text-slate-300 hover:bg-slate-800"
            }`}
          >
            ◫ All documents
          </button>

          {documentsLoading ? (
            <p className="text-xs text-slate-500">
              Loading documents...
            </p>
          ) : documents.length === 0 ? (
            <p className="text-xs text-slate-500">
              No uploaded documents yet.
            </p>
          ) : (
            <div className="space-y-2">

              {documents.map((document) => (
                <button
                  key={document.document_id}
                  onClick={() => selectDocument(document.document_id)}
                  disabled={loading}
                  className={`w-full flex items-center gap-2 text-sm p-2 rounded-lg text-left transition disabled:opacity-50 ${
                    selectedDocument === document.document_id
                      ? "bg-blue-600/20 text-blue-400"
                      : "text-slate-300 hover:bg-slate-800"
                  }`}
                >
                  <span>📄</span>

                  <span className="truncate">
                    {document.filename}
                  </span>
                </button>
              ))}

            </div>
          )}

        </div>

        <div className="mt-auto">
          <p className="text-xs text-slate-500">
            Powered by Gemini
          </p>

          <p className="text-xs text-slate-600 mt-1">
            DocuMind AI v1.0
          </p>
        </div>

      </aside>

      {/* Main area */}
      <main className="flex-1 flex flex-col min-w-0">

        <header className="h-16 border-b border-slate-800 flex items-center justify-between px-8 shrink-0">

          <p className="text-sm text-slate-300 truncate">
            {selectedDocument
              ? selectedDocumentName || "Selected document"
              : "All Documents Assistant"}
          </p>

          <p className="text-sm text-emerald-400 shrink-0 ml-4">
            ● System ready
          </p>

        </header>

        {/* Chat messages */}
        <section className="flex-1 overflow-y-auto p-6">

          {messages.length === 0 ? (

            <div className="h-full flex items-center justify-center">

              <div className="max-w-xl text-center">

                <div className="text-5xl mb-6">
                  ✦
                </div>

                <h2 className="text-3xl font-semibold mb-4">
                  Welcome to DocuMind AI
                </h2>

                <p className="text-slate-400 mb-8">
                  {selectedDocument
                    ? `Ask questions about ${selectedDocumentName || "your selected document"}.`
                    : "Your intelligent assistant for understanding, analyzing, and extracting insights from complex documents."}
                </p>

                <div className="grid grid-cols-2 gap-4 text-left">

                  <button
                    onClick={() =>
                      sendQuestion("What is the purpose of this document?")
                    }
                    className="border border-slate-800 bg-slate-900 hover:border-blue-500 rounded-xl p-5"
                  >
                    <p className="font-medium text-sm">
                      ⚖ Understand the document
                    </p>

                    <p className="text-xs text-slate-500 mt-2">
                      What is the purpose of this document?
                    </p>
                  </button>

                  <button
                    onClick={() =>
                      sendQuestion("What are the key topics covered?")
                    }
                    className="border border-slate-800 bg-slate-900 hover:border-blue-500 rounded-xl p-5"
                  >
                    <p className="font-medium text-sm">
                      ⌕ Explore key topics
                    </p>

                    <p className="text-xs text-slate-500 mt-2">
                      What are the main topics covered?
                    </p>
                  </button>

                </div>

              </div>

            </div>

          ) : (

            <div className="max-w-3xl mx-auto space-y-7 py-4">

              {messages.map((message, index) => (

                <div key={index}>

                  <p className="text-xs text-slate-500 mb-2">
                    {message.role === "user" ? "You" : "✦ DocuMind AI"}
                  </p>

                  <div
                    className={`rounded-xl p-4 text-sm leading-7 ${
                      message.role === "user"
                        ? "bg-blue-600/15 border border-blue-500/20"
                        : "bg-slate-900 border border-slate-800"
                    }`}
                  >

                    <p className="whitespace-pre-wrap">
                      {message.content}
                    </p>

                    {message.sources?.length > 0 && (

                      <div className="mt-5 border-t border-slate-700 pt-4">

                        <p className="text-xs font-semibold text-slate-400 mb-3">
                          Sources
                        </p>

                        {message.sources.map((source, sourceIndex) => (

                          <details
                            key={sourceIndex}
                            className="mb-2 text-xs text-slate-400"
                          >

                            <summary className="cursor-pointer hover:text-blue-400">
                              {source.filename
                                ? `${source.filename} · Page ${source.page_number}`
                                : `Page ${source.page_number}`}
                            </summary>

                            <p className="mt-2 leading-6">
                              {source.text}
                            </p>

                          </details>

                        ))}

                      </div>

                    )}

                  </div>

                </div>

              ))}

              {loading && (
                <p className="text-sm text-blue-400 animate-pulse">
                  DocuMind AI is thinking...
                </p>
              )}

              {error && (
                <p className="text-sm text-red-400">
                  {error}
                </p>
              )}

            </div>

          )}

        </section>

        {/* Message input */}
        <footer className="p-6 shrink-0">

          <form
            onSubmit={(event) => {
              event.preventDefault();
              sendQuestion();
            }}
            className="max-w-3xl mx-auto flex gap-3 bg-slate-900 border border-slate-700 rounded-xl p-3"
          >

            <input
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder={
                selectedDocument
                  ? `Ask about ${selectedDocumentName || "this document"}...`
                  : "Ask anything about your documents..."
              }
              disabled={loading}
              className="flex-1 bg-transparent outline-none text-sm px-2 disabled:opacity-50"
            />

            <button
              type="submit"
              disabled={loading || !question.trim()}
              className="bg-blue-600 hover:bg-blue-500 disabled:opacity-40 rounded-lg px-5 py-2"
            >
              ➤
            </button>

          </form>

          <p className="text-xs text-slate-600 text-center mt-3">
            Verify important legal information with the original regulation.
          </p>

        </footer>

      </main>

    </div>
  );
}

export default App;
