import { AlertTriangle } from 'lucide-react'
import { Badge } from '@/components/ui/badge'
import { Card } from '@/components/ui/card'
import { Progress } from '@/components/ui/progress'
import type { Analysis } from '@/lib/api'

const variantFor = (s: number) => (s >= 60 ? 'success' : s >= 35 ? 'warning' : 'danger')
const barColor = (s: number) => (s >= 60 ? 'bg-success' : s >= 35 ? 'bg-warning' : 'bg-danger')

export function KeywordTab({ analysis: a }: { analysis: Analysis }) {
  return (
    <div className="space-y-4">
      {a.warnings.map((w) => (
        <p key={w} className="flex items-center gap-2 rounded-lg border border-warning/30 bg-warning/10 p-3 text-sm text-warning">
          <AlertTriangle size={14} /> {w}
        </p>
      ))}

      <Card>
        <h3 className="mb-1 text-sm font-semibold">추천 롱테일 세부 키워드</h3>
        <p className="mb-3 text-xs text-muted-foreground">검색량은 AI 추정치이며 실제와 다를 수 있습니다.</p>
        <ul className="space-y-2">
          {a.longtail_keywords.map((k) => (
            <li key={k.keyword} className="flex flex-wrap items-center gap-2 text-sm">
              <Badge variant="primary">{k.keyword}</Badge>
              <span className="text-muted-foreground">{k.reason}</span>
            </li>
          ))}
        </ul>
      </Card>

      {a.posts.length > 0 && (
        <Card>
          <div className="mb-3 flex items-center justify-between">
            <h3 className="text-sm font-semibold">상위 {a.posts.length}개 글 공략도</h3>
            <Badge variant={variantFor(a.overall_gap_score)}>
              {a.overall_label} · {a.overall_gap_score}점
            </Badge>
          </div>
          <ul className="space-y-3">
            {a.posts.map((p, i) => (
              <li key={p.link + i} className="space-y-1 text-sm">
                <div className="flex items-center justify-between gap-2">
                  <a href={p.link} target="_blank" rel="noreferrer" className="truncate hover:underline">
                    {i + 1}. {p.title}
                  </a>
                  <span className="shrink-0 text-xs text-muted-foreground">{p.postdate}</span>
                </div>
                <Progress value={p.gap_score} indicatorClassName={barColor(p.gap_score)} />
                <p className="text-xs text-muted-foreground">
                  공략 {p.gap_score}점{p.reasons.length ? ` · ${p.reasons.join(', ')}` : ''}
                </p>
              </li>
            ))}
          </ul>
        </Card>
      )}

      <Card>
        <h3 className="mb-2 text-sm font-semibold">공통 서브 키워드</h3>
        <div className="flex flex-wrap gap-1.5">
          {a.common_subkeywords.map((k) => (
            <Badge key={k}>{k}</Badge>
          ))}
        </div>
        <h3 className="mb-2 mt-4 text-sm font-semibold">필수 소제목</h3>
        <ol className="list-inside list-decimal space-y-1 text-sm">
          {a.required_headings.map((h) => (
            <li key={h}>{h}</li>
          ))}
        </ol>
      </Card>
    </div>
  )
}
