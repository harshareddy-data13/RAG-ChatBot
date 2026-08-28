import React from 'react'

export default class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props)
    this.state = { hasError: false, error: null }
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error }
  }

  componentDidCatch(error, errorInfo) {
    // eslint-disable-next-line no-console
    console.error('UI crashed:', error, errorInfo)
  }

  render() {
    if (!this.state.hasError) return this.props.children

    return (
      <div style={{ padding: 24, maxWidth: 980, margin: '24px auto', background: '#fff', border: '1px solid #e6e9ee', borderRadius: 12 }}>
        <h2 style={{ margin: 0, fontSize: 16 }}>Something went wrong</h2>
        <p style={{ color: '#6b7280' }}>An uncaught UI error occurred while rendering the chat.</p>
        <pre style={{ whiteSpace: 'pre-wrap', background: '#fbfdff', border: '1px solid #e6e9ee', padding: 12, borderRadius: 10, color: '#0f1724' }}>
          {String(this.state.error?.message || this.state.error)}
        </pre>
      </div>
    )
  }
}

