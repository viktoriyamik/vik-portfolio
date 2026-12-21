// Only configured public URLs may be framed. Visitor input cannot supply a URL.
(async function () {
  const panel = document.querySelector('#report-viewer')
  const platform = panel.dataset.platform
  const pbi = platform === 'power-bi'
  const name = pbi ? 'Power BI' : 'Tableau Public'
  const web = document.getElementById('web-edition')
  const toolbar = panel.querySelector('.report-actions')
  const expand = panel.querySelector('.expand')
  const mount = panel.querySelector('.native-report')
  const status = panel.querySelector('.report-status')
  const webFilters = Array.from(document.querySelectorAll('[data-web-only]'))
  const toggle = panel.querySelector('.edition-switch')
  const open = panel.querySelector('.open-native')
  let live = false, src
  const pageCaption = panel.querySelector('.native-page-caption')
  function select(native) {
    live = native
    web.hidden = native
    webFilters.forEach(n => n.hidden = native)
    mount.hidden = !native
    status.textContent = native ? (pbi ? 'Helsinki in Motion · LIVE POWER BI' : name + ' · Interactive report') : (pbi ? 'Helsinki in Motion · WEB EDITION' : 'Interactive web edition')
    if(pageCaption)pageCaption.hidden=!native
    toggle.textContent = native ? 'Mobile-friendly report' : 'View live ' + name + ' report'
    toggle.setAttribute('aria-pressed',String(!native))
    if (native && !mount.firstChild) {
      const frame = document.createElement('iframe')
      frame.title = (pbi ? 'Helsinki in Motion' : 'Nordic Current') + ' — ' + name
      frame.allowFullscreen = true
      frame.src = src
      frame.referrerPolicy = 'strict-origin-when-cross-origin'
      mount.append(frame)
    }
  }
  if (pbi && webFilters[0]) toolbar.insertBefore(webFilters[0], expand)
  toolbar.hidden = false
  if (document.fullscreenEnabled && panel.requestFullscreen) {
    expand.hidden = false
    expand.onclick = async () => {
      try {
        if (document.fullscreenElement) await document.exitFullscreen()
        else await panel.requestFullscreen()
      } catch { expand.hidden = true }
    }
    document.addEventListener('fullscreenchange', () => {
      expand.textContent = document.fullscreenElement ? 'Exit full screen' : 'Full screen'
    })
  }
  try {
    const response = await fetch('/reports.json', {cache:'no-store'})
    if (!response.ok) return
    const raw = (await response.json())[platform]
    if (typeof raw !== 'string' || !raw) return
    const url = new URL(raw)
    if (url.username || url.password) return
    if (pbi) {
      if (url.origin !== 'https://app.powerbi.com' || url.pathname !== '/view' || !url.searchParams.get('r')) return
      url.searchParams.delete('pageName')
    } else {
      if (url.origin !== 'https://public.tableau.com' || !/^\/views\/[^/]+\/[^/]+\/?$/.test(url.pathname)) return
      url.searchParams.set(':embed','yes')
      url.searchParams.set(':showVizHome','no')
      url.searchParams.set(':showTabs','yes')
    }
    src = url.href
    open.href = src
    open.textContent = 'Open live report on ' + name + ' ↗'
    open.hidden = toggle.hidden = false
    toggle.onclick = () => select(!live)

    select(new URLSearchParams(location.search).get('view')!=='web')
  } catch { /* The independent edition remains usable offline or on invalid configuration. */ }
})()
