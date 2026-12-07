import React, { useCallback, useEffect, useState } from 'react'

const PAGES = ["址笺眉", "网段匣", "发现笺", "租牒本", "续命轨", "争址阱", "忙释证", "主机谱", "址核位"]
const LIST_MAP = {
  网段匣: '网段匣',
  发现笺: '发现笺',
  租牒本: '租牒本',
  续命轨: '续命轨',
  争址阱: '争址阱',
  忙释证: '忙释证',
  主机谱: '主机谱',
  址核位: null,
  址笺眉: null,
}

// 12 水位：点格可回翻到对应页
const STAT_TILES = [
  { key: '段开', label: '段开', page: '网段匣' },
  { key: '笺答', label: '笺答', page: '发现笺' },
  { key: '牒活', label: '牒活', page: '租牒本' },
  { key: '续成', label: '续成', page: '续命轨' },
  { key: '释成', label: '释成', page: '续命轨' },
  { key: '忙释拒', label: '忙释拒', page: '续命轨' },
  { key: '阱开', label: '阱开', page: '争址阱' },
  { key: '阱收', label: '阱收', page: '争址阱' },
  { key: '忙释证', label: '忙释证', page: '忙释证' },
  { key: '忙释残', label: '忙释残', page: '忙释证' },
  { key: '机在', label: '机在', page: '主机谱' },
  { key: '砍半脏', label: '砍半脏', page: '址核位' },
]

function 读错(err) {
  let raw = err?.message || String(err || '')
  if (raw.startsWith('Error: ')) raw = raw.slice(7)
  try {
    const j = JSON.parse(raw)
    const d = j.detail
    if (typeof d === 'string') {
      if (d === 'Not Found') return '接口不存在或路径写错了'
      return d
    }
    if (Array.isArray(d) && d[0]?.msg) return d.map((x) => x.msg).join('；')
    if (j.错码) return String(j.错码)
  } catch (_) { /* 非 JSON */ }
  if (/not found/i.test(raw)) return '接口不存在或路径写错了'
  return raw || '请求失败'
}

async function api(path, opts) {
  const r = await fetch(path, {
    headers: { 'Content-Type': 'application/json' },
    ...opts,
  })
  if (!r.ok) throw new Error(await r.text())
  return r.json()
}

function 回执文案(path, r) {
  if (!r || typeof r !== 'object') return String(r)
  if (r.ok === false) return `未成：${r.错码 || '未知原因'}`
  if (path.includes('址面卸净')) return '址面已卸净。租牒、争址阱与忙释证归空。'
  if (path.includes('开匣划段')) return `网段 ${r.段号 || ''} 已开。`
  if (path.includes('塞入发现笺')) return `发现笺 ${r.笺号 || ''} 待应答。`
  if (path.includes('签发租牒')) return `已发租 ${r.牒号 || ''} → ${r.地址 || '—'}`
  if (path.includes('延牒加代')) return `续成世代 ${r.租约世代 ?? '—'}。`
  if (path.includes('收牒还址')) return r.错码 ? `未成：${r.错码}` : `已释放 ${r.牒号 || ''}。`
  if (path.includes('记入争址阱')) return `争址阱 ${r.阱号 || ''} 已开，牒 ${r.牒号 || ''}。`
  if (path.includes('合阱收址')) return `争址已收 ${r.阱号 || ''}。`
  if (path.includes('发址砍半票')) return '已打砍半脏票，址核位会未齐。'
  if (path.includes('忙释证半截写')) return `已埋半截残证 ${r.证号 || ''}，拉起/清扫收口。`
  if (path.includes('忙释残清扫')) return `半截残已清扫 ${r.清扫数 ?? 0} 张。`
  return '操作完成。'
}

