import React, { useEffect, useRef, useState } from "react";

type ChatItem = {
  id: number;
  question: string;
  answer: string;
};

const App: React.FC = () => {
  const [question, setQuestion] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [history, setHistory] = useState<ChatItem[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [selectedId, setSelectedId] = useState<number | null>(null);

  const messageRefs = useRef<Record<number, HTMLDivElement | null>>({});

  const handleSubmit = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    const trimmed = question.trim();
    if (!trimmed || isLoading) return;

    setIsLoading(true);
    setError(null);

    try {
      const res = await fetch("http://localhost:8000/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: trimmed })
      });

      if (!res.ok) {
        throw new Error(`Server trả về lỗi ${res.status}`);
      }

      const data = await res.json();
      const answer: string =
        data.answer ?? "Không nhận được câu trả lời từ server.";

      const newItem: ChatItem = {
        id: Date.now(),
        question: trimmed,
        answer
      };

      setHistory((prev) => [...prev, newItem]);
      setQuestion("");
      setSelectedId(newItem.id);
    } catch (err: any) {
      console.error(err);
      setError(err.message || "Có lỗi xảy ra. Vui lòng thử lại.");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    if (selectedId == null) return;
    const el = messageRefs.current[selectedId];
    if (el) {
      el.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }, [selectedId]);

  const hasMessages = history.length > 0;

  return (
    <div className="fit-layout">
      <aside className="fit-sidebar">
        <div className="fit-sidebar-header">
          <div className="fit-logo-circle" />
          <div className="fit-sidebar-title">Đoạn chat</div>
        </div>

        <div className="fit-sidebar-search">
          <input
            type="text"
            placeholder="Tìm kiếm trong đoạn chat"
            className="fit-sidebar-search-input"
          />
        </div>

        <div className="fit-sidebar-list">
          {history.length === 0 && (
            <div className="fit-sidebar-empty">Chưa có câu hỏi nào.</div>
          )}

          {history.map((item) => (
            <button
              key={item.id}
              className={
                "fit-sidebar-item" +
                (item.id === selectedId ? " fit-sidebar-item--active" : "")
              }
              onClick={() => setSelectedId(item.id)}
            >
              <div className="fit-sidebar-item-title">
                {item.question.slice(0, 40) || "Câu hỏi"}
              </div>
            </button>
          ))}
        </div>
      </aside>

      <main className="fit-main">
        <div
          className={
            "fit-main-inner" + (hasMessages ? "" : " fit-main-inner--empty")
          }
        >
          {!hasMessages && <h1 className="fit-title">FIT SEARCH</h1>}

          <div
            className={
              "fit-chat-thread" +
              (hasMessages ? "" : " fit-chat-thread--empty")
            }
          >
            {!hasMessages ? (
              <div className="fit-chat-empty"></div>
            ) : (
              history.map((item) => (
                <div
                  key={item.id}
                  ref={(el) => {
                    messageRefs.current[item.id] = el;
                  }}
                  className="fit-chat-turn-pair"
                >
                  <div className="fit-chat-turn fit-chat-turn--user">
                    <div className="fit-chat-bubble-user">{item.question}</div>
                  </div>
                  <div className="fit-chat-turn fit-chat-turn--bot">
                    <div className="fit-chat-answer-inline">{item.answer}</div>
                  </div>
                </div>
              ))
            )}
          </div>

          <form
            className={
              "fit-search-bar" +
              (hasMessages ? " fit-chat-input-bar" : " fit-search-bar--hero")
            }
            onSubmit={handleSubmit}
          >
            <input
              type="text"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              placeholder="Nhập câu hỏi của bạn..."
              className="fit-search-input"
            />
            <button
              type="submit"
              className="fit-search-button"
              disabled={isLoading}
            >
              {isLoading ? (
                <span className="fit-spinner" />
              ) : (
                <span className="fit-send-icon">↑</span>
              )}
            </button>
          </form>

          {error && <div className="fit-error">{error}</div>}
        </div>
      </main>
    </div>
  );
};

export default App;

