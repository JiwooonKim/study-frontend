import { useMemo, useState } from 'react'
import { MapPin, Camera } from 'lucide-react'
import { Card } from '@/components/ui/card'
import { Checkbox } from '@/components/ui/checkbox'
import { CopyButton } from '@/components/CopyButton'
import type { GenerateResult } from '@/lib/api'

const GUIDE = /(\[(?:📸|📍)[^\]]*\])/g

export function DraftTab({ result }: { result: GenerateResult }) {
  const [checked, setChecked] = useState<Record<number, boolean>>({})
  const lines = useMemo(() => result.draft.split('\n'), [result.draft])

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <p className="text-sm text-muted-foreground">사진·지도 가이드는 스마트에디터에서 해당 위치에 직접 삽입하세요.</p>
        <CopyButton text={result.draft} label="본문 원클릭 복사" size="default" />
      </div>
      <article className="draft-body space-y-1 rounded-lg border border-border p-5">
        {lines.map((line, i) => {
          if (!line.trim()) return <div key={i} className="h-3" />
          return (
            <p key={i}>
              {line.split(GUIDE).map((part, j) =>
                part.startsWith('[📸') || part.startsWith('[📍') ? (
                  <Card key={j} className="my-2 flex items-center gap-2 border-primary/40 bg-primary/5 py-2 text-sm">
                    {part.startsWith('[📸') ? <Camera size={14} className="shrink-0 text-success" /> : <MapPin size={14} className="shrink-0 text-success" />}
                    {part}
                  </Card>
                ) : (
                  <span key={j}>{part}</span>
                ),
              )}
            </p>
          )
        })}
      </article>
      <Card>
        <h3 className="mb-2 text-sm font-semibold">발행 전 체크리스트</h3>
        <ul className="space-y-2">
          {result.seo.checklist.map((item, i) => (
            <li key={i} className="flex items-center gap-2 text-sm">
              <Checkbox id={`ck-${i}`} checked={!!checked[i]} onCheckedChange={(v) => setChecked({ ...checked, [i]: v === true })} />
              <label htmlFor={`ck-${i}`} className="cursor-pointer">{item}</label>
            </li>
          ))}
        </ul>
      </Card>
    </div>
  )
}
