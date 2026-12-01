import { Badge } from '@/components/ui/badge'
import { Card } from '@/components/ui/card'
import { Progress } from '@/components/ui/progress'
import { CopyButton } from '@/components/CopyButton'
import type { Seo } from '@/lib/api'

const DENSITY = {
  low: { label: '부족', variant: 'warning' },
  good: { label: '적정', variant: 'success' },
  high: { label: '과다반복 · 누락주의', variant: 'danger' },
} as const

export function SeoTab({ seo }: { seo: Seo }) {
  const d = DENSITY[seo.density_status]
  return (
    <div className="space-y-4">
      <Card>
        <h3 className="mb-2 text-sm font-semibold">추천 제목 5개</h3>
        <ul className="space-y-2">
          {seo.titles.map((t) => (
            <li key={t} className="flex items-center justify-between gap-2 text-sm">
              <span>{t}</span>
              <CopyButton text={t} />
            </li>
          ))}
        </ul>
      </Card>

      <div className="grid grid-cols-2 gap-4">
        <Card className="space-y-2">
          <div className="flex items-center justify-between text-sm font-semibold">
            본문 글자 수
            <Badge variant={seo.char_ok ? 'success' : 'warning'}>{seo.char_ok ? '통과' : '1,500자 미만'}</Badge>
          </div>
          <p className="text-2xl font-bold">{seo.char_count.toLocaleString()}자</p>
          <Progress value={(seo.char_count / 1500) * 100} indicatorClassName={seo.char_ok ? 'bg-success' : 'bg-warning'} />
          <p className="text-xs text-muted-foreground">공백 제외 · 사진/지도 가이드 제외</p>
        </Card>
        <Card className="space-y-2">
          <div className="flex items-center justify-between text-sm font-semibold">
            메인 키워드 반복
            <Badge variant={d.variant}>{d.label}</Badge>
          </div>
          <p className="text-2xl font-bold">{seo.keyword_count}회</p>
          <p className="text-xs text-muted-foreground">0~2회 부족 · 3~5회 적정 · 6회 이상 과다</p>
        </Card>
      </div>

      <Card>
        <h3 className="mb-2 text-sm font-semibold">금칙어 · 어뷰징 경고</h3>
        {seo.warnings.length === 0 ? (
          <p className="text-sm text-success">발견된 문제가 없습니다.</p>
        ) : (
          <ul className="list-inside list-disc space-y-1 text-sm text-danger">
            {seo.warnings.map((w) => (
              <li key={w}>{w}</li>
            ))}
          </ul>
        )}
      </Card>

      <Card>
        <div className="mb-2 flex items-center justify-between">
          <h3 className="text-sm font-semibold">추천 해시태그 {seo.tags.length}개</h3>
          <CopyButton text={seo.tags.join(' ')} label="일괄 복사" />
        </div>
        <div className="flex flex-wrap gap-1.5">
          {seo.tags.map((t) => (
            <Badge key={t}>{t}</Badge>
          ))}
        </div>
      </Card>
    </div>
  )
}
