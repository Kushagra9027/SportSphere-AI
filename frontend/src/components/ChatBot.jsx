import { useEffect, useRef, useState } from "react";
import { sendChatMessage } from "../services/api";
import "./ChatBot.css";

function ChatBot() {
    const [isOpen, setIsOpen] = useState(false);
    const [question, setQuestion] = useState("");
    const [messages, setMessages] = useState([
        {
            role: "assistant",
            content: "Hi! I'm SportSphere AI. Ask me anything about IPL cricket."
        }
    ]);
    const [loading, setLoading] = useState(false);

    const messagesEndRef = useRef(null);

    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({
            behavior: "smooth"
        });
    }, [messages, loading]);

    const handleSubmit = async (e) => {
        e.preventDefault();

        if (!question.trim() || loading) {
            return;
        }

        const userQuestion = question.trim();

        setMessages((prev) => [
            ...prev,
            {
                role: "user",
                content: userQuestion
            }
        ]);

        setQuestion("");
        setLoading(true);

        try {
            const response = await sendChatMessage(userQuestion);

            setMessages((prev) => [
                ...prev,
                {
                    role: "assistant",
                    content: response.data.response
                }
            ]);
        } catch (error) {
            console.error("Chat error:", error);

            setMessages((prev) => [
                ...prev,
                {
                    role: "assistant",
                    content: "Sorry, I couldn't process your question right now."
                }
            ]);
        } finally {
            setLoading(false);
        }
    };

    return (
        <>
            {isOpen && (
                <div className="chatbot-window">

                    <div className="chatbot-header">
                        <div className="chatbot-title">
                            <div className="chatbot-logo">🏏</div>

                            <div>
                                <h3>SportSphere AI</h3>
                                <span>Cricket Analytics Assistant</span>
                            </div>
                        </div>

                        <button
                            className="chatbot-close"
                            onClick={() => setIsOpen(false)}
                        >
                            ×
                        </button>
                    </div>

                    <div className="chatbot-messages">
                        {messages.map((message, index) => (
                            <div
                                key={index}
                                className={`chat-message ${message.role === "user"
                                        ? "user-message"
                                        : "assistant-message"
                                    }`}
                            >
                                <div className="message-bubble">
                                    {message.content}
                                </div>
                            </div>
                        ))}

                        {loading && (
                            <div className="chat-message assistant-message">
                                <div className="message-bubble typing">
                                    <span></span>
                                    <span></span>
                                    <span></span>
                                </div>
                            </div>
                        )}

                        <div ref={messagesEndRef} />
                    </div>

                    <form
                        className="chatbot-input-area"
                        onSubmit={handleSubmit}
                    >
                        <input
                            type="text"
                            value={question}
                            onChange={(e) => setQuestion(e.target.value)}
                            placeholder="Ask about IPL..."
                            disabled={loading}
                        />

                        <button
                            type="submit"
                            disabled={loading || !question.trim()}
                        >
                            ➤
                        </button>
                    </form>
                </div>
            )}

            <button
                className={`chatbot-button ${isOpen ? "chatbot-button-open" : ""
                    }`}
                onClick={() => setIsOpen((prev) => !prev)}
                aria-label="Open SportSphere AI"
            >
                {isOpen ? "×" : "🏏"}
            </button>
        </>
    );
}

export default ChatBot;