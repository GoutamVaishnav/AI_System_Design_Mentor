import { useEffect, useMemo, useState } from "react"
import mermaid from "mermaid"

const API_URL = import.meta.env.VITE_API_BASE_URL || "/api/backend"
const fallbackDiagram = "flowchart LR\nUser-->API\nAPI-->Services\nServices-->Database"

function extractMermaid(text = "") {
  const fenced = text.match(/```mermaid\s*([\s\S]*?)```/i)
  if (fenced?.[1]) return fenced[1].trim()
  const flowchart = text.match(/(flowchart|graph)\s+(LR|TD|TB|RL|BT)[\s\S]*/i)
  return flowchart ? flowchart[0].trim() : fallbackDiagram
}

function Layout({ page, setPage, children }) {
  const links = [
    ["query", "Query"],
    ["upload", "Upload"],
    ["results", "Results"],
    ["diagram", "Diagram"]
  ]

  return (
    <main className="min-h-screen bg-slate-50 text-slate-900">
      <nav className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-4">
          <button onClick={() => setPage("query")} className="font-semibold text-slate-950">
            AI System Design Mentor
          </button>
          <div className="flex gap-2 text-sm text-slate-600">
            {links.map(([id, label]) => (
              <button
                key={id}
                onClick={() => setPage(id)}
                className={`rounded-md px-3 py-2 ${page === id ? "bg-slate-950 text-white" : "hover:bg-slate-100"}`}
              >
                {label}
              </button>
            ))}
          </div>
        </div>
      </nav>
      <section className="mx-auto max-w-6xl px-4 py-8">{children}</section>
    </main>
  )
}

