# React 最新版本及使用文档

## 📦 最新版本

**React 19** 是当前最新版本，于2024年4月发布。

## 🚀 安装

### 使用 npm 安装
```bash
npm install --save-exact react@^19.0.0 react-dom@^19.0.0
```

### 使用 Yarn 安装
```bash
yarn add --exact react@^19.0.0 react-dom@^19.0.0
```

### TypeScript 类型定义
```bash
npm install --save-exact @types/react@^19.0.0 @types/react-dom@^19.0.0
```

## 🏗️ 项目创建

### 使用 Vite 创建项目
```bash
npm create vite@latest my-app -- --template react
```

### 使用 Next.js 创建项目
```bash
npx create-next-app@latest
```

## 📋 基本概念

### 1. 组件定义

React 组件是返回标记的 JavaScript 函数。

```javascript
// 函数组件
function MyButton() {
  return (
    <button>I'm a button</button>
  );
}

// 带导出的组件
export default function MyApp() {
  return (
    <div>
      <h1>Welcome to my app</h1>
      <MyButton />
    </div>
  );
}
```

### 2. 类组件（传统方式）

```javascript
import { Component } from 'react';

class Greeting extends Component {
  render() {
    return <h1>Hello, {this.props.name}!</h1>;
  }
}
```

### 3. 应用程序入口

```javascript
import { createRoot } from 'react-dom/client';

const domNode = document.getElementById('root');
const root = createRoot(domNode);
root.render(<App />);
```

## 🔧 渲染方式

### React 18+ 新的渲染 API

```javascript
// React 18 之前（已弃用）
import { render } from 'react-dom';
const container = document.getElementById('app');
render(<App tab="home" />, container);

// React 18+ 推荐方式
import { createRoot } from 'react-dom/client';
const container = document.getElementById('app');
const root = createRoot(container);
root.render(<App tab="home" />);
```

## 🎯 状态管理

### 使用 useState Hook

```javascript
import { useState } from 'react';

export default function Stopwatch() {
  const [startTime, setStartTime] = useState(null);
  const [now, setNow] = useState(null);

  function handleStart() {
    setStartTime(Date.now());
    setNow(Date.now());

    setInterval(() => {
      setNow(Date.now());
    }, 10);
  }

  let secondsPassed = 0;
  if (startTime != null && now != null) {
    secondsPassed = (now - startTime) / 1000;
  }

  return (
    <>
      <h1>Time passed: {secondsPassed.toFixed(3)}</h1>
      <button onClick={handleStart}>
        Start
      </button>
    </>
  );
}
```

## 📁 项目配置

### package.json 示例

```json
{
  "dependencies": {
    "react": "canary",
    "react-dom": "canary",
    "react-scripts": "latest"
  },
  "scripts": {
    "start": "react-scripts start",
    "build": "react-scripts build",
    "test": "react-scripts test --env=jsdom"
  }
}
```

## 🌐 CDN 使用

### ESM 方式加载 React 19

```html
<script type="module">
  import React from "https://esm.sh/react@19/?dev"
  import ReactDOMClient from "https://esm.sh/react-dom@19/client?dev"
  // 你的应用代码
</script>
```

## 🧪 测试配置

### React 18+ 测试环境设置

```javascript
// 在测试设置文件中
globalThis.IS_REACT_ACT_ENVIRONMENT = true;
```

## 📚 主要特性

- **组件化**: 构建可复用的 UI 组件
- **虚拟 DOM**: 高效的 DOM 更新
- **单向数据流**: 清晰的数据流向
- **Hooks**: 函数组件中的状态和副作用管理
- **并发特性**: React 18+ 引入的并发渲染
- **自动批处理**: 优化状态更新性能

## 🔄 迁移指南

### 从 React 17/18 到 19

1. 更新依赖版本
2. 迁移 `react-test-renderer/shallow` 到 `react-shallow-renderer`
3. 使用新的渲染 API (`createRoot`)
4. 配置 React Compiler（如需要）

## 📖 更多资源

- [React 官方文档](https://react.dev)
- [React 19 升级指南](https://react.dev/blog/2024/04/25/react-19-upgrade-guide)
- [React 18 新特性](https://react.dev/blog/2022/03/08/react-18-upgrade-guide)

---

*最后更新: 2024年*