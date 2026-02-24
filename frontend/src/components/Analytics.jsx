import { useState, useEffect } from 'react';
import { Card, Row, Col, Statistic } from 'antd';
import { WarningOutlined, CheckCircleOutlined, ClockCircleOutlined } from '@ant-design/icons';
import { BarChart, Bar, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { listViolations } from '../services/api';

const COLORS = ['#ff4d4f', '#faad14', '#52c41a', '#1890ff'];

const Analytics = () => {
    const [violations, setViolations] = useState([]);
    const [stats, setStats] = useState({
        total: 0,
        pending: 0,
        verified: 0,
        resolved: 0,
    });

    useEffect(() => {
        loadAnalytics();
    }, []);

    const loadAnalytics = async () => {
        try {
            const data = await listViolations({ limit: 1000 });
            setViolations(data.violations);

            // Calculate stats
            const stats = {
                total: data.total,
                pending: data.violations.filter(v => v.status === 'pending').length,
                verified: data.violations.filter(v => v.status === 'verified').length,
                resolved: data.violations.filter(v => v.status === 'resolved').length,
            };
            setStats(stats);
        } catch (error) {
            console.error('Failed to load analytics');
        }
    };

    // Prepare data for charts
    const violationTypeData = violations.reduce((acc, v) => {
        const existing = acc.find(item => item.name === v.violation_type);
        if (existing) {
            existing.value += 1;
        } else {
            acc.push({ name: v.violation_type, value: 1 });
        }
        return acc;
    }, []);

    const severityData = violations.reduce((acc, v) => {
        const existing = acc.find(item => item.name === v.severity);
        if (existing) {
            existing.value += 1;
        } else {
            acc.push({ name: v.severity, value: 1 });
        }
        return acc;
    }, []);

    return (
        <div>
            <Card title="Analytics Dashboard">
                <Row gutter={[16, 16]}>
                    <Col xs={24} sm={12} lg={6}>
                        <Card className="stats-card">
                            <Statistic
                                title="Total Violations"
                                value={stats.total}
                                prefix={<WarningOutlined />}
                                valueStyle={{ color: '#cf1322' }}
                            />
                        </Card>
                    </Col>
                    <Col xs={24} sm={12} lg={6}>
                        <Card className="stats-card">
                            <Statistic
                                title="Pending"
                                value={stats.pending}
                                prefix={<ClockCircleOutlined />}
                                valueStyle={{ color: '#faad14' }}
                            />
                        </Card>
                    </Col>
                    <Col xs={24} sm={12} lg={6}>
                        <Card className="stats-card">
                            <Statistic
                                title="Verified"
                                value={stats.verified}
                                prefix={<CheckCircleOutlined />}
                                valueStyle={{ color: '#1890ff' }}
                            />
                        </Card>
                    </Col>
                    <Col xs={24} sm={12} lg={6}>
                        <Card className="stats-card">
                            <Statistic
                                title="Resolved"
                                value={stats.resolved}
                                prefix={<CheckCircleOutlined />}
                                valueStyle={{ color: '#52c41a' }}
                            />
                        </Card>
                    </Col>

                    <Col xs={24} lg={12}>
                        <Card title="Violations by Type">
                            <ResponsiveContainer width="100%" height={300}>
                                <BarChart data={violationTypeData}>
                                    <CartesianGrid strokeDasharray="3 3" />
                                    <XAxis dataKey="name" />
                                    <YAxis />
                                    <Tooltip />
                                    <Legend />
                                    <Bar dataKey="value" fill="#1890ff" />
                                </BarChart>
                            </ResponsiveContainer>
                        </Card>
                    </Col>

                    <Col xs={24} lg={12}>
                        <Card title="Violations by Severity">
                            <ResponsiveContainer width="100%" height={300}>
                                <PieChart>
                                    <Pie
                                        data={severityData}
                                        cx="50%"
                                        cy="50%"
                                        labelLine={false}
                                        label={(entry) => `${entry.name}: ${entry.value}`}
                                        outerRadius={100}
                                        fill="#8884d8"
                                        dataKey="value"
                                    >
                                        {severityData.map((entry, index) => (
                                            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                                        ))}
                                    </Pie>
                                    <Tooltip />
                                </PieChart>
                            </ResponsiveContainer>
                        </Card>
                    </Col>
                </Row>
            </Card>
        </div>
    );
};

export default Analytics;