export default function App() {
  const [page, setPage] = useState('址笺眉')
  const [概, set概] = useState(null)
  const [rows, setRows] = useState([])
  const [核, set核] = useState(null)
  const [阱链, set阱链] = useState([])
  const [msg, setMsg] = useState('')
  const [bad, setBad] = useState(false)

  const refresh = useCallback(async () => {
    const g = await api('/api/址况览')
    set概(g)
    if (page === '址核位') {
      set核(await api('/api/址核位'))
      setRows([])
      set阱链([])
    } else if (page === '争址阱') {
      // 阱态牒态同屏可翻：阱链导出带本阱忙释证，忙释号与阱号同屏
      set阱链(await api('/api/导出阱链'))
      setRows(await api('/api/列表/' + LIST_MAP[page]))
      set核(null)
    } else if (LIST_MAP[page]) {
      setRows(await api('/api/列表/' + LIST_MAP[page]))
      set核(null)
      set阱链([])
    } else {
      setRows([])
      set核(null)
      set阱链([])
    }
  }, [page])

  useEffect(() => {
    refresh()
      .then(() => { setBad(false) })
      .catch((e) => { setBad(true); setMsg(读错(e)) })
  }, [refresh])

  async function act(path, body) {
    setMsg('')
    setBad(false)
    try {
      const r = await api(path, { method: 'POST', body: body ? JSON.stringify(body) : undefined })
      if (r.ok === false && r.错码) {
        setBad(true)
        setMsg(`未成：${r.错码}${r.证号 ? `（证 ${r.证号} / 阱 ${r.阱号 || '—'} / 牒 ${r.牒号 || '—'}）` : ''}`)
      } else {
        setMsg(回执文案(path, r))
      }
      await refresh()
    } catch (e) {
      setBad(true)
      setMsg(读错(e))
    }
  }

  const cols = rows[0] ? Object.keys(rows[0]) : []

  return (
    <div className="app">
      <header className="hero">
        <h1 className="brand">址钉</h1>
        <p className="tagline">划池、签发租牒、续释与争址收回；忙点释放拒：阱开态驱动拒释，忙释证与阱号同屏可核。</p>
      </header>

      <nav className="chips" aria-label="主链导航">
        {PAGES.map((p) => (
          <button key={p} className={`chip${page === p ? ' active' : ''}`} onClick={() => setPage(p)}>
            {p}
          </button>
        ))}
      </nav>

      <main className="main">
        <section className="panel">
          <h2>水位（点格回翻）</h2>
          <div className="stats">
            {STAT_TILES.map((t) => {
              const v = 概?.[t.key]
              const 显 = t.key === '砍半脏' ? (v ? '是' : '否') : (v ?? '—')
              return (
                <button key={t.key} className="stat stat-btn" onClick={() => setPage(t.page)}>
                  <b>{显}</b><span>{t.label}</span>
                </button>
              )
            })}
          </div>
        </section>

        <section className="panel">
          <h2>{page}</h2>
          <div className="actions">
            <button className="act" onClick={() => act('/api/址面卸净')}>址面卸净</button>
            <button className="act" onClick={() => act('/api/开匣划段', { 段号: '段甲' })}>开匣划段</button>
            <button className="act" onClick={() => act('/api/塞入发现笺', { 主机指纹: '机甲' })}>塞入发现笺</button>
            <button className="act" onClick={() => act('/api/签发租牒')}>签发租牒</button>
            <button className="act" onClick={() => act('/api/延牒加代')}>延牒加代</button>
            <button className="act" onClick={() => act('/api/收牒还址')}>收牒还址</button>
            <button className="act" onClick={() => act('/api/记入争址阱')}>记入争址阱</button>
            <button className="act" onClick={() => act('/api/合阱收址')}>合阱收址</button>
            <button className="act" onClick={() => act('/api/忙释证半截写')}>忙释证半截写</button>
            <button className="act" onClick={() => act('/api/忙释残清扫')}>忙释残清扫</button>
            <button className="act warn" onClick={() => act('/api/发址砍半票')}>发址砍半票</button>
          </div>
          {msg ? <div className={`msg${bad ? ' bad' : 'ok'}`}>{msg}</div> : null}

          {page === '址核位' && 核 ? (
            <>
              <div className="核格">
                <div className="cell">核对位 <strong>{核.核对位}</strong></div>
                <div className="cell">段开 <strong>{核.段开}</strong></div>
                <div className="cell">牒活 <strong>{核.牒活}</strong></div>
                <div className="cell">机在 <strong>{核.机在}</strong></div>
                <div className="cell">砍半脏 <strong>{核.砍半脏 ? '是' : '否'}</strong></div>
                <div className="cell">忙释证 <strong>{核.忙释证数}</strong></div>
                <div className="cell">半截残 <strong>{核.半截残}</strong></div>
              </div>
              <h3 className="sub">阱开列（阱号 · 忙释证有无 · 阱态 · 牒态同屏）</h3>
              {核.阱开列?.length ? (
                <table>
                  <thead>
                    <tr><th>阱号</th><th>阱态</th><th>地址</th><th>忙释证</th><th>证号</th><th>牒态</th></tr>
                  </thead>
                  <tbody>
                    {核.阱开列.map((w) => (
                      <tr key={w.阱号}>
                        <td>{w.阱号}</td><td>{w.阱态}</td><td>{w.地址}</td>
                        <td className={w.忙释证 === '有' ? 'warn-text' : 'ok-text'}>{w.忙释证}</td>
                        <td>{w.证号.join('、') || '—'}</td><td>{w.牒态}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : <p className="empty">无开阱。</p>}
            </>
          ) : null}

          {page === '争址阱' && 阱链.length ? (
            <>
              <h3 className="sub">阱链（忙释号与阱号同屏，邻阱票禁串）</h3>
              <table>
                <thead>
                  <tr><th>阱号</th><th>地址</th><th>态</th><th>本阱忙释证</th></tr>
                </thead>
                <tbody>
                  {阱链.map((w) => (
                    <tr key={w.阱号}>
                      <td>{w.阱号}</td><td>{w.地址}</td><td>{w.态}</td>
                      <td>{w.忙释证.length ? w.忙释证.map((z) => z.证号).join('、') : '—'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </>
          ) : null}

          {page === '址笺眉' ? (
            <p className="empty">从开匣划段开始，再塞入发现笺、签发租牒；记入争址阱后阱开态收牒还址必红（忙释-阱开仍释），合阱收址后新牒可释绿。址核位看阱号/忙释证/阱态/牒态同屏。</p>
          ) : null}

          {LIST_MAP[page] ? (
            rows.length ? (
              <table>
                <thead>
                  <tr>{cols.map((c) => <th key={c}>{c}</th>)}</tr>
                </thead>
                <tbody>
                  {rows.map((r, i) => (
                    <tr key={i}>{cols.map((c) => <td key={c}>{String(r[c])}</td>)}</tr>
                  ))}
                </tbody>
              </table>
            ) : <p className="empty">尚无行。</p>
          ) : null}
        </section>
      </main>
    </div>
  )
}