function QueryForm({ setPage, setResult }) {
  const [form, setForm] = useState({
    system_name: "WhatsApp",
    expected_users: "100 million daily active users",
    priority: "low latency and scalability"
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState("")

  async function submit(event) {
    event.preventDefault()
    setError("")
    setLoading(true)

    try {
      const res = await fetch(`${API_URL}/generate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form)
      })

      if (!res.ok) throw new Error("Backend error. Check that Python backend is running.")

      const data = await res.json()
      localStorage.setItem("mentorResult", JSON.stringify(data))
      setResult(data)
      setPage("results")
    } catch (err) {
      setError(err.message || "Could not connect to backend.")
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={submit} className="panel grid gap-5 p-6">
      <label className="grid gap-2 text-sm font-medium">
        System Name
        <input
          className="input"
          value={form.system_name}
          onChange={(e) => setForm({ ...form, system_name: e.target.value })}
          placeholder="Netflix, Instagram, Uber"
        />
      </label>
      <label className="grid gap-2 text-sm font-medium">
        Expected Users
        <input
          className="input"
          value={form.expected_users}
          onChange={(e) => setForm({ ...form, expected_users: e.target.value })}
        />
      </label>
      <label className="grid gap-2 text-sm font-medium">
        Priority
        <select
          className="input"
          value={form.priority}
          onChange={(e) => setForm({ ...form, priority: e.target.value })}
        >
          <option>low latency and scalability</option>
          <option>availability</option>
          <option>cost efficiency</option>
          <option>read heavy traffic</option>
          <option>write heavy traffic</option>
        </select>
      </label>
      <button className="btn" disabled={loading}>
        {loading ? "Generating..." : "Generate Design"}
      </button>
      {error && <p className="rounded-md bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>}
    </form>
  )
}

function UploadDocs({ setPage, setResult }) {
  const [files, setFiles] = useState([])
  const [form, setForm] = useState({
    system_name: "WhatsApp",
    expected_users: "100 million daily active users",
    priority: "low latency and scalability"
  })
  const [status, setStatus] = useState("")
  const [error, setError] = useState("")
  const [loading, setLoading] = useState(false)

  async function upload(event) {
    event.preventDefault()
    setStatus("Indexing PDFs...")
    setError("")
    setLoading(true)

    try {
      const body = new FormData()
      files.forEach((file) => body.append("files", file))
      const uploadRes = await fetch(`${API_URL}/upload`, { method: "POST", body })

      if (!uploadRes.ok) {
        const uploadError = await uploadRes.json().catch(() => ({}))
        throw new Error(uploadError.detail || "Upload failed. Check backend and PDF file.")
      }

      const uploadData = await uploadRes.json()
      setStatus(`Indexed ${uploadData.chunks || 0} chunks. Generating design from your notes...`)

      const generateRes = await fetch(`${API_URL}/generate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form)
      })

      if (!generateRes.ok) {
        const generateError = await generateRes.json().catch(() => ({}))
        throw new Error(generateError.detail || "Document indexed, but design generation failed.")
      }

      const result = await generateRes.json()
      localStorage.setItem("mentorResult", JSON.stringify(result))
      setResult(result)
      setStatus(`Indexed ${uploadData.chunks || 0} chunks and generated a design.`)
      setPage("results")
    } catch (err) {
      setStatus("")
      setError(err.message || "Could not upload documents.")
    } finally {
      setLoading(false)
    }
  }

  return (
    <form onSubmit={upload} className="panel grid gap-5 p-6">
      <label className="grid gap-2 text-sm font-medium">
        System Name
        <input
          className="input"
          value={form.system_name}
          onChange={(e) => setForm({ ...form, system_name: e.target.value })}
          placeholder="Netflix, Instagram, Uber"
        />
      </label>
      <label className="grid gap-2 text-sm font-medium">
        Expected Users
        <input
          className="input"
          value={form.expected_users}
          onChange={(e) => setForm({ ...form, expected_users: e.target.value })}
        />
      </label>
      <label className="grid gap-2 text-sm font-medium">
        Priority
        <select
          className="input"
          value={form.priority}
          onChange={(e) => setForm({ ...form, priority: e.target.value })}
        >
          <option>low latency and scalability</option>
          <option>availability</option>
          <option>cost efficiency</option>
          <option>read heavy traffic</option>
          <option>write heavy traffic</option>
          <option>real-time matching</option>
          <option>video streaming latency</option>
        </select>
      </label>
      <label className="grid gap-2 text-sm font-medium">
        Upload System Design PDFs
        <input
          className="input"
          type="file"
          accept="application/pdf"
          multiple
          onChange={(e) => setFiles([...e.target.files])}
        />
      </label>
      <button className="btn" disabled={!files.length || loading}>
        {loading ? "Indexing and Generating..." : "Index Documents and Generate Result"}
      </button>
      {status && <p className="text-sm text-slate-600">{status}</p>}
      {error && <p className="rounded-md bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>}
    </form>
  )
}

function ResultTabs({ result }) {
  const tabs = ["requirements", "architecture", "database", "scaling", "final_report"]
  const [active, setActive] = useState("requirements")
  const agentCards = [
    ["Requirement Agent", "requirements", "Functional + non-functional scope"],
    ["Architecture Agent", "architecture", "Components, flow, Mermaid"],
    ["Database Agent", "database", "Storage choices and schema"],
    ["Scaling Agent", "scaling", "Caching and scale strategy"],
    ["Summary Agent", "final_report", "Final interview-style report"]
  ]

  return (
    <div className="grid gap-4">
      <div className="grid gap-3 md:grid-cols-5">
        {agentCards.map(([name, key, subtitle]) => (
          <button
            key={name}
            onClick={() => setActive(key)}
            className={`panel p-4 text-left transition hover:border-slate-400 ${
              active === key ? "border-slate-950 ring-1 ring-slate-950" : ""
            }`}
          >
            <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
              {result?.[key] ? "Complete" : "Waiting"}
            </p>
            <h3 className="mt-2 text-sm font-semibold text-slate-950">{name}</h3>
            <p className="mt-1 text-xs leading-5 text-slate-600">{subtitle}</p>
          </button>
        ))}
      </div>

      <div className="grid gap-3 md:grid-cols-3">
        <div className="panel p-4">
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Model</p>
          <p className="mt-1 text-lg font-semibold">Groq Llama</p>
        </div>
        <div className="panel p-4">
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Agents</p>
          <p className="mt-1 text-lg font-semibold">5-step LangGraph</p>
        </div>
        <div className="panel p-4">
          <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">Sources</p>
          <p className="mt-1 text-lg font-semibold">{result?.sources?.length || 0} citations</p>
        </div>
      </div>

      <div className="flex flex-wrap gap-2">
        {tabs.map((tab) => (
          <button
            key={tab}
            onClick={() => setActive(tab)}
            className={`rounded-md px-3 py-2 text-sm font-medium ${
              active === tab ? "bg-slate-950 text-white" : "border bg-white text-slate-700"
            }`}
          >
            {tab.replace("_", " ")}
          </button>
        ))}
      </div>
      <article className="panel p-6">
        <h2 className="mb-4 text-xl font-semibold capitalize">{active.replace("_", " ")}</h2>
        <pre className="whitespace-pre-wrap font-sans text-sm leading-6 text-slate-700">
          {result?.[active] || "Generate a design to see results here."}
        </pre>
      </article>
      {!!result?.sources?.length && (
        <aside className="panel p-5">
          <h3 className="font-semibold">Sources</h3>
          <ul className="mt-2 list-disc pl-5 text-sm text-slate-600">
            {result.sources.map((source) => (
              <li key={source}>{source}</li>
            ))}
          </ul>
        </aside>
      )}
    </div>
  )
}

function DiagramPage({ result }) {
  const diagram = useMemo(() => extractMermaid(result?.architecture), [result])
  const [svg, setSvg] = useState("")
  const [error, setError] = useState("")

  useEffect(() => {
    let active = true
    async function render() {
      try {
        mermaid.initialize({ startOnLoad: false, theme: "neutral", securityLevel: "loose" })
        const output = await mermaid.render(`mentor-diagram-${Date.now()}`, diagram)
        if (active) {
          setSvg(output.svg)
          setError("")
        }
      } catch {
        if (active) {
          setSvg("")
          setError("Could not render the generated Mermaid diagram.")
        }
      }
    }
    render()
    return () => {
      active = false
    }
  }, [diagram])

  return (
    <>
      <h1 className="mb-6 text-3xl font-bold text-slate-950">Architecture Diagram</h1>
      <div className="panel overflow-auto p-6">
        {svg ? (
          <div className="min-w-[640px]" dangerouslySetInnerHTML={{ __html: svg }} />
        ) : (
          <pre className="whitespace-pre-wrap text-sm text-slate-700">{diagram}</pre>
        )}
      </div>
      {error && <p className="mt-4 rounded-md bg-red-50 px-3 py-2 text-sm text-red-700">{error}</p>}
    </>
  )
}

export default function App() {
  const [page, setPage] = useState("query")
  const [result, setResult] = useState(null)

  useEffect(() => {
    try {
      const saved = localStorage.getItem("mentorResult")
      if (saved) setResult(JSON.parse(saved))
    } catch {
      localStorage.removeItem("mentorResult")
    }
  }, [])

  return (
    <Layout page={page} setPage={setPage}>
      {page === "query" && (
        <div className="grid gap-6 md:grid-cols-[1fr_1.1fr] md:items-start">
          <section>
            <p className="text-sm font-semibold uppercase tracking-wider text-slate-500">
              Portfolio GenAI Project
            </p>
            <h1 className="mt-3 text-4xl font-bold text-slate-950">
              Practice system design with a multi-agent AI mentor.
            </h1>
            <p className="mt-4 text-slate-600">
              Upload notes, ask for a real product design, and get requirements,
              architecture, database, scaling, citations, and a Mermaid diagram.
            </p>
          </section>
          <QueryForm setPage={setPage} setResult={setResult} />
        </div>
      )}

      {page === "upload" && (
        <div className="grid gap-6 md:grid-cols-[0.8fr_1.2fr]">
          <section>
            <h1 className="text-3xl font-bold text-slate-950">Upload Notes</h1>
            <p className="mt-3 text-slate-600">
              Add DDIA notes, scalability PDFs, or architecture handouts. The backend
              extracts text, chunks it, indexes it in FAISS, and generates a system design result.
            </p>
          </section>
          <UploadDocs setPage={setPage} setResult={setResult} />
        </div>
      )}

      {page === "results" && (
        <>
          <h1 className="mb-6 text-3xl font-bold text-slate-950">Results Dashboard</h1>
          <ResultTabs result={result} />
        </>
      )}

      {page === "diagram" && <DiagramPage result={result} />}
    </Layout>
  )
}
