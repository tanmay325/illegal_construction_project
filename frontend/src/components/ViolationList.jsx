import { useState, useEffect } from 'react';
import { Card, Table, Tag, Button, Select, Space, Modal, Descriptions } from 'antd';
import { EyeOutlined, FileTextOutlined, WarningOutlined } from '@ant-design/icons';
import { listViolations, getViolation, updateViolationStatus } from '../services/api';
import { message } from 'antd';

const { Option } = Select;

const ViolationList = () => {
    const [violations, setViolations] = useState([]);
    const [loading, setLoading] = useState(false);
    const [pagination, setPagination] = useState({ current: 1, pageSize: 10, total: 0 });
    const [filters, setFilters] = useState({});
    const [selectedViolation, setSelectedViolation] = useState(null);
    const [modalVisible, setModalVisible] = useState(false);

    useEffect(() => {
        loadViolations();
    }, [pagination.current, filters]);

    const loadViolations = async () => {
        try {
            setLoading(true);
            const params = {
                skip: (pagination.current - 1) * pagination.pageSize,
                limit: pagination.pageSize,
                ...filters,
            };
            const data = await listViolations(params);
            setViolations(data.violations);
            setPagination(prev => ({ ...prev, total: data.total }));
        } catch (error) {
            message.error('Failed to load violations');
        } finally {
            setLoading(false);
        }
    };

    const handleViewDetails = async (violationId) => {
        try {
            const violation = await getViolation(violationId);
            setSelectedViolation(violation);
            setModalVisible(true);
        } catch (error) {
            message.error('Failed to load violation details');
        }
    };

    const handleStatusChange = async (violationId, newStatus) => {
        try {
            await updateViolationStatus(violationId, newStatus);
            message.success('Status updated successfully');
            loadViolations();
        } catch (error) {
            message.error('Failed to update status');
        }
    };

    const columns = [
        {
            title: 'ID',
            dataIndex: 'id',
            key: 'id',
            width: 80,
        },
        {
            title: 'Violation Type',
            dataIndex: 'violation_type',
            key: 'violation_type',
            render: (type) => {
                const typeMap = {
                    no_cadastral_match: { text: 'No Cadastral Match', color: 'red' },
                    shape_mismatch: { text: 'Shape Mismatch', color: 'orange' },
                    height_violation: { text: 'Height Violation', color: 'gold' },
                    boundary_violation: { text: 'Boundary Violation', color: 'volcano' },
                };
                const config = typeMap[type] || { text: type, color: 'default' };
                return <Tag color={config.color}>{config.text}</Tag>;
            },
        },
        {
            title: 'Severity',
            dataIndex: 'severity',
            key: 'severity',
            render: (severity) => {
                const colorMap = {
                    high: 'red',
                    medium: 'orange',
                    low: 'green',
                };
                return <Tag color={colorMap[severity]}>{severity.toUpperCase()}</Tag>;
            },
        },
        {
            title: 'Confidence',
            dataIndex: 'confidence_score',
            key: 'confidence_score',
            render: (score) => `${(score * 100).toFixed(1)}%`,
        },
        {
            title: 'Status',
            dataIndex: 'status',
            key: 'status',
            render: (status, record) => (
                <Select
                    value={status}
                    style={{ width: 120 }}
                    onChange={(newStatus) => handleStatusChange(record.id, newStatus)}
                >
                    <Option value="pending">Pending</Option>
                    <Option value="verified">Verified</Option>
                    <Option value="false_positive">False Positive</Option>
                    <Option value="resolved">Resolved</Option>
                </Select>
            ),
        },
        {
            title: 'Detected At',
            dataIndex: 'detected_at',
            key: 'detected_at',
            render: (date) => new Date(date).toLocaleString(),
        },
        {
            title: 'Actions',
            key: 'actions',
            render: (_, record) => (
                <Space>
                    <Button
                        icon={<EyeOutlined />}
                        onClick={() => handleViewDetails(record.id)}
                    >
                        View
                    </Button>
                    <Button
                        icon={<FileTextOutlined />}
                        onClick={() => message.info('Report generation coming soon')}
                    >
                        Report
                    </Button>
                </Space>
            ),
        },
    ];

    return (
        <div>
            <Card
                title={<><WarningOutlined /> Violation List</>}
                extra={
                    <Space>
                        <Select
                            placeholder="Filter by severity"
                            style={{ width: 150 }}
                            allowClear
                            onChange={(value) => setFilters({ ...filters, severity: value })}
                        >
                            <Option value="high">High</Option>
                            <Option value="medium">Medium</Option>
                            <Option value="low">Low</Option>
                        </Select>
                        <Select
                            placeholder="Filter by status"
                            style={{ width: 150 }}
                            allowClear
                            onChange={(value) => setFilters({ ...filters, status: value })}
                        >
                            <Option value="pending">Pending</Option>
                            <Option value="verified">Verified</Option>
                            <Option value="false_positive">False Positive</Option>
                            <Option value="resolved">Resolved</Option>
                        </Select>
                    </Space>
                }
            >
                <Table
                    columns={columns}
                    dataSource={violations}
                    loading={loading}
                    rowKey="id"
                    pagination={{
                        ...pagination,
                        onChange: (page) => setPagination({ ...pagination, current: page }),
                    }}
                />
            </Card>

            <Modal
                title="Violation Details"
                open={modalVisible}
                onCancel={() => setModalVisible(false)}
                footer={null}
                width={800}
            >
                {selectedViolation && (
                    <Descriptions bordered column={2}>
                        <Descriptions.Item label="Violation ID">{selectedViolation.id}</Descriptions.Item>
                        <Descriptions.Item label="Area ID">{selectedViolation.area_id}</Descriptions.Item>
                        <Descriptions.Item label="Type" span={2}>
                            <Tag color="red">{selectedViolation.violation_type}</Tag>
                        </Descriptions.Item>
                        <Descriptions.Item label="Severity">
                            <Tag color={selectedViolation.severity === 'high' ? 'red' : 'orange'}>
                                {selectedViolation.severity}
                            </Tag>
                        </Descriptions.Item>
                        <Descriptions.Item label="Confidence">
                            {(selectedViolation.confidence_score * 100).toFixed(1)}%
                        </Descriptions.Item>
                        {selectedViolation.shape_overlap_percent && (
                            <Descriptions.Item label="Shape Overlap" span={2}>
                                {selectedViolation.shape_overlap_percent.toFixed(1)}%
                            </Descriptions.Item>
                        )}
                        {selectedViolation.height_difference_m && (
                            <Descriptions.Item label="Height Difference" span={2}>
                                {selectedViolation.height_difference_m.toFixed(1)} meters
                            </Descriptions.Item>
                        )}
                        {selectedViolation.boundary_extension_m2 && (
                            <Descriptions.Item label="Boundary Extension" span={2}>
                                {selectedViolation.boundary_extension_m2.toFixed(1)} m²
                            </Descriptions.Item>
                        )}
                        <Descriptions.Item label="Notes" span={2}>
                            {selectedViolation.notes || 'No notes'}
                        </Descriptions.Item>
                    </Descriptions>
                )}
            </Modal>
        </div>
    );
};

export default ViolationList;
