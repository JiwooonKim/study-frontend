import { useState } from 'react'
import { Check, Copy } from 'lucide-react'
import { Button } from '@/components/ui/button'

export async function copyText(text: string) {
  try {
    await navigator.clipboard.writeText(text)
  } catch {
    const ta = document.createElement('textarea')
    ta.value = text
    document.body.appendChild(ta)
    ta.select()
    document.execCommand('copy')
    ta.remove()
  }
}

export function CopyButton({ text, label = '복사', size = 'sm' }: { text: string; label?: string; size?: 'sm' | 'default' }) {
  const [done, setDone] = useState(false)
  return (
    <Button
      variant="outline"
      size={size}
      onClick={async () => {
        await copyText(text)
        setDone(true)
        setTimeout(() => setDone(false), 1500)
      }}
    >
      {done ? <Check size={14} className="text-success" /> : <Copy size={14} />}
      {done ? '복사됨' : label}
    </Button>
  )
}
