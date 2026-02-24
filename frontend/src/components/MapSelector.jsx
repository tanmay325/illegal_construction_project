import { useState } from 'react';
import { MapContainer, TileLayer, FeatureGroup, LayersControl } from 'react-leaflet';
import { EditControl } from 'react-leaflet-draw';
import { Card, Form, Input, Button, message, Row, Col, Divider } from 'antd';
import { EnvironmentOutlined } from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { useAppContext } from '../context/AppContext';
import { selectAreaByPolygon, selectAreaByCoordinates } from '../services/api';
import 'leaflet/dist/leaflet.css';
import 'leaflet-draw/dist/leaflet.draw.css';

const { BaseLayer } = LayersControl;

const MapSelector = () => {
    const navigate = useNavigate();
    const { setSelectedArea, areas, setAreas } = useAppContext();
    const [localSelectedArea, setLocalSelectedArea] = useState(null);
    const [loading, setLoading] = useState(false);
    const [form] = Form.useForm();

    const handlePolygonCreated = async (e) => {
        const { layer } = e;
        const coordinates = layer.getLatLngs()[0].map(latlng => [latlng.lng, latlng.lat]);

        // Close the polygon
        coordinates.push(coordinates[0]);

        const geometry = {
            type: 'Polygon',
            coordinates: [coordinates]
        };

        try {
            setLoading(true);
            const area = await selectAreaByPolygon(geometry);
            setLocalSelectedArea(area);
            setSelectedArea(area); // Save to global context
            setAreas([...areas, area]); // Add to areas list
            message.success(`Area selected successfully! Area ID: ${area.id}`);
        } catch (error) {
            message.error('Failed to select area: ' + error.message);
        } finally {
            setLoading(false);
        }
    };

    const handleCoordinateSubmit = async (values) => {
        try {
            setLoading(true);
            const area = await selectAreaByCoordinates({
                name: values.name,
                min_lat: parseFloat(values.min_lat),
                max_lat: parseFloat(values.max_lat),
                min_lon: parseFloat(values.min_lon),
                max_lon: parseFloat(values.max_lon),
            });
            setLocalSelectedArea(area);
            setSelectedArea(area); // Save to global context
            setAreas([...areas, area]); // Add to areas list
            message.success(`Area selected successfully! Area ID: ${area.id}`);
            form.resetFields();
        } catch (error) {
            message.error('Failed to select area: ' + error.message);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div>
            <Card title={<><EnvironmentOutlined /> Select Area for Detection</>}>
                <Row gutter={[16, 16]}>
                    <Col xs={24} lg={14}>
                        <h3>Option 1: Draw Polygon on Map</h3>
                        <div className="map-container">
                            <MapContainer
                                center={[19.0760, 72.8777]} // Mumbai coordinates
                                zoom={15}
                                style={{ height: '100%', width: '100%' }}
                            >
                                <LayersControl position="topright">
                                    {/* Street Map */}
                                    <BaseLayer name="Street Map">
                                        <TileLayer
                                            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                                            attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                                        />
                                    </BaseLayer>

                                    {/* Satellite View - Esri World Imagery */}
                                    <BaseLayer checked name="Satellite View">
                                        <TileLayer
                                            url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
                                            attribution='&copy; <a href="https://www.esri.com/">Esri</a> &mdash; Source: Esri, i-cubed, USDA, USGS, AEX, GeoEye, Getmapping, Aerogrid, IGN, IGP, UPR-EGP, and the GIS User Community'
                                            maxZoom={19}
                                        />
                                    </BaseLayer>

                                    {/* Satellite with Labels */}
                                    <BaseLayer name="Satellite + Labels">
                                        <TileLayer
                                            url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}"
                                            attribution='&copy; Esri'
                                        />
                                        <TileLayer
                                            url="https://{s}.basemaps.cartocdn.com/rastertiles/voyager_only_labels/{z}/{x}/{y}{r}.png"
                                            attribution='&copy; CARTO'
                                        />
                                    </BaseLayer>

                                    {/* Google Satellite (Alternative) */}
                                    <BaseLayer name="Google Satellite">
                                        <TileLayer
                                            url="http://mt0.google.com/vt/lyrs=s&hl=en&x={x}&y={y}&z={z}"
                                            attribution='&copy; Google'
                                            maxZoom={20}
                                        />
                                    </BaseLayer>

                                    {/* Google Hybrid (Satellite + Roads) */}
                                    <BaseLayer name="Google Hybrid">
                                        <TileLayer
                                            url="http://mt0.google.com/vt/lyrs=y&hl=en&x={x}&y={y}&z={z}"
                                            attribution='&copy; Google'
                                            maxZoom={20}
                                        />
                                    </BaseLayer>
                                </LayersControl>

                                <FeatureGroup>
                                    <EditControl
                                        position="topleft"
                                        onCreated={handlePolygonCreated}
                                        draw={{
                                            rectangle: true,
                                            polygon: true,
                                            circle: false,
                                            circlemarker: false,
                                            marker: false,
                                            polyline: false,
                                        }}
                                    />
                                </FeatureGroup>
                            </MapContainer>
                        </div>
                    </Col>

                    <Col xs={24} lg={10}>
                        <h3>Option 2: Enter Coordinates Manually</h3>
                        <div className="coordinate-form">
                            <Form
                                form={form}
                                layout="vertical"
                                onFinish={handleCoordinateSubmit}
                            >
                                <Form.Item
                                    label="Area Name (Optional)"
                                    name="name"
                                >
                                    <Input placeholder="e.g., Downtown Area" />
                                </Form.Item>

                                <Row gutter={16}>
                                    <Col span={12}>
                                        <Form.Item
                                            label="Min Latitude"
                                            name="min_lat"
                                            rules={[{ required: true, message: 'Required' }]}
                                        >
                                            <Input type="number" step="0.000001" placeholder="19.0760" />
                                        </Form.Item>
                                    </Col>
                                    <Col span={12}>
                                        <Form.Item
                                            label="Max Latitude"
                                            name="max_lat"
                                            rules={[{ required: true, message: 'Required' }]}
                                        >
                                            <Input type="number" step="0.000001" placeholder="19.0860" />
                                        </Form.Item>
                                    </Col>
                                </Row>

                                <Row gutter={16}>
                                    <Col span={12}>
                                        <Form.Item
                                            label="Min Longitude"
                                            name="min_lon"
                                            rules={[{ required: true, message: 'Required' }]}
                                        >
                                            <Input type="number" step="0.000001" placeholder="72.8777" />
                                        </Form.Item>
                                    </Col>
                                    <Col span={12}>
                                        <Form.Item
                                            label="Max Longitude"
                                            name="max_lon"
                                            rules={[{ required: true, message: 'Required' }]}
                                        >
                                            <Input type="number" step="0.000001" placeholder="72.8877" />
                                        </Form.Item>
                                    </Col>
                                </Row>

                                <Form.Item>
                                    <Button type="primary" htmlType="submit" loading={loading} block>
                                        Select Area
                                    </Button>
                                </Form.Item>
                            </Form>
                        </div>

                        {localSelectedArea && (
                            <>
                                <Divider />
                                <Card size="small" title="Selected Area">
                                    <p><strong>Area ID:</strong> {localSelectedArea.id}</p>
                                    <p><strong>Name:</strong> {localSelectedArea.name || 'N/A'}</p>
                                    <p><strong>Area:</strong> {localSelectedArea.area_km2?.toFixed(2)} km²</p>
                                    <p><strong>Status:</strong> {localSelectedArea.status}</p>
                                    <Button
                                        type="primary"
                                        onClick={() => navigate('/detection')}
                                        style={{ marginTop: 10 }}
                                        block
                                    >
                                        Start Detection →
                                    </Button>
                                </Card>
                            </>
                        )}
                    </Col>
                </Row>
            </Card>
        </div>
    );
};

export default MapSelector;
