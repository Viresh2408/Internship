import { useState, useRef, useEffect } from "react";
import { useDispatch, useSelector } from "react-redux";
import {
    setField,
    addMaterial,
    addSample,
    setSentiment,
    setAISuggestions,
    resetForm,
    setLoading,
    setInteractionLogged,
    updateFromExtractedFields,
    showNotification,
    hideNotification,
} from "../store/interactionSlice";
import Notification from "./Notification";

const API_BASE = "http://localhost:8000";

export default function LogInteractionScreen() {
    const dispatch = useDispatch();
    const form = useSelector((s) => s.interaction);

    const [chatMessages, setChatMessages] = useState([]);
    const [chatInput, setChatInput] = useState("");
    const [chatLoading, setChatLoading] = useState(false);
    const chatEndRef = useRef(null);

    useEffect(() => {
        chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
    }, [chatMessages]);

    // ─── Chat AI assistant ───────────────────────────────────────────────────
    const sendChat = async () => {
        const text = chatInput.trim();
        if (!text || chatLoading) return;
        setChatInput("");
        setChatMessages((prev) => [...prev, { role: "user", text }]);
        setChatLoading(true);

        try {
            const res = await fetch(`${API_BASE}/api/chat`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    message: text,
                    current_form: form,
                }),
            });
            const data = await res.json();

            if (data.extracted_fields) {
                dispatch(updateFromExtractedFields(data.extracted_fields));
            }

            if (data.suggestions) {
                dispatch(setAISuggestions(data.suggestions));
            }

            setChatMessages((prev) => [
                ...prev,
                { role: "assistant", text: data.reply || "Done! Form fields updated." },
            ]);
        } catch (err) {
            setChatMessages((prev) => [
                ...prev,
                {
                    role: "assistant",
                    text: "Connection error. Make sure the backend is running.",
                },
            ]);
        } finally {
            setChatLoading(false);
        }
    };

    // ─── Form submit ─────────────────────────────────────────────────────────
    const handleLog = async () => {
        if (!form.hcpName || !form.interactionType) {
            alert("HCP Name and Interaction Type are required.");
            return;
        }
        dispatch(setLoading(true));
        try {
            const res = await fetch(`${API_BASE}/api/interactions/log`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(form),
            });
            const data = await res.json();
            dispatch(setInteractionLogged(data.interaction_id));

            // Show success notification
            dispatch(showNotification(`✅ Interaction logged successfully! ID: ${data.interaction_id}`));

            dispatch(resetForm());
        } catch {
            alert("Failed to log interaction. Check backend connection.");
        } finally {
            dispatch(setLoading(false));
        }
    };

    const interactionTypes = [
        "Meeting",
        "Phone Call",
        "Email",
        "Conference",
        "CME Event",
        "Virtual Call",
        "Sample Drop",
    ];

    return (
        <div className="container">
            {/* LEFT PANEL - FORM */}
            <div className="form-panel">
                <h1>Log HCP Interaction</h1>
                <h2>Interaction Details</h2>

                {/* Row 1: HCP Name & Interaction Type */}
                <div className="form-row">
                    <div className="form-group">
                        <label>HCP Name</label>
                        <input
                            type="text"
                            placeholder="Search or select HCP..."
                            value={form.hcpName}
                            onChange={(e) => dispatch(setField({ key: "hcpName", value: e.target.value }))}
                        />
                    </div>
                    <div className="form-group">
                        <label>Interaction Type</label>
                        <select
                            value={form.interactionType}
                            onChange={(e) => dispatch(setField({ key: "interactionType", value: e.target.value }))}
                        >
                            {interactionTypes.map((t) => (
                                <option key={t} value={t}>
                                    {t}
                                </option>
                            ))}
                        </select>
                    </div>
                </div>

                {/* Row 2: Date & Time */}
                <div className="form-row">
                    <div className="form-group">
                        <label>Date</label>
                        <input
                            type="date"
                            value={form.date}
                            onChange={(e) => dispatch(setField({ key: "date", value: e.target.value }))}
                        />
                    </div>
                    <div className="form-group">
                        <label>Time</label>
                        <input
                            type="time"
                            value={form.time}
                            onChange={(e) => dispatch(setField({ key: "time", value: e.target.value }))}
                        />
                    </div>
                </div>

                {/* Attendees */}
                <div className="form-group">
                    <label>Attendees</label>
                    <input
                        type="text"
                        placeholder="Enter names or search..."
                        value={form.attendees}
                        onChange={(e) => dispatch(setField({ key: "attendees", value: e.target.value }))}
                    />
                </div>

                {/* Topics Discussed */}
                <div className="form-group">
                    <label>Topics Discussed</label>
                    <textarea
                        rows={3}
                        placeholder="Enter key discussion points..."
                        value={form.topicsDiscussed}
                        onChange={(e) => dispatch(setField({ key: "topicsDiscussed", value: e.target.value }))}
                    />
                    <button className="voice-btn">
                        🎙 Summarize from Voice Note <span className="badge">(Requires Consent)</span>
                    </button>
                </div>

                {/* Materials & Samples */}
                <div className="form-group">
                    <label>Materials Shared / Samples Distributed</label>
                    <div className="materials-section">
                        <div className="section-header">
                            <span>Materials Shared</span>
                            <button
                                className="add-btn"
                                onClick={() => {
                                    const name = prompt("Material name?");
                                    if (name) dispatch(addMaterial(name));
                                }}
                            >
                                🔍 Search/Add
                            </button>
                        </div>
                        {form.materialsShared.length === 0 ? (
                            <p className="empty-text">No materials added</p>
                        ) : (
                            <div className="chips">
                                {form.materialsShared.map((m, i) => (
                                    <span key={i} className="chip">
                                        {m}
                                    </span>
                                ))}
                            </div>
                        )}
                    </div>

                    <div className="materials-section">
                        <div className="section-header">
                            <span>Samples Distributed</span>
                            <button
                                className="add-btn"
                                onClick={() => {
                                    const name = prompt("Sample name?");
                                    if (name) dispatch(addSample(name));
                                }}
                            >
                                ➕ Add Sample
                            </button>
                        </div>
                        {form.samplesDistributed.length === 0 ? (
                            <p className="empty-text">No samples added</p>
                        ) : (
                            <div className="chips">
                                {form.samplesDistributed.map((s, i) => (
                                    <span key={i} className="chip">
                                        {s}
                                    </span>
                                ))}
                            </div>
                        )}
                    </div>
                </div>

                {/* Sentiment */}
                <div className="form-group">
                    <label>Observed/Inferred HCP Sentiment</label>
                    <div className="sentiment-row">
                        {["Positive", "Neutral", "Negative"].map((s) => (
                            <label key={s} className="radio-label">
                                <input
                                    type="radio"
                                    name="sentiment"
                                    value={s}
                                    checked={form.sentiment === s}
                                    onChange={() => dispatch(setSentiment(s))}
                                />
                                {s}
                            </label>
                        ))}
                    </div>
                </div>

                {/* Outcomes */}
                <div className="form-group">
                    <label>Outcomes</label>
                    <textarea
                        rows={2}
                        placeholder="Key outcomes or agreements..."
                        value={form.outcomes}
                        onChange={(e) => dispatch(setField({ key: "outcomes", value: e.target.value }))}
                    />
                </div>

                {/* Follow-up Actions */}
                <div className="form-group">
                    <label>Follow-up Actions</label>
                    <textarea
                        rows={2}
                        placeholder="Enter next steps or tasks..."
                        value={form.followUpActions}
                        onChange={(e) => dispatch(setField({ key: "followUpActions", value: e.target.value }))}
                    />
                </div>

                {/* AI Suggestions */}
                {form.aiSuggestions.length > 0 && (
                    <div className="ai-suggestions">
                        <strong>AI Suggested Follow-ups:</strong>
                        <ul>
                            {form.aiSuggestions.map((s, i) => (
                                <li key={i}>{s}</li>
                            ))}
                        </ul>
                    </div>
                )}

                {/* Action Buttons */}
                <div className="actions">
                    <button className="btn-reset" onClick={() => dispatch(resetForm())}>
                        Reset
                    </button>
                    <button className="btn-primary" onClick={handleLog} disabled={form.loading}>
                        {form.loading ? "Logging..." : "Log Interaction"}
                    </button>
                </div>
            </div>

            {/* RIGHT PANEL - AI ASSISTANT */}
            <div className="chat-panel">
                <div className="chat-header">
                    <span className="icon">🤖</span>
                    <div>
                        <h3>AI Assistant</h3>
                        <p>Log interaction via chat</p>
                    </div>
                </div>

                <div className="chat-hint">
                    Log interaction details here (e.g., "Met Dr. Smith, discussed Product X efficacy, positive
                    sentiment, shared brochure") or ask for help.
                </div>

                <div className="chat-messages">
                    {chatMessages.map((m, i) => (
                        <div key={i} className={`message ${m.role}`}>
                            {m.role === "assistant" && <span className="avatar">🤖</span>}
                            <div className="text">{m.text}</div>
                        </div>
                    ))}
                    {chatLoading && (
                        <div className="message assistant">
                            <span className="avatar">🤖</span>
                            <div className="text typing">Thinking...</div>
                        </div>
                    )}
                    <div ref={chatEndRef} />
                </div>

                <div className="chat-input">
                    <textarea
                        placeholder="Describe interaction..."
                        value={chatInput}
                        onChange={(e) => setChatInput(e.target.value)}
                        onKeyDown={(e) => {
                            if (e.key === "Enter" && !e.shiftKey) {
                                e.preventDefault();
                                sendChat();
                            }
                        }}
                        rows={1}
                    />
                    <button onClick={sendChat} disabled={chatLoading || !chatInput.trim()}>
                        Log
                    </button>
                </div>
            </div>

            {/* Notification */}
            <Notification
                message={form.notification.message}
                visible={form.notification.visible}
                onClose={() => dispatch(hideNotification())}
            />
        </div>
    );
}
