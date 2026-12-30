
import { useState } from 'react'
import './App.css'

function App() {
  const [text, setText] = useState('')
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const analyzeSentiment = async () => {
    if (!text.trim()) return

    setLoading(true)
    setError('')
    setResult(null)

    try {
        const response = await fetch('https://sentiment-backend-sentiment-analysis.2.rahtiapp.fi/predict', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ text: text })
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || data.error || 'Prediction failed')
      }

      setResult({
        sentiment: data.sentiment
      })

    } catch (err) {
      setError('Could not connect to the backend. Make sure it is running.')
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="container">
      <h1>Sentiment Analyzer</h1>
      <p>Discover the sentiment behind your text.</p>

      <textarea
        placeholder="Enter your text here..."
        value={text}
        onChange={(e) => {
          setText(e.target.value)
          setResult(null)
          setError('')
        }}
      />

      <button onClick={analyzeSentiment} disabled={loading || !text.trim()}>
        {loading ? 'Analyzing...' : 'Analyze Sentiment'}
      </button>

      {error && (
        <div className="error">
          <p>{error}</p>
        </div>
      )}

      {result && (
        <div className="result">
          <h2>{result.sentiment}</h2>
          <p>Prediction from your trained machine-learning model.</p>
        </div>
      )}
    </div>
  )
}

export default App
