export type Category = '맛집/카페' | '전시/팝업' | '여행'

export interface PostGap {
  title: string
  link: string
  postdate: string
  gap_score: number
  reasons: string[]
  headings: string[]
}
export interface Analysis {
  longtail_keywords: { keyword: string; reason: string }[]
  posts: PostGap[]
  overall_gap_score: number
  overall_label: string
  common_subkeywords: string[]
  required_headings: string[]
  parsed_mobile_count: number
  warnings: string[]
}
export interface Seo {
  titles: string[]
  char_count: number
  char_ok: boolean
  keyword_count: number
  density_status: 'low' | 'good' | 'high'
  banned_hits: string[]
  warnings: string[]
  tags: string[]
  checklist: string[]
}
export interface GenerateResult {
  analysis: Analysis
  photos: { filename: string; type: string; description: string }[]
  draft: string
  seo: Seo
}
export interface KeyStatus {
  claude_api_key: { set: boolean; masked: string }
  naver_client_id: { set: boolean; masked: string }
  naver_client_secret: { set: boolean; masked: string }
}
export interface Profile {
  samples: string[]
  style_summary: string
}

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  let res: Response
  try {
    res = await fetch(url, init)
  } catch {
    throw new Error('백엔드 서버에 연결할 수 없습니다. start.bat으로 실행했는지 확인해 주세요.')
  }
  if (!res.ok) {
    const body = await res.json().catch(() => null)
    throw new Error(body?.detail ?? `요청 실패 (${res.status})`)
  }
  return res.json()
}

const json = (method: string, body: unknown): RequestInit => ({
  method,
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify(body),
})

export const api = {
  getSettings: () => request<KeyStatus>('/api/settings'),
  saveSettings: (b: Record<string, string>) => request<KeyStatus>('/api/settings', json('PUT', b)),
  getProfile: () => request<Profile>('/api/profile'),
  saveProfile: (samples: string[]) => request<Profile>('/api/profile', json('PUT', { samples })),
  generate: (category: Category, keyword: string, memo: string, files: File[]) => {
    const fd = new FormData()
    fd.append('category', category)
    fd.append('keyword', keyword)
    fd.append('memo', memo)
    files.forEach((f) => fd.append('images', f))
    return request<GenerateResult>('/api/generate', { method: 'POST', body: fd })
  },
}
