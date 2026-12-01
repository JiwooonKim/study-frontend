import { useEffect, useState } from 'react'
import { KeyRound } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Dialog, DialogContent, DialogDescription, DialogTitle, DialogTrigger } from '@/components/ui/dialog'
import { Input } from '@/components/ui/input'
import { Badge } from '@/components/ui/badge'
import { api, type KeyStatus } from '@/lib/api'

const FIELDS = [
  ['claude_api_key', 'Claude API 키'],
  ['naver_client_id', '네이버 Client ID'],
  ['naver_client_secret', '네이버 Client Secret'],
] as const

export function ApiKeyDialog({ onSaved }: { onSaved?: () => void }) {
  const [open, setOpen] = useState(false)
  const [status, setStatus] = useState<KeyStatus | null>(null)
  const [values, setValues] = useState<Record<string, string>>({})
  const [msg, setMsg] = useState('')

  useEffect(() => {
    if (open) api.getSettings().then(setStatus).catch((e) => setMsg(e.message))
  }, [open])

  async function save() {
    try {
      setStatus(await api.saveSettings(values))
      setValues({})
      setMsg('저장되었습니다. (이 PC의 data/config.json에만 저장됩니다)')
      onSaved?.()
    } catch (e) {
      setMsg((e as Error).message)
    }
  }

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button variant="outline" size="sm">
          <KeyRound size={14} /> API 키 설정
        </Button>
      </DialogTrigger>
      <DialogContent>
        <DialogTitle>API 키 설정</DialogTitle>
        <DialogDescription>비워두면 기존 값이 유지됩니다. 키는 외부로 전송되지 않고 로컬에만 저장됩니다.</DialogDescription>
        <div className="mt-4 space-y-4">
          {FIELDS.map(([key, label]) => (
            <label key={key} className="block space-y-1.5 text-sm font-medium">
              <span className="flex items-center gap-2">
                {label}
                {status && <Badge variant={status[key].set ? 'success' : 'warning'}>{status[key].set ? `설정됨 ${status[key].masked}` : '미설정'}</Badge>}
              </span>
              <Input
                type="password"
                autoComplete="off"
                placeholder="새 값 입력"
                value={values[key] ?? ''}
                onChange={(e) => setValues({ ...values, [key]: e.target.value })}
              />
            </label>
          ))}
          {msg && <p className="text-sm text-muted-foreground">{msg}</p>}
          <Button onClick={save} className="w-full">저장</Button>
        </div>
      </DialogContent>
    </Dialog>
  )
}
