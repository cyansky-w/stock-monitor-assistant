import { useState } from 'react'
import { Table, Button, Tag, Space, Input, message, Popconfirm, Card, Select } from 'antd'
import { SearchOutlined, EditOutlined, DeleteOutlined, ReloadOutlined } from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from 'react-query'
import { usersApi, type User } from '@/api/users'
import type { ColumnsType } from 'antd/es/table'
import dayjs from 'dayjs'

const { Search } = Input

const UserList = () => {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [searchText, setSearchText] = useState('')
  const [roleFilter, setRoleFilter] = useState<string | undefined>()
  const [statusFilter, setStatusFilter] = useState<boolean | undefined>()
  const [page, setPage] = useState(1)
  const [pageSize, setPageSize] = useState(10)

  // 获取用户列表
  const { data, isLoading, refetch } = useQuery(
    ['users', page, pageSize, searchText, roleFilter, statusFilter],
    async () => {
      const response = await usersApi.getUsers({
        skip: (page - 1) * pageSize,
        limit: pageSize,
        search: searchText || undefined,
        role: roleFilter,
        is_active: statusFilter,
      })
      return response.data
    }
  )

  // 删除用户
  const deleteMutation = useMutation(
    (id: string) => usersApi.deleteUser(id),
    {
      onSuccess: () => {
        message.success('删除成功')
        queryClient.invalidateQueries('users')
      },
      onError: (error: any) => {
        message.error(error.response?.data?.detail || '删除失败')
      },
    }
  )

  const handleDelete = (id: string) => {
    deleteMutation.mutate(id)
  }

  const handleSearch = (value: string) => {
    setSearchText(value)
    setPage(1)
  }

  const columns: ColumnsType<User> = [
    {
      title: '邮箱',
      dataIndex: 'email',
      key: 'email',
      width: 250,
    },
    {
      title: '用户名',
      dataIndex: 'username',
      key: 'username',
      width: 150,
      render: (text) => text || '-',
    },
    {
      title: '角色',
      dataIndex: 'role',
      key: 'role',
      width: 100,
      render: (role: string) => {
        const colorMap: Record<string, string> = {
          ADMIN: 'red',
          PRO: 'blue',
          FREE: 'default',
        }
        return <Tag color={colorMap[role] || 'default'}>{role}</Tag>
      },
    },
    {
      title: '状态',
      key: 'status',
      width: 200,
      render: (_, record) => (
        <Space>
          {record.is_active && <Tag color="green">激活</Tag>}
          {!record.is_active && <Tag color="red">禁用</Tag>}
          {record.is_superuser && <Tag color="volcano">超管</Tag>}
          {record.is_verified && <Tag color="cyan">已验证</Tag>}
        </Space>
      ),
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      width: 180,
      render: (date: string) => dayjs(date).format('YYYY-MM-DD HH:mm:ss'),
    },
    {
      title: '操作',
      key: 'action',
      width: 150,
      fixed: 'right',
      render: (_, record) => (
        <Space>
          <Button
            type="link"
            size="small"
            icon={<EditOutlined />}
            onClick={() => navigate(`/users/${record.id}`)}
          >
            编辑
          </Button>
          <Popconfirm
            title="确认删除"
            description="确定要删除这个用户吗？此操作不可恢复！"
            onConfirm={() => handleDelete(record.id)}
            okText="确定"
            cancelText="取消"
            okButtonProps={{ danger: true }}
          >
            <Button type="link" danger size="small" icon={<DeleteOutlined />}>
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  return (
    <Card>
      <Space direction="vertical" style={{ width: '100%' }} size="large">
        {/* 搜索和筛选 */}
        <Space wrap>
          <Search
            placeholder="搜索邮箱或用户名"
            allowClear
            onSearch={handleSearch}
            style={{ width: 300 }}
            prefix={<SearchOutlined />}
          />
          <Select
            placeholder="角色筛选"
            allowClear
            style={{ width: 120 }}
            onChange={(value) => {
              setRoleFilter(value)
              setPage(1)
            }}
            options={[
              { label: '全部', value: undefined },
              { label: 'ADMIN', value: 'ADMIN' },
              { label: 'PRO', value: 'PRO' },
              { label: 'FREE', value: 'FREE' },
            ]}
          />
          <Select
            placeholder="状态筛选"
            allowClear
            style={{ width: 120 }}
            onChange={(value) => {
              setStatusFilter(value)
              setPage(1)
            }}
            options={[
              { label: '全部', value: undefined },
              { label: '激活', value: true },
              { label: '禁用', value: false },
            ]}
          />
          <Button
            icon={<ReloadOutlined />}
            onClick={() => refetch()}
            loading={isLoading}
          >
            刷新
          </Button>
        </Space>

        {/* 表格 */}
        <Table
          columns={columns}
          dataSource={data?.users || []}
          rowKey="id"
          loading={isLoading}
          pagination={{
            current: page,
            pageSize: pageSize,
            total: data?.total || 0,
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total) => `共 ${total} 条记录`,
            onChange: (page, pageSize) => {
              setPage(page)
              setPageSize(pageSize)
            },
          }}
          scroll={{ x: 1200 }}
        />
      </Space>
    </Card>
  )
}

export default UserList
