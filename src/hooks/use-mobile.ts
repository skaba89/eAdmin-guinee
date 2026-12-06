import * as React from "react"

const MOBILE_QUERY = "(max-width: 767px)"
function subscribe(callback: () => void) {
  const query = window.matchMedia(MOBILE_QUERY)
  query.addEventListener("change", callback)
  return () => query.removeEventListener("change", callback)
}
function snapshot() { return window.matchMedia(MOBILE_QUERY).matches }
function serverSnapshot() { return false }
export function useIsMobile() {
  return React.useSyncExternalStore(subscribe, snapshot, serverSnapshot)
}
