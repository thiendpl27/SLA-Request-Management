// Apply the saved palette before the browser paints the first page.
(() => {
  const key = 'sla-rms-theme'
  const root = document.documentElement
  function apply(value) {
    root.dataset.bsTheme = value === 'dark' ? 'dark' : 'light'
    document.querySelectorAll('[data-mode]').forEach(button => {
      button.setAttribute('aria-pressed', String(button.dataset.mode === root.dataset.bsTheme))
    })
  }
  function restore() {
    try { apply(localStorage.getItem(key)) }
    catch { apply(root.dataset.bsTheme) }
  }
  restore()
  document.addEventListener('DOMContentLoaded', () => {
    apply(root.dataset.bsTheme)
    document.querySelectorAll('[data-mode]').forEach(button => {
      button.addEventListener('click', () => {
        apply(button.dataset.mode)
        try { localStorage.setItem(key, root.dataset.bsTheme) }
        catch { /* Storage may be disabled by the browser. */ }
      })
    })
  })
  window.addEventListener('storage', event => {
    if (event.key === key || event.key === null) restore()
  })
  window.addEventListener('pageshow', event => { if (event.persisted) restore() })
})()
