/**
 * AI 对话监控页面
 */
import { useEffect, useState } from 'react';
import { Card, Table, Tag, Modal, Descriptions, Statistic, Row, Col, DatePicker, Select, Input, Space, Button, message } from 'antd';
import { RobotOutlined, UserOutlined, MessageOutlined, TeamOutlined } from '@ant-design/icons';
import { getAIConversations, getAIStats, type AIConversation, type AIStats } from '../../api/ai';
import dayjs from 'dayjs';

const { RangePicker } = DatePicker;
const { Option } = Select;

export default function AIConversationsPage() {
  const [conversations, setConversations] = useState<AIConversation[]>([]);
  const [stats, setStats] = useState<AIStats | null>(null);
  const [loading, setLoading] = useState(false);
  const [total, setTotal] = useState(0);
  const [currentPage, setCurrentPage] = useState(1);
  const [pageSize, setPageSize] = useState(20);
  
  // 筛选条件
  const [userId, setUserId] = useState<string>('');
  const [model, setModel] = useState<string>('');
  const [dateRange, setDateRange] = useState<[dayjs.Dayjs | null, dayjs.Dayjs | null]>([null, null]);
  
  // 对话详情 Modal
  const [selectedConversation, setSelectedConversation] = useState<AIConversation | null>(null);
  const [detailModalVisible, setDetailModalVisible] = useState(false);

  useEffect(() => {
    loadData();
    loadStats();
  }, [currentPage, pageSize]);

  const loadData = async () => {
    setLoading(true);
    try {
      const params: any = {
        skip: (currentPage - 1) * pageSize,
        limit: pageSize,
      };

      if (userId) params.user_id = userId;
      if (model) params.model = model;
      if (dateRange[0]) params.start_date = dateRange[0].toISOString();
      if (dateRange[1]) params.end_date = dateRange[1].toISOString();

      const data = await getAIConversations(params);
      setConversations(data.conversations);
      setTotal(data.total);
    } catch (error) {
      message.error('加载对话记录失败');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  const loadStats = async () => {
    try {
      const data = await getAIStats();
      setStats(data);
    } catch (error) {
      console.error('加载统计数据失败', error);
    }
  };

  const handleSearch = () => {
    setCurrentPage(1);
    loadData();
  };

  const handleReset = () => {
    setUserId('');
    setModel('');
    setDateRange([null, null]);
    setCurrentPage(1);
    loadData();
  };

  const showDetail = (conversation: AIConversation) => {
    setSelectedConversation(conversation);
    setDetailModalVisible(true);
  };

  const columns = [
    {
      title: 'ID',
      dataIndex: 'id',
      key: 'id',
      width: 80,
    },
    {
      title: '用户ID',
      dataIndex: 'user_id',
      key: 'user_id',
      width: 280,
      render: (text: string) => (
        <code style={{ fontSize: 12 }}>{text}</code>
      ),
    },
    {
      title: '角色',
      dataIndex: 'role',
      key: 'role',
      width: 80,
      render: (role: string) => (
        <Tag color={role === 'user' ? 'blue' : 'green'} icon={role === 'user' ? <UserOutlined /> : <RobotOutlined />}>
          {role === 'user' ? '用户' : 'AI'}
        </Tag>
      ),
    },
    {
      title: '消息内容',
      dataIndex: 'content',
      key: 'content',
      ellipsis: true,
      render: (text: string) => (
        <div style={{ maxWidth: 400 }}>
          {text.length > 100 ? `${text.substring(0, 100)}...` : text}
        </div>
      ),
    },
    {
      title: '模型',
      dataIndex: 'model',
      key: 'model',
      width: 180,
      render: (model: string | null) => (
        model ? <Tag color="purple">{model}</Tag> : <Tag color="gray">未指定</Tag>
      ),
    },
    {
      title: '时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 180,
      render: (text: string) => dayjs(text).format('YYYY-MM-DD HH:mm:ss'),
    },
    {
      title: '操作',
      key: 'action',
      width: 100,
      render: (_: any, record: AIConversation) => (
        <Button type="link" size="small" onClick={() => showDetail(record)}>
          查看详情
        </Button>
      ),
    },
  ];

  return (
    <div style={{ padding: '24px' }}>
      <h1 style={{ marginBottom: 24 }}>AI 对话监控</h1>

      {/* 统计卡片 */}
      {stats && (
        <Row gutter={16} style={{ marginBottom: 24 }}>
          <Col span={6}>
            <Card>
              <Statistic
                title="今日对话数"
                value={stats.today_conversations}
                prefix={<MessageOutlined />}
                valueStyle={{ color: '#3f8600' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="总对话数"
                value={stats.total_conversations}
                prefix={<MessageOutlined />}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="今日活跃用户"
                value={stats.active_users_today}
                prefix={<TeamOutlined />}
                valueStyle={{ color: '#1890ff' }}
              />
            </Card>
          </Col>
          <Col span={6}>
            <Card>
              <Statistic
                title="最常用模型"
                value={stats.popular_models[0]?.model || 'N/A'}
                prefix={<RobotOutlined />}
              />
            </Card>
          </Col>
        </Row>
      )}

      {/* 筛选区域 */}
      <Card style={{ marginBottom: 16 }}>
        <Space direction="vertical" style={{ width: '100%' }}>
          <Space>
            <Input
              placeholder="用户ID"
              value={userId}
              onChange={(e) => setUserId(e.target.value)}
              style={{ width: 280 }}
            />
            <Select
              placeholder="选择模型"
              value={model || undefined}
              onChange={setModel}
              style={{ width: 200 }}
              allowClear
            >
              <Option value="gemini-3-pro-preview">gemini-3-pro-preview</Option>
              <Option value="gpt-3.5-turbo">gpt-3.5-turbo</Option>
              <Option value="gpt-4">gpt-4</Option>
              <Option value="claude-3-sonnet">claude-3-sonnet</Option>
            </Select>
            <RangePicker
              value={dateRange}
              onChange={(dates) => setDateRange(dates as any)}
              format="YYYY-MM-DD"
            />
          </Space>
          <Space>
            <Button type="primary" onClick={handleSearch}>
              搜索
            </Button>
            <Button onClick={handleReset}>重置</Button>
          </Space>
        </Space>
      </Card>

      {/* 对话记录表格 */}
      <Card>
        <Table
          columns={columns}
          dataSource={conversations}
          rowKey="id"
          loading={loading}
          pagination={{
            current: currentPage,
            pageSize,
            total,
            showSizeChanger: true,
            showTotal: (total) => `共 ${total} 条记录`,
            onChange: (page, size) => {
              setCurrentPage(page);
              if (size !== pageSize) {
                setPageSize(size);
              }
            },
          }}
        />
      </Card>

      {/* 详情 Modal */}
      <Modal
        title="对话详情"
        open={detailModalVisible}
        onCancel={() => setDetailModalVisible(false)}
        footer={null}
        width={800}
      >
        {selectedConversation && (
          <Descriptions column={1} bordered>
            <Descriptions.Item label="ID">{selectedConversation.id}</Descriptions.Item>
            <Descriptions.Item label="用户ID">
              <code>{selectedConversation.user_id}</code>
            </Descriptions.Item>
            <Descriptions.Item label="会话ID">
              <code>{selectedConversation.session_id}</code>
            </Descriptions.Item>
            <Descriptions.Item label="角色">
              <Tag color={selectedConversation.role === 'user' ? 'blue' : 'green'}>
                {selectedConversation.role === 'user' ? '用户' : 'AI'}
              </Tag>
            </Descriptions.Item>
            <Descriptions.Item label="模型">
              {selectedConversation.model ? (
                <Tag color="purple">{selectedConversation.model}</Tag>
              ) : (
                <Tag color="gray">未指定</Tag>
              )}
            </Descriptions.Item>
            <Descriptions.Item label="消息内容">
              <div style={{ whiteSpace: 'pre-wrap', maxHeight: 400, overflow: 'auto' }}>
                {selectedConversation.content}
              </div>
            </Descriptions.Item>
            <Descriptions.Item label="创建时间">
              {dayjs(selectedConversation.created_at).format('YYYY-MM-DD HH:mm:ss')}
            </Descriptions.Item>
          </Descriptions>
        )}
      </Modal>
    </div>
  );
}

