import { createAsyncThunk, createSlice } from '@reduxjs/toolkit';

const initialForm = {
  hcp_name: '',
  interaction_type: 'Meeting',
  interaction_at_iso: new Date().toISOString().slice(0, 16),
  attendees: [],
  topics_discussed: '',
  materials_shared: [],
  samples_distributed: [],
  sentiment: 'Neutral',
  outcomes: '',
  follow_up_actions: [],
};

export const logInteraction = createAsyncThunk('interaction/log', async ({ mode, form, note }) => {
  const payload = mode === 'chat' ? { note } : { form };
  const response = await fetch('/api/interactions/log', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  if (!response.ok) throw new Error('Unable to log interaction');
  return response.json();
});

const interactionSlice = createSlice({
  name: 'interaction',
  initialState: { form: initialForm, chatDraft: '', status: 'idle', result: null, error: null },
  reducers: {
    updateField: (state, action) => {
      state.form[action.payload.field] = action.payload.value;
    },
    updateChatDraft: (state, action) => {
      state.chatDraft = action.payload;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(logInteraction.pending, (state) => { state.status = 'saving'; state.error = null; })
      .addCase(logInteraction.fulfilled, (state, action) => { state.status = 'saved'; state.result = action.payload; })
      .addCase(logInteraction.rejected, (state, action) => { state.status = 'error'; state.error = action.error.message; });
  },
});

export const { updateField, updateChatDraft } = interactionSlice.actions;
export default interactionSlice.reducer;
