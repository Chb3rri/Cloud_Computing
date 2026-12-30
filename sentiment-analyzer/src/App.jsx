
import { useState } from 'react'
import './App.css'

function App() {
  const [text, setText] = useState('')
  const [result, setResult] = useState(null)

  const analyzeSentiment = () => {
    if (!text.trim()) return

    const sentiments = ['Positive', 'Negative', 'Neutral']
    const randomSentiment =
      sentiments[Math.floor(Math.random() * sentiments.length)]

    setResult({
      sentiment: randomSentiment,
      confidence: Math.floor(Math.random() * 30 + 70)
    })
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
        }}
      />

      <button onClick={analyzeSentiment}>
        Analyze Sentiment
      </button>

      {result && (
        <div className="result">
          <h2>{result.sentiment}</h2>
          <p>Confidence: {result.confidence}%</p>
          <p>Note: This is a simulated result.</p>
        </div>
      )}
    </div>
  )
}

export default App
