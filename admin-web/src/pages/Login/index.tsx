import { Form, Input, Button, Card, message } from 'antd'
import { UserOutlined, LockOutlined } from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'
import { authApi } from '@/api/auth'
import { useAuthStore } from '@/store/auth'
import './index.css'

interface LoginFormValues {
  username: string
  password: string
}

const Login = () => {
  const navigate = useNavigate()
  const { setAuth } = useAuthStore()
  const [form] = Form.useForm()

  const onFinish = async (values: LoginFormValues) => {
    try {
      // 登录获取 token
      const loginRes = await authApi.login(values)
      const { access_token } = loginRes.data

      // 先保存 token（这样 getMe 请求才能携带 Authorization header）
      setAuth(access_token, null as any)
      
      // 获取用户信息
      const userRes = await authApi.getMe()
      const user = userRes.data

      // 检查是否为超级管理员
      if (!user.is_superuser) {
        message.error('只有超级管理员才能登录后台')
        // 清除 token
        useAuthStore.getState().logout()
        return
      }

      // 更新完整的用户信息
      setAuth(access_token, user)
      message.success('登录成功')
      navigate('/dashboard')
      // 使用 window.location 强制跳转并刷新
      // window.location.href = '/dashboard'
    } catch (error: any) {
      console.error('Login failed:', error)
      message.error(error.response?.data?.detail || '登录失败')
    }
  }

  return (
    <div className="login-container">
      <Card className="login-card" title="管理后台登录">
        <Form
          form={form}
          name="login"
          onFinish={onFinish}
          autoComplete="off"
          size="large"
        >
          <Form.Item
            name="username"
            rules={[
              { required: true, message: '请输入邮箱' },
              { type: 'email', message: '请输入有效的邮箱地址' },
            ]}
          >
            <Input
              prefix={<UserOutlined />}
              placeholder="邮箱"
            />
          </Form.Item>

          <Form.Item
            name="password"
            rules={[{ required: true, message: '请输入密码' }]}
          >
            <Input.Password
              prefix={<LockOutlined />}
              placeholder="密码"
            />
          </Form.Item>

          <Form.Item>
            <Button type="primary" htmlType="submit" block>
              登录
            </Button>
          </Form.Item>
        </Form>
        <div style={{ textAlign: 'center', color: '#999', fontSize: 12 }}>
          <p>提示：只有超级管理员才能登录后台</p>
        </div>
      </Card>
    </div>
  )
}

export default Login

