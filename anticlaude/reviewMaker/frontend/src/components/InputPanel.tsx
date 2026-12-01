import { useEffect, useMemo, useRef, useState } from 'react'
import { ImagePlus, Loader2, Sparkles, X } from 'lucide-react'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input, Textarea } from '@/components/ui/input'
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs'
import type { Category } from '@/lib/api'
import { cn } from '@/lib/utils'

export const MAX_FILES = 25
export const RECOMMENDED = 15

const PLACEHOLDERS: Record<Category, string> = {
  '맛집/카페': '영업시간, 위치/주차, 대표 메뉴와 가격, 웨이팅·예약 여부, 맛과 분위기의 장단점, 재방문 의사를 적어주세요.',
  '전시/팝업': '운영 기간, 위치, 입장료·예약 방법, 웨이팅, 굿즈, 포토존, 관람 소요 시간, 아쉬운 점을 적어주세요.',
  '여행': '동선, 교통수단, 숙소·식사, 비용, 소요 시간, 추천 포인트와 아쉬운 점을 적어주세요.',
}

interface Props {
  busy: boolean
  stage: string
  onSubmit: (v: { category: Category; keyword: string; memo: string; files: File[] }) => void
}

export function InputPanel({ busy, stage, onSubmit }: Props) {
  const [category, setCategory] = useState<Category>('맛집/카페')
  const [keyword, setKeyword] = useState('')
  const [memo, setMemo] = useState('')
  const [files, setFiles] = useState<File[]>([])
  const [dragging, setDragging] = useState(false)
  const [note, setNote] = useState('')
  const inputRef = useRef<HTMLInputElement>(null)

  const urls = useMemo(() => files.map((f) => URL.createObjectURL(f)), [files])
  useEffect(() => () => urls.forEach(URL.revokeObjectURL), [urls])

  function addFiles(list: FileList | File[]) {
    const images = Array.from(list).filter((f) => f.type.startsWith('image/'))
    const merged = [...files, ...images]
    setNote(merged.length > MAX_FILES ? `최대 ${MAX_FILES}장까지만 추가됩니다.` : '')
    setFiles(merged.slice(0, MAX_FILES))
  }

  const count = files.length
  const canSubmit = !busy && keyword.trim().length > 0 && memo.trim().length > 0

  return (
    <section className="space-y-4 rounded-lg border border-border bg-card p-4">
      <Tabs value={category} onValueChange={(v) => setCategory(v as Category)}>
        <TabsList>
          {(['맛집/카페', '전시/팝업', '여행'] as Category[]).map((c) => (
            <TabsTrigger key={c} value={c}>
              {c.replace('/', ' / ')}
            </TabsTrigger>
          ))}
        </TabsList>
      </Tabs>

      <label className="block space-y-1.5 text-sm font-medium">
        목표 메인 키워드
        <Input placeholder="예: 성수 팝업" value={keyword} onChange={(e) => setKeyword(e.target.value)} />
      </label>

      <label className="block space-y-1.5 text-sm font-medium">
        방문 메모
        <Textarea className="min-h-40 bg-background" placeholder={PLACEHOLDERS[category]} value={memo} onChange={(e) => setMemo(e.target.value)} />
      </label>

      <div className="space-y-2">
        <div className="flex items-center justify-between text-sm font-medium">
          사진 업로드
          <Badge variant={count >= RECOMMENDED ? 'success' : 'warning'}>
            {count}장 / 권장 {RECOMMENDED}장 이상
          </Badge>
        </div>
        <div
          role="button"
          tabIndex={0}
          onClick={() => inputRef.current?.click()}
          onKeyDown={(e) => e.key === 'Enter' && inputRef.current?.click()}
          onDragOver={(e) => {
            e.preventDefault()
            setDragging(true)
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={(e) => {
            e.preventDefault()
            setDragging(false)
            addFiles(e.dataTransfer.files)
          }}
          className={cn(
            'flex cursor-pointer flex-col items-center gap-1 rounded-lg border-2 border-dashed border-border bg-background py-6 text-sm text-muted-foreground transition-colors',
            dragging && 'border-primary bg-primary/5',
          )}
        >
          <ImagePlus size={22} />
          사진을 끌어다 놓거나 클릭해서 선택 (최대 {MAX_FILES}장)
          <input
            ref={inputRef}
            type="file"
            accept="image/*"
            multiple
            hidden
            onChange={(e) => {
              if (e.target.files) addFiles(e.target.files)
              e.target.value = ''
            }}
          />
        </div>
        {note && <p className="text-xs text-warning">{note}</p>}
        {count > 0 && (
          <ul className="grid max-h-64 grid-cols-4 gap-2 overflow-y-auto">
            {files.map((f, i) => (
              <li key={`${f.name}-${i}`} className="group relative">
                <img src={urls[i]} alt={f.name} className="aspect-square w-full rounded-md border border-border object-cover" />
                <p className="mt-0.5 truncate text-[11px] text-muted-foreground" title={f.name}>
                  {f.name}
                </p>
                <button
                  type="button"
                  aria-label={`${f.name} 삭제`}
                  onClick={() => setFiles(files.filter((_, j) => j !== i))}
                  className="absolute right-1 top-1 hidden cursor-pointer rounded-full bg-black/60 p-0.5 text-white group-hover:block"
                >
                  <X size={12} />
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>

      <Button size="lg" className="w-full" disabled={!canSubmit} onClick={() => onSubmit({ category, keyword: keyword.trim(), memo, files })}>
        {busy ? <Loader2 size={18} className="animate-spin" /> : <Sparkles size={18} />}
        {busy ? stage : '상위 글 분석 및 초안 생성하기'}
      </Button>
    </section>
  )
}
