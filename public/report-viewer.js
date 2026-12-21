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
  let live = false, src, activePage = 0
  const nativePages = [['Overview','f76ff3b228520e1284ae'],['City pulse','82ba730514e93606f127'],['Journeys','ad9a03a3a1e466434375'],['Stations','6285c59ecdd4f0322403'],['Rebalancing','d0f824a996bb2b6fcc61'],['Forecast','5770b068465bfa818e1c'],['Scenario','96ca6a692e108d1d376d']]
  const pageNav = panel.querySelector('.native-page-tabs')
  const pageCaption = panel.querySelector('.native-page-caption')
  function navigatePage(index) {
    activePage = index
    const url = new URL(src);url.searchParams.set('pageName',nativePages[index][1]);
    const frame = mount.querySelector('iframe');if(frame)frame.src=url.href
    open.href=url.href
    pageNav?.querySelectorAll('button').forEach((b,i)=>b.setAttribute('aria-pressed',String(i===index)))
    if(pageCaption)pageCaption.textContent='Selected report page: '+nativePages[index][0]+' · '+(index+1)+' of '+nativePages.length+'. The Power BI footer shows the current report page; selecting a portfolio tab reloads the report and resets filters.'
  }
  function select(native) {
    live = native
    web.hidden = native
    webFilters.forEach(n => n.hidden = native)
    mount.hidden = !native
    status.textContent = native ? (pbi ? 'Helsinki in Motion · LIVE POWER BI · 2018–2025' : name + ' · Interactive report') : (pbi ? 'Helsinki in Motion · WEB EDITION · 2023–2024' : 'Interactive web edition')
    if(pageNav)pageNav.hidden=!native
    if(pageCaption)pageCaption.hidden=!native
    toggle.textContent = native ? 'View mobile web report (2023–2024)' : 'View live ' + name + ' report'
    toggle.setAttribute('aria-pressed',String(!native))
    if (native && !mount.firstChild) {
      const frame = document.createElement('iframe')
      frame.title = (pbi ? 'Helsinki in Motion' : 'Nordic Current') + ' — ' + name
      frame.allowFullscreen = true
      frame.src = src
      frame.referrerPolicy = 'strict-origin-when-cross-origin'
      mount.append(frame)
      if(pbi && pageNav)navigatePage(activePage)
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
    } else {
      if (url.origin !== 'https://public.tableau.com' || !/^\/views\/[^/]+\/[^/]+\/?$/.test(url.pathname)) return
      url.searchParams.set(':embed','yes')
      url.searchParams.set(':showVizHome','no')
      url.searchParams.set(':showTabs','yes')
    }
    src = url.href
    open.href = raw
    open.textContent = 'Open live report on ' + name + ' ↗'
    open.hidden = toggle.hidden = false
    toggle.onclick = () => select(!live)
    if(pbi && pageNav){nativePages.forEach(([label],i)=>{const b=document.createElement('button');b.type='button';b.textContent=(i+1)+' · '+label;b.setAttribute('aria-pressed',String(i===0));b.onclick=()=>navigatePage(i);pageNav.append(b)})}
    select(new URLSearchParams(location.search).get('view')!=='web')
  } catch { /* The independent edition remains usable offline or on invalid configuration. */ }
})()
