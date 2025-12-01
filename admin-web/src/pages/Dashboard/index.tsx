import { Card, Row, Col, Statistic, Table, Tag } from 'antd'
import {
  UserOutlined,
  TeamOutlined,
  RiseOutlined,
  FallOutlined,
} from '@ant-design/icons'
import type { ColumnsType } from 'antd/es/table'

interface UserActivity {
  key: string
  email: string
  action: string
  time: string
  status: 'success' | 'warning' | 'error'
}

const Dashboard = () => {
  // 模拟数据
  const recentActivities: UserActivity[] = [
    {
      key: '1',
      email: 'test@example.com',
      action: '用户登录',
      time: '2分钟前',
      status: 'success',
    },
    {
      key: '2',
      email: 'user@example.com',
      action: '创建自选股',
      time: '10分钟前',
      status: 'success',
    },
    {
      key: '3',
      email: 'admin@example.com',
      action: '修改配置',
      time: '30分钟前',
      status: 'warning',
    },
  ]

  const columns: ColumnsType<UserActivity> = [
    {
      title: '用户',
      dataIndex: 'email',
      key: 'email',
    },
    {
      title: '操作',
      dataIndex: 'action',
      key: 'action',
    },
    {
      title: '时间',
      dataIndex: 'time',
      key: 'time',
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status: string) => {
        const color = status === 'success' ? 'green' : status === 'warning' ? 'orange' : 'red'
        return <Tag color={color}>{status === 'success' ? '成功' : status === 'warning' ? '警告' : '失败'}</Tag>
      },
    },
  ]

  return (
    <div>
      <h2 style={{ marginBottom: 24 }}>系统概览</h2>
      
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={6}>
          <Card>
            <Statistic
              title="总用户数"
              value={1}
              prefix={<UserOutlined />}
              valueStyle={{ color: '#3f8600' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="活跃用户"
              value={1}
              prefix={<TeamOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="今日新增"
              value={1}
              prefix={<RiseOutlined />}
              valueStyle={{ color: '#cf1322' }}
            />
          </Card>
        </Col>
        <Col span={6}>
          <Card>
            <Statistic
              title="系统健康度"
              value={99.9}
              suffix="%"
              precision={1}
              valueStyle={{ color: '#3f8600' }}
            />
          </Card>
        </Col>
      </Row>

      <Card title="最近活动">
        <Table
          columns={columns}
          dataSource={recentActivities}
          pagination={false}
        />
      </Card>
    </div>
  )
}

export default Dashboard

