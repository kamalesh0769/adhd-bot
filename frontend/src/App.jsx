import { useState } from "react";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000/api/v1";

const starterQuestions = [
  "My student keeps fidgeting during long lectures. What can I do?",
  "A student seems distracted and daydreaming during group work.",
  "One student keeps interrupting classmates during discussion.",
];

function Message({ role, content, behavior }) {
  return (
    <article className={`message message--${role}`}>
      <div className="message__meta">
        <span>{role === "user" ? "You" : "ADHD Classroom Assistant"}</span>
        {behavior ? <span className="badge">{behavior}</span> : null}
      </div>
      <div className="message__content">
        {content.split("\n").map((line, index) => (
          <p key={`${role}-${index}`}>{line || "\u00A0"}</p>
        ))}
      </div>
    </article>
  );
}

export default function App() {
  const [messages, setMessages] = useState([
    {
      role: "assistant",
      content:
        "Ask about a classroom behavior and I will return short, practical steps for real teaching situations.",
    },
  ]);
  const [question, setQuestion] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");

  async function sendMessage(nextQuestion) {
    const trimmed = nextQuestion.trim();
    if (!trimmed || isLoading) {
      return;
    }

    setError("");
    setIsLoading(true);
    setMessages((current) => [...current, { role: "user", content: trimmed }]);
    setQuestion("");

    try {
      const response = await fetch(`${API_BASE_URL}/ask`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ question: trimmed }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || data.error || "Request failed");
      }

      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content: data.answer,
          behavior: data.behavior_detected,
        },
      ]);
    } catch (requestError) {
      setError(requestError.message || "Something went wrong.");
    } finally {
      setIsLoading(false);
    }
  }

  function handleSubmit(event) {
    event.preventDefault();
    sendMessage(question);
  }

  return (
    <main className="shell">
      <section className="panel">
        <header className="hero">
          <div>
            <p className="eyebrow">ADHD Chatbot</p>
            <h1>Classroom-ready support for professor questions</h1>
            <p className="hero__copy">
              Short guidance, practical action steps, and safer responses for
              ADHD-related classroom situations.
            </p>
          </div>
        </header>

        <section className="starters">
          {starterQuestions.map((starter) => (
            <button
              key={starter}
              type="button"
              className="starter"
              onClick={() => sendMessage(starter)}
              disabled={isLoading}
            >
              {starter}
            </button>
          ))}
        </section>

        <section className="chat">
          {messages.map((message, index) => (
            <Message
              key={`${message.role}-${index}`}
              role={message.role}
              content={message.content}
              behavior={message.behavior}
            />
          ))}
          {isLoading ? (
            <article className="message message--assistant">
              <div className="message__meta">
                <span>ADHD Classroom Assistant</span>
              </div>
              <div className="message__content">
                <p>Thinking through a practical response...</p>
              </div>
            </article>
          ) : null}
        </section>

        <form className="composer" onSubmit={handleSubmit}>
          <label className="composer__label" htmlFor="question">
            Describe a classroom situation
          </label>
          <textarea
            id="question"
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            placeholder="Example: A student keeps blurting out answers and interrupts other students."
            rows={4}
          />
          <div className="composer__footer">
            <p className="composer__hint">
              Connected to <code>{API_BASE_URL}/ask</code>
            </p>
            <button type="submit" disabled={isLoading || !question.trim()}>
              {isLoading ? "Sending..." : "Send"}
            </button>
          </div>
        </form>

        {error ? <p className="error">{error}</p> : null}
      </section>
    </main>
  );
}
