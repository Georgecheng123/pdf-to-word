import { useState, useEffect } from 'react'

function App() {
  const [file, setFile] = useState(null)
  const [taskId, setTaskId] = useState(null)
  const [status, setStatus] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState(null)
  const [progress, setProgress] = useState(0)

  const handleFileChange = (e) => {
    const selected = e.target.files[0]
    if (selected?.type !== 'application/pdf') {
      setError('请选择 PDF 文件')
      return
    }
    setFile(selected)
    setError(null)
  }

  const handleUpload = async () => {
    if (!file) return
    setUploading(true)
    setError(null)
    setProgress(0)

    try {
      const formData = new FormData()
      formData.append('file', file)

      const res = await fetch('/api/upload', {
        method: 'POST',
        body: formData,
      })

      if (!res.ok) throw new Error('上传失败')
      const data = await res.json()
      setTaskId(data.task_id)
      setStatus('processing')
    } catch (e) {
      setError(e.message)
    } finally {
      setUploading(false)
    }
  }

  useEffect(() => {
    if (!taskId || status === 'completed' || status === 'failed') return

    const pollStatus = async () => {
      try {
        const res = await fetch(`/api/status/${taskId}`)
        const data = await res.json()
        setStatus(data.status)
        setProgress(data.progress)
        if (data.status === 'completed') {
          const link = document.createElement('a')
          link.href = `/api/download/${taskId}`
          link.download = 'converted.docx'
          document.body.appendChild(link)
          link.click()
          document.body.removeChild(link)
        } else if (data.status === 'failed') {
          setError(data.error)
        }
      } catch (e) {
        setError(e.message)
      }
    }

    const interval = setInterval(pollStatus, 1000)
    return () => clearInterval(interval)
  }, [taskId, status])

  const reset = () => {
    setTaskId(null)
    setStatus(null)
    setFile(null)
    setProgress(0)
  }

  return (
    <div style={{ textAlign: 'center', maxWidth: 600, width: '100%' }}>
      <h1 style={{ marginBottom: 30, color: '#333' }}>PDF 转 Word</h1>

      <div style={{
        background: '#fff',
        borderRadius: 12,
        padding: 40,
        boxShadow: '0 2px 10px rgba(0,0,0,0.1)'
      }}>
        {!taskId ? (
          <>
            <input
              type="file"
              accept=".pdf"
              onChange={handleFileChange}
              style={{ display: 'none' }}
              id="fileInput"
            />
            <label
              htmlFor="fileInput"
              style={{
                display: 'inline-block',
                padding: '40px 60px',
                border: '2px dashed #ccc',
                borderRadius: 8,
                cursor: 'pointer',
                color: '#666',
                fontSize: 16
              }}
            >
              {file ? file.name : '点击选择 PDF 文件'}
            </label>

            {file && (
              <button
                onClick={handleUpload}
                disabled={uploading}
                style={{
                  marginTop: 20,
                  padding: '12px 40px',
                  background: '#007bff',
                  color: '#fff',
                  border: 'none',
                  borderRadius: 6,
                  fontSize: 16,
                  cursor: uploading ? 'not-allowed' : 'pointer',
                  opacity: uploading ? 0.7 : 1
                }}
              >
                {uploading ? '上传中...' : '开始转换'}
              </button>
            )}
          </>
        ) : (
          <div>
            {status === 'processing' && (
              <>
                <p style={{ fontSize: 18, marginBottom: 15 }}>转换中... {progress}%</p>
                <div style={{
                  width: '100%',
                  height: 8,
                  background: '#eee',
                  borderRadius: 4,
                  overflow: 'hidden'
                }}>
                  <div style={{
                    width: `${progress}%`,
                    height: '100%',
                    background: '#007bff',
                    transition: 'width 0.3s'
                  }} />
                </div>
              </>
            )}
            {status === 'completed' && (
              <p style={{ fontSize: 18, color: '#28a745', marginBottom: 15 }}>
                转换完成！文件已下载
              </p>
            )}
            <button
              onClick={reset}
              style={{
                marginTop: 20,
                padding: '10px 30px',
                background: '#6c757d',
                color: '#fff',
                border: 'none',
                borderRadius: 6,
                cursor: 'pointer'
              }}
            >
              转换新文件
            </button>
          </div>
        )}

        {error && (
          <p style={{ color: 'red', marginTop: 20 }}>{error}</p>
        )}
      </div>
    </div>
  )
}

export default App