import { useState, type FormEvent } from 'react'
import { api } from './api'
import { MessageCircle, Send, X } from 'lucide-react'
import './ChatWidget.css'

type Message = { role: 'user' | 'assistant'; text: string }
export default function ChatWidget() {
  const [open, setOpen] = useState(false)
  const [text, setText] = useState('')
  const [busy, setBusy] = useState(false)
  const [messages, setMessages] = useState<Message[]>([{ role: 'assistant', text: 'Hello! How can I help you find a product?' }])
  async function send(event: FormEvent) {
    event.preventDefault()
    const message = text.trim().slice(0, 500)
    if (!message || busy) return
    setMessages(current => [...current, { role: 'user', text: message }])
    setText(''); setBusy(true)
    try {
      const response = await api.post<{ reply: string }>('/api/v1/chat', { message })
      setMessages(current => [...current, { role: 'assistant', text: response.data.reply }])
    } catch (error: any) {
      const detail = error?.response?.data?.detail
      const safeMessage = typeof detail === 'string' && detail.length <= 180
        ? detail
        : 'Sorry, chat is temporarily unavailable. Please check that the API server is running.'
      setMessages(current => [...current, { role: 'assistant', text: safeMessage }])
    } finally { setBusy(false) }
  }
  return <div className="chat-widget">{open && <section className="chat-panel" aria-label="Customer support chat"><header><b>MyShop Support</b><button onClick={() => setOpen(false)} aria-label="Close chat"><X size={18}/></button></header><div className="chat-messages" aria-live="polite">{messages.map((item, i) => <p className={`chat-message ${item.role}`} key={i}>{item.text}</p>)}{busy && <p className="chat-message assistant">Typing?</p>}</div><form onSubmit={send}><input value={text} maxLength={500} onChange={event => setText(event.target.value.slice(0, 500))} placeholder="Ask us about products?" aria-label="Your message"/><button disabled={busy || !text.trim()} aria-label="Send message"><Send size={17}/></button></form></section>}<button className="chat-toggle" onClick={() => setOpen(value => !value)} aria-label={open ? 'Close support chat' : 'Open support chat'}>{open ? <X/> : <MessageCircle/>}</button></div>
}
