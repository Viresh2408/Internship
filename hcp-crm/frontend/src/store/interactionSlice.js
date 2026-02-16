import { createSlice } from '@reduxjs/toolkit';

const initialState = {
    // Form fields
    hcpName: '',
    interactionType: '',
    date: new Date().toISOString().split('T')[0],
    time: '',
    attendees: '',
    topicsDiscussed: '',
    sentiment: 'Neutral',
    materialsShared: [],
    samplesDistributed: [],
    outcomes: '',
    followUpActions: '',

    // UI state
    aiSuggestions: [],
    loading: false,
    interactionLogged: null, // stores interaction ID after successful log

    // Notification state
    notification: {
        visible: false,
        message: '',
    },
};

const interactionSlice = createSlice({
    name: 'interaction',
    initialState,
    reducers: {
        // Generic field setter - used by the component
        setField: (state, action) => {
            const { key, value } = action.payload;
            state[key] = value;
        },

        // Material management
        addMaterial: (state, action) => {
            if (!state.materialsShared.includes(action.payload)) {
                state.materialsShared.push(action.payload);
            }
        },
        removeMaterial: (state, action) => {
            state.materialsShared = state.materialsShared.filter(m => m !== action.payload);
        },

        // Sample management
        addSample: (state, action) => {
            if (!state.samplesDistributed.includes(action.payload)) {
                state.samplesDistributed.push(action.payload);
            }
        },
        removeSample: (state, action) => {
            state.samplesDistributed = state.samplesDistributed.filter(s => s !== action.payload);
        },

        // Sentiment setter
        setSentiment: (state, action) => {
            state.sentiment = action.payload;
        },

        // AI suggestions
        setAISuggestions: (state, action) => {
            state.aiSuggestions = action.payload;
        },

        // Loading state
        setLoading: (state, action) => {
            state.loading = action.payload;
        },

        // Interaction logged ID
        setInteractionLogged: (state, action) => {
            state.interactionLogged = action.payload;
        },

        // Bulk update from extracted fields (AI chat response)
        updateFromExtractedFields: (state, action) => {
            const fields = action.payload;
            if (fields.hcp_name) state.hcpName = fields.hcp_name;
            if (fields.interaction_type) state.interactionType = fields.interaction_type;
            if (fields.date) state.date = fields.date;
            if (fields.time) state.time = fields.time;
            if (fields.attendees) state.attendees = fields.attendees;
            if (fields.topics_discussed) state.topicsDiscussed = fields.topics_discussed;
            if (fields.sentiment) state.sentiment = fields.sentiment;
            if (fields.materials_shared && Array.isArray(fields.materials_shared)) {
                state.materialsShared = fields.materials_shared;
            }
            if (fields.samples_distributed && Array.isArray(fields.samples_distributed)) {
                state.samplesDistributed = fields.samples_distributed;
            }
            if (fields.outcomes) state.outcomes = fields.outcomes;
            if (fields.follow_up_actions) state.followUpActions = fields.follow_up_actions;
        },

        // Reset form to initial state
        resetForm: (state) => {
            state.hcpName = '';
            state.interactionType = '';
            state.date = new Date().toISOString().split('T')[0];
            state.time = '';
            state.attendees = '';
            state.topicsDiscussed = '';
            state.sentiment = 'Neutral';
            state.materialsShared = [];
            state.samplesDistributed = [];
            state.outcomes = '';
            state.followUpActions = '';
            state.aiSuggestions = [];
            state.loading = false;
            state.interactionLogged = null;
        },

        // Notification actions
        showNotification: (state, action) => {
            state.notification.visible = true;
            state.notification.message = action.payload;
        },
        hideNotification: (state) => {
            state.notification.visible = false;
            state.notification.message = '';
        },
    },
});

export const {
    setField,
    addMaterial,
    removeMaterial,
    addSample,
    removeSample,
    setSentiment,
    setAISuggestions,
    setLoading,
    setInteractionLogged,
    updateFromExtractedFields,
    resetForm,
    showNotification,
    hideNotification,
} = interactionSlice.actions;

export default interactionSlice.reducer;
