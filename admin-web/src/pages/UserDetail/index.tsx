import { useParams } from 'react-router-dom'
import { Card, Descriptions, Tag, Spin } from 'antd'
import { useQuery } from 'react-query'
import { usersApi } from '@/api/users'
import dayjs from 'dayjs'

const UserDetail = () => {
  const { id } = useParams<{ id: string }>()

  const { data: user, isLoading } = useQuery(
    ['user', id],
    () => usersApi.getUser(id!),
    {
      enabled: !!id,
      select: (res) => res.data,
    }
  )

  const { data: config, isLoading: configLoading } = useQuery(
    ['userConfig', id],
    () => usersApi.getUserConfig(id!),
    {
      enabled: !!id,
      select: (res) => res.data,
    }
  )

  if (isLoading || configLoading) {
    return <Spin size="large" />
  }

  if (!user) {
    return <div>用户不存在</div>
  }

  return (
    <div>
      <Card title="用户信息" style={{ marginBottom: 16 }}>
        <Descriptions column={2}>
          <Descriptions.Item label="用户ID">{user.id}</Descriptions.Item>
          <Descriptions.Item label="邮箱">{user.email}</Descriptions.Item>
          <Descriptions.Item label="用户名">
            {user.username || '-'}
          </Descriptions.Item>
          <Descriptions.Item label="角色">
            <Tag color={user.role === 'ADMIN' ? 'red' : 'default'}>
              {user.role}
            </Tag>
          </Descriptions.Item>
          <Descriptions.Item label="状态">
            {user.is_active ? (
              <Tag color="green">激活</Tag>
            ) : (
              <Tag color="red">禁用</Tag>
            )}
          </Descriptions.Item>
          <Descriptions.Item label="超级管理员">
            {user.is_superuser ? <Tag color="red">是</Tag> : <Tag>否</Tag>}
          </Descriptions.Item>
          <Descriptions.Item label="邮箱验证">
            {user.is_verified ? <Tag color="blue">已验证</Tag> : <Tag>未验证</Tag>}
          </Descriptions.Item>
          <Descriptions.Item label="授权密钥">
            {user.license_key || '-'}
          </Descriptions.Item>
          <Descriptions.Item label="订阅到期">
            {user.subscription_end
              ? dayjs(user.subscription_end).format('YYYY-MM-DD')
              : '-'}
          </Descriptions.Item>
          <Descriptions.Item label="创建时间">
            {dayjs(user.created_at).format('YYYY-MM-DD HH:mm:ss')}
          </Descriptions.Item>
          <Descriptions.Item label="更新时间">
            {dayjs(user.updated_at).format('YYYY-MM-DD HH:mm:ss')}
          </Descriptions.Item>
        </Descriptions>
      </Card>

      {config && (
        <Card title="用户配置">
          <Descriptions column={2}>
            <Descriptions.Item label="部署模式">
              {config.deploy_mode}
            </Descriptions.Item>
            <Descriptions.Item label="推送通知">
              {config.push_enabled ? <Tag color="green">开启</Tag> : <Tag>关闭</Tag>}
            </Descriptions.Item>
            <Descriptions.Item label="开盘提醒">
              {config.market_open_notify ? (
                <Tag color="green">开启</Tag>
              ) : (
                <Tag>关闭</Tag>
              )}
            </Descriptions.Item>
            <Descriptions.Item label="主题">{config.theme}</Descriptions.Item>
            <Descriptions.Item label="配置创建时间">
              {dayjs(config.created_at).format('YYYY-MM-DD HH:mm:ss')}
            </Descriptions.Item>
            <Descriptions.Item label="配置更新时间">
              {dayjs(config.updated_at).format('YYYY-MM-DD HH:mm:ss')}
            </Descriptions.Item>
          </Descriptions>
        </Card>
      )}
    </div>
  )
}

export default UserDetail

