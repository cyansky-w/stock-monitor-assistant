import { Card, Form, Input, Switch, Button, message } from 'antd'

const SystemSettings = () => {
  const [form] = Form.useForm()

  const onFinish = (values: any) => {
    console.log('Settings:', values)
    message.success('设置已保存')
  }

  return (
    <div>
      <Card title="系统设置">
        <Form
          form={form}
          layout="vertical"
          onFinish={onFinish}
          initialValues={{
            siteName: '股票智能盯盘助手',
            enableRegistration: true,
            enableEmailVerification: false,
            maxUsersPerDay: 100,
          }}
        >
          <Form.Item
            label="站点名称"
            name="siteName"
            rules={[{ required: true, message: '请输入站点名称' }]}
          >
            <Input />
          </Form.Item>

          <Form.Item
            label="允许用户注册"
            name="enableRegistration"
            valuePropName="checked"
          >
            <Switch />
          </Form.Item>

          <Form.Item
            label="启用邮箱验证"
            name="enableEmailVerification"
            valuePropName="checked"
          >
            <Switch />
          </Form.Item>

          <Form.Item
            label="每日最大注册数"
            name="maxUsersPerDay"
            rules={[{ required: true, message: '请输入每日最大注册数' }]}
          >
            <Input type="number" />
          </Form.Item>

          <Form.Item>
            <Button type="primary" htmlType="submit">
              保存设置
            </Button>
          </Form.Item>
        </Form>
      </Card>
    </div>
  )
}

export default SystemSettings

