import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Area Selection
export const selectAreaByPolygon = async (geometry) => {
    const response = await api.post('/api/areas/select', { geometry });
    return response.data;
};

export const selectAreaByCoordinates = async (coordinates) => {
    const response = await api.post('/api/areas/select-coordinates', coordinates);
    return response.data;
};

export const getArea = async (areaId) => {
    const response = await api.get(`/api/areas/${areaId}`);
    return response.data;
};

export const listAreas = async () => {
    const response = await api.get('/api/areas/');
    return response.data;
};

// Detection
export const startDetection = async (areaId) => {
    const response = await api.post('/api/detection/start', { area_id: areaId });
    return response.data;
};

export const getDetectionStatus = async (taskId) => {
    const response = await api.get(`/api/detection/status/${taskId}`);
    return response.data;
};

export const getDetectionResults = async (areaId) => {
    const response = await api.get(`/api/detection/results/${areaId}`);
    return response.data;
};

// Violations
export const listViolations = async (params = {}) => {
    const response = await api.get('/api/violations/', { params });
    return response.data;
};

export const getViolation = async (violationId) => {
    const response = await api.get(`/api/violations/${violationId}`);
    return response.data;
};

export const updateViolationStatus = async (violationId, status, notes) => {
    const response = await api.patch(`/api/violations/${violationId}/status`, { status, notes });
    return response.data;
};

export const getViolationReport = async (violationId) => {
    const response = await api.get(`/api/violations/report/${violationId}`);
    return response.data;
};

export default api;
