import { FileText } from 'lucide-react'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import type { GenerateResult } from '@/lib/api'
import { DraftTab } from './tabs/DraftTab'
import { KeywordTab } from './tabs/KeywordTab'
import { SeoTab } from './tabs/SeoTab'

export function ResultPanel({ result }: { result: GenerateResult | null }) {
  if (!result) {
    return (
      <section className="flex min-h-96 flex-col items-center justify-center gap-2 rounded-lg border border-dashed border-border text-sm text-muted-foreground">
        <FileText size={28} />
        왼쪽에서 정보를 입력하고 초안을 생성해 보세요.
      </section>
    )
  }
  return (
    <section>
      <Tabs defaultValue="draft">
        <TabsList>
          <TabsTrigger value="draft">블로그 초안 & 배치 가이드</TabsTrigger>
          <TabsTrigger value="keyword">키워드 & 경쟁 블로그 분석</TabsTrigger>
          <TabsTrigger value="seo">SEO & 가독성 검수</TabsTrigger>
        </TabsList>
        <TabsContent value="draft"><DraftTab result={result} /></TabsContent>
        <TabsContent value="keyword"><KeywordTab analysis={result.analysis} /></TabsContent>
        <TabsContent value="seo"><SeoTab seo={result.seo} /></TabsContent>
      </Tabs>
    </section>
  )
}
