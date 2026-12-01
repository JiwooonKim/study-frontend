import { useEffect, useState } from 'react'
import { PenLine } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogTitle, DialogTrigger } from '@/components/ui/dialog'
import { Textarea } from '@/components/ui/textarea'
import { api } from '@/lib/api'

export function ProfileDialog() {
  const [open, setOpen] = useState(false)
  const [samples, setSamples] = useState(['', '', ''])
  const [summary, setSummary] = useState('')
  const [msg, setMsg] = useState('')
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    if (!open) return
    api
      .getProfile()
      .then((p) => {
        setSamples([...p.samples, '', '', ''].slice(0, 3))
        setSummary(p.style_summary)
      })
      .catch((e) => setMsg(e.message))
  }, [open])

  async function save() {
    setBusy(true)
    setMsg('')
    try {
      const p = await api.saveProfile(samples)
      setSummary(p.style_summary)
      setMsg('말투 프로필이 저장되었습니다.')
    } catch (e) {
      setMsg((e as Error).message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button variant="outline" size="sm">
          <PenLine size={14} /> 내 말투 설정
        </Button>
      </DialogTrigger>
      <DialogContent className="w-[min(720px,92vw)]">
        <DialogTitle>내 말투 설정</DialogTitle>
        <DialogDescription>기존에 쓴 블로그 글 2~3개를 붙여넣으면 어미·문단 호흡·이모지 스타일을 분석해 초안에 반영합니다.</DialogDescription>
        <div className="mt-4 space-y-3">
          {samples.map((s, i) => (
            <Textarea
              key={i}
              placeholder={`샘플 글 ${i + 1}`}
              className="min-h-32"
              value={s}
              onChange={(e) => setSamples(samples.map((v, j) => (j === i ? e.target.value : v)))}
            />
          ))}
          {summary && (
            <div className="rounded-lg border border-border bg-card p-3 text-sm whitespace-pre-wrap">
              <p className="mb-1 font-medium">분석된 말투</p>
              {summary}
            </div>
          )}
          {msg && <p className="text-sm text-muted-foreground">{msg}</p>}
          <Button onClick={save} disabled={busy} className="w-full">
            {busy ? '분석 중...' : '저장 및 말투 분석'}
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  )
}
