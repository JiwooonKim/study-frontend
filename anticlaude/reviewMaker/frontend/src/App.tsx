import { useEffect, useRef, useState } from 'react'
import { AlertCircle } from 'lucide-react'
import { ApiKeyDialog } from '@/components/dialogs/ApiKeyDialog'
import { ProfileDialog } from '@/components/dialogs/ProfileDialog'
import { InputPanel } from '@/components/InputPanel'
import { ResultPanel } from '@/components/ResultPanel'
import { api, type Category, type GenerateResult } from '@/lib/api'

const STAGES = ['상위 글 분석 중...', '사진 내용 인식 중...', '초안 작성 중...', 'SEO 검수 중...']

export default function App() {
  const [result, setResult] = useState<GenerateResult | null>(null)
  const [busy, setBusy] = useState(false)
  const [stage, setStage] = useState(STAGES[0])
  const [error, setError] = useState('')
  const timer = useRef<number>(0)

  useEffect(() => () => window.clearInterval(timer.current), [])

  async function run(v: { category: Category; keyword: string; memo: string; files: File[] }) {
    setBusy(true)
    setError('')
    let i = 0
    setStage(STAGES[0])
    // 서버는 단일 요청이므로 진행 단계는 예상 시간 기준의 안내용 표시
    timer.current = window.setInterval(() => setStage(STAGES[Math.min(++i, STAGES.length - 1)]), 12000)
    try {
      setResult(await api.generate(v.category, v.keyword, v.memo, v.files))
    } catch (e) {
      setError((e as Error).message)
    } finally {
      window.clearInterval(timer.current)
      setBusy(false)
    }
  }

  return (
    <div className="min-h-screen">
      <header className="flex h-14 items-center justify-between border-b border-border px-6">
        <h1 className="text-lg font-bold text-primary">리뷰메이커</h1>
        <div className="flex gap-2">
          <ProfileDialog />
          <ApiKeyDialog />
        </div>
      </header>
      <main className="grid grid-cols-1 items-start gap-6 p-6 lg:grid-cols-[2fr_3fr]">
        <div className="space-y-3">
          <InputPanel busy={busy} stage={stage} onSubmit={run} />
          {error && (
            <p role="alert" className="flex items-start gap-2 rounded-lg border border-danger/30 bg-danger/10 p-3 text-sm text-danger">
              <AlertCircle size={16} className="mt-0.5 shrink-0" /> {error}
            </p>
          )}
        </div>
        <ResultPanel result={result} />
      </main>
    </div>
  )
}

