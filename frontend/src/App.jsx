import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Layout, Menu } from 'antd';
import { HomeOutlined, EnvironmentOutlined, WarningOutlined, BarChartOutlined } from '@ant-design/icons';
import { AppProvider } from './context/AppContext';
import MapSelector from './components/MapSelector';
import DetectionDashboard from './components/DetectionDashboard';
import ViolationList from './components/ViolationList';
import Analytics from './components/Analytics';
import './App.css';

const { Header, Content, Footer } = Layout;

const queryClient = new QueryClient();

function App() {
    return (
        <AppProvider>
            <QueryClientProvider client={queryClient}>
                <Router>
                    <Layout style={{ minHeight: '100vh' }}>
                        <Header style={{ display: 'flex', alignItems: 'center' }}>
                            <div style={{ color: 'white', fontSize: '20px', fontWeight: 'bold', marginRight: '50px' }}>
                                🛰️ Illegal Construction Detection
                            </div>
                            <Menu
                                theme="dark"
                                mode="horizontal"
                                defaultSelectedKeys={['1']}
                                items={[
                                    {
                                        key: '1',
                                        icon: <HomeOutlined />,
                                        label: <a href="/">Home</a>,
                                    },
                                    {
                                        key: '2',
                                        icon: <EnvironmentOutlined />,
                                        label: <a href="/detection">Detection</a>,
                                    },
                                    {
                                        key: '3',
                                        icon: <WarningOutlined />,
                                        label: <a href="/violations">Violations</a>,
                                    },
                                    {
                                        key: '4',
                                        icon: <BarChartOutlined />,
                                        label: <a href="/analytics">Analytics</a>,
                                    },
                                ]}
                            />
                        </Header>

                        <Content style={{ padding: '20px' }}>
                            <Routes>
                                <Route path="/" element={<MapSelector />} />
                                <Route path="/detection" element={<DetectionDashboard />} />
                                <Route path="/violations" element={<ViolationList />} />
                                <Route path="/analytics" element={<Analytics />} />
                            </Routes>
                        </Content>

                        <Footer style={{ textAlign: 'center' }}>
                            AI-based Illegal Construction Detection System ©2024
                        </Footer>
                    </Layout>
                </Router>
            </QueryClientProvider>
        </AppProvider>
    );
}

export default App;
