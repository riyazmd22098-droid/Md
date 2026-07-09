import React from 'react';
import { createRoot } from 'react-dom/client';
import { Provider, useDispatch, useSelector } from 'react-redux';
import { Bot, Mic, Search, Send } from 'lucide-react';
import { logInteraction, updateChatDraft, updateField } from './store/interactionSlice';
import { store } from './store/store';
import './styles.css';

function LogInteractionScreen() {
  const dispatch = useDispatch();
  const { form, chatDraft, status, result, error } = useSelector((state) => state.interaction);
  const setField = (field) => (event) => dispatch(updateField({ field, value: event.target.value }));
  const submitForm = () => dispatch(logInteraction({ mode: 'form', form }));
  const submitChat = () => dispatch(logInteraction({ mode: 'chat', note: chatDraft }));

  return (
    <main className="page-shell">
      <section className="card form-card">
        <h1>Log HCP Interaction</h1>
        <p className="eyebrow">Interaction Details</p>
        <div className="grid two">
          <label>HCP Name<input placeholder="Search or select HCP..." value={form.hcp_name} onChange={setField('hcp_name')} /></label>
          <label>Interaction Type<select value={form.interaction_type} onChange={setField('interaction_type')}><option>Meeting</option><option>Call</option><option>Email</option><option>Conference</option></select></label>
          <label>Date & Time<input type="datetime-local" value={form.interaction_at_iso} onChange={setField('interaction_at_iso')} /></label>
          <label>Observed/Inferred HCP Sentiment<select value={form.sentiment} onChange={setField('sentiment')}><option>Positive</option><option>Neutral</option><option>Negative</option></select></label>
        </div>
        <label>Attendees<input placeholder="Enter names or search..." onChange={(event) => dispatch(updateField({ field: 'attendees', value: event.target.value.split(',').map((v) => v.trim()).filter(Boolean) }))} /></label>
        <label>Topics Discussed<textarea placeholder="Enter key discussion points..." value={form.topics_discussed} onChange={setField('topics_discussed')} /></label>
        <button className="ghost"><Mic size={16} /> Summarize from Voice Note (Requires Consent)</button>
        <div className="materials">
          <div><strong>Materials Shared</strong><span>No materials added</span></div><button><Search size={14} /> Search/Add</button>
          <div><strong>Samples Distributed</strong><span>No samples added</span></div><button>Add Sample</button>
        </div>
        <label>Outcomes<textarea placeholder="Key outcomes or agreements..." value={form.outcomes} onChange={setField('outcomes')} /></label>
        <label>Follow-up Actions<textarea placeholder="Enter next steps or tasks..." onChange={(event) => dispatch(updateField({ field: 'follow_up_actions', value: event.target.value.split('\n').filter(Boolean) }))} /></label>
        <div className="suggestions"><strong>AI Suggested Follow-ups:</strong><br />• Schedule follow-up meeting in 2 weeks<br />• Send approved clinical material<br />• Add HCP to advisory board invite list</div>
        <button className="primary" onClick={submitForm}>Log Structured Interaction</button>
      </section>

      <aside className="card assistant-card">
        <header><Bot color="#2563eb" /><div><strong>AI Assistant</strong><span>Log interaction details via chat</span></div></header>
        <div className="assistant-body">
          <p>Log interaction details here (e.g., “Met Dr. Smith, discussed Prodo-X efficacy, positive sentiment, shared brochure”) or ask for help.</p>
          {result && <pre>{JSON.stringify(result, null, 2)}</pre>}
          {error && <p className="error">{error}</p>}
        </div>
        <footer><input placeholder="Describe interaction..." value={chatDraft} onChange={(event) => dispatch(updateChatDraft(event.target.value))} /><button onClick={submitChat}><Send size={16} /> Log</button></footer>
      </aside>
      <span className="status">{status}</span>
    </main>
  );
}

function App() { return <Provider store={store}><LogInteractionScreen /></Provider>; }

createRoot(document.getElementById('root')).render(<App />);
