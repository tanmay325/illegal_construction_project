import { useState, useEffect } from 'react';
import { Card, Button, Select, Progress, Alert, Row, Col, Tag } from 'antd';
import { PlayCircleOutlined, ReloadOutlined } from '@ant-design/icons';
import { MapContainer, TileLayer, Marker, Popup, LayersControl } from 'react-leaflet';
import { useAppContext } from '../context/AppContext';
import { listAreas, startDetection, getDetectionStatus, getDetectionResults } from '../services/api';
import { message } from 'antd';

const { BaseLayer } = LayersControl;
const { Option } = Select;

const DetectionDashboard = () => {
    const { selectedArea: globalSelectedArea, areas: globalAreas, setAreas } = useAppContext();
    const [areas, setLocalAreas] = useState([]);
    const [selectedAreaId, setSelectedAreaId] = useState(null);
    const [detecting, setDetecting] = useState(false);
    const [taskId, setTaskId] = useState(null);
    const [progress, setProgress] = useState(0);
    const [status, setStatus] = useState('');
    const [detections, setDetections] = useState([]);
    const [loading, setLoading] = useState(false);

    // Auto-select the area from context when component mounts
    useEffect(() => {
        if (globalSelectedArea) {
            setSelectedAreaId(globalSelectedArea.id);
        }
    }, [globalSelectedArea]);

    // Load areas from global context or fetch from API
    useEffect(() => {
        if (globalAreas && globalAreas.length > 0) {
            setLocalAreas(globalAreas);
        } else {
            loadAreas();
        }
    }, [globalAreas]);

    useEffect(() => {
        if (taskId) {
            const interval = setInterval(async () => {
                try {
                    const statusData = await getDetectionStatus(taskId);
                    setProgress(statusData.progress || 0);
                    setStatus(statusData.status);

                    if (statusData.status === 'completed') {
                        clearInterval(interval);
                        setDetecting(false);
                        message.success('Detection completed!');
                        loadDetectionResults();
                    } else if (statusData.status === 'failed') {
                        clearInterval(interval);
                        setDetecting(false);
                        message.error('Detection failed: ' + statusData.error_message);
                    }
                } catch (error) {
                    console.error('Error checking status:', error);
                }
            }, 2000);

            return () => clearInterval(interval);
        }
    }, [taskId]);

    const loadAreas = async () => {
        try {
            setLoading(true);
            const data = await listAreas();
            setLocalAreas(data);
            setAreas(data); // Update global context
        } catch (error) {
            message.error('Failed to load areas');
        } finally {
            setLoading(false);
        }
    };

    const loadDetectionResults = async () => {
        if (!selectedAreaId) return;

        try {
            const results = await getDetectionResults(selectedAreaId);
            setDetections(results);
        } catch (error) {
            message.error('Failed to load detection results');
        }
    };

    const handleStartDetection = async () => {
        if (!selectedAreaId) {
            message.warning('Please select an area first');
            return;
        }

        try {
            setDetecting(true);
            setProgress(0);
            const result = await startDetection(selectedAreaId);
            setTaskId(result.task_id);
            message.info('Detection started...');
        } catch (error) {
            message.error('Failed to start detection: ' + error.message);
            setDetecting(false);
        }
    };

    return (
        <div>
            <Card title="Detection Dashboard">
                <Row gutter={[16, 16]}>
                    <Col span={24}>
                        <Card size="small">
                            <Row gutter={16} align="middle">
                                <Col flex="auto">
                                    <Select
                                        style={{ width: '100%' }}
                                        placeholder="Select an area"
                                        value={selectedAreaId}
                                        onChange={setSelectedAreaId}
                                        loading={loading}
                                    >
                                        {areas.map(area => (
                                            <Option key={area.id} value={area.id}>
                                                {area.name || `Area ${area.id}`} - {area.area_km2?.toFixed(2)} km² ({area.status})
                                            </Option>
                                        ))}
                                    </Select>
                                    {globalSelectedArea && selectedAreaId === globalSelectedArea.id && (
                                        <div style={{ marginTop: 8, fontSize: '12px', color: '#52c41a' }}>
                                            ✓ Selected from map: {globalSelectedArea.name || `Area ${globalSelectedArea.id}`}
                                        </div>
                                    )}
                                </Col>
                                <Col>
                                    <Button
                                        type="primary"
                                        icon={<PlayCircleOutlined />}
                                        onClick={handleStartDetection}
                                        loading={detecting}
                                        disabled={!selectedAreaId}
                                    >
                                        Start Detection
                                    </Button>
                                </Col>
                                <Col>
                                    <Button
                                        icon={<ReloadOutlined />}
                                        onClick={loadAreas}
                                    >
                                        Refresh
                                    </Button>
                                </Col>
                            </Row>
                        </Card>
                    </Col>

                    {detecting && (
                        <Col span={24}>
                            <Card size="small" className="detection-progress">
                                <Alert
                                    message="Detection in Progress"
                                    description={status}
                                    type="info"
                                    showIcon
                                />
                                <Progress percent={progress} status="active" style={{ marginTop: 16 }} />
                            </Card>
                        </Col>
                    )}

                    {detections.length > 0 && (
                        <>
                            <Col span={24}>
                                <Card title="Detection Results">
                                    <p><strong>Total Detections:</strong> {detections.length}</p>
                                    <div className="map-container" style={{ height: '500px' }}>
                                        <MapContainer
                                            center={[19.0760, 72.8777]}
                                            zoom={16}
                                            style={{ height: '100%', width: '100%' }}
                                        >
                                            <LayersControl position="topright">
                                                <BaseLayer name="Street Map">
                                                    <TileLayer
                                                        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                                                        attribution='&copy; OpenStreetMap'
                                                    />
                                                </BaseLayer>

                                                <BaseLayer checked name="Satellite View">
                                                    <TileLayer
                                                        url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
                                                        attribution='&copy; Esri'
                                                        maxZoom={19}
                                                    />
                                                </BaseLayer>

                                                <BaseLayer name="Google Satellite">
                                                    <TileLayer
                                                        url="http://mt0.google.com/vt/lyrs=s&hl=en&x={x}&y={y}&z={z}"
                                                        attribution='&copy; Google'
                                                        maxZoom={20}
                                                    />
                                                </BaseLayer>
                                            </LayersControl>

                                            {detections.map((detection, idx) => (
                                                <Marker
                                                    key={idx}
                                                    position={[
                                                        detection.centroid?.coordinates?.[1] || 19.0760,
                                                        detection.centroid?.coordinates?.[0] || 72.8777
                                                    ]}
                                                >
                                                    <Popup>
                                                        <div>
                                                            <p><strong>Detection #{detection.id}</strong></p>
                                                            <p>Confidence: {(detection.confidence * 100).toFixed(1)}%</p>
                                                            <p>Height: {detection.estimated_height_m?.toFixed(1)}m</p>
                                                        </div>
                                                    </Popup>
                                                </Marker>
                                            ))}
                                        </MapContainer>
                                    </div>
                                </Card>
                            </Col>
                        </>
                    )}
                </Row>
            </Card>
        </div>
    );
};

export default DetectionDashboard;
