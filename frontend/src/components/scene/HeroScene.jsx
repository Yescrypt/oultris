import { useEffect, useRef, useState } from 'react'
import { Pause, Play } from 'lucide-react'
import '../../styles/oultris-home.css'

export default function HeroScene({ stageRef, heroRef, variant = 'home' }) {
  const worldRef = useRef(null)
  const containerRef = useRef(null)
  const sceneRef = useRef(null)
  const [ready, setReady] = useState(false)
  const [paused, setPaused] = useState(false)

  useEffect(() => {
    const reduced = window.matchMedia('(prefers-reduced-motion: reduce)')
    let cancelled = false

    function update() {
      sceneRef.current?.dispose()
      sceneRef.current = null
      setReady(false)
      setPaused(false)

      if (reduced.matches) return
      import('./oultrisScene').then(({ mountOultrisScene }) => {
        if (cancelled || reduced.matches || sceneRef.current || !containerRef.current) return
        sceneRef.current = mountOultrisScene(
          containerRef.current, stageRef?.current ?? worldRef.current, heroRef.current, setReady, variant,
        )
      }).catch(() => setReady(false))
    }

    update()
    reduced.addEventListener('change', update)
    return () => {
      cancelled = true
      reduced.removeEventListener('change', update)
      sceneRef.current?.dispose()
      sceneRef.current = null
    }
  }, [stageRef, heroRef, variant])

  function togglePause() {
    const next = !paused
    sceneRef.current?.pause(next)
    setPaused(next)
  }

  return (
    <>
      <div ref={worldRef} className={variant === 'home' ? 'oultris-world' : 'oultris-world oultris-world--inner'}
        data-variant={variant} data-scene={ready ? 'webgl' : 'poster'} aria-hidden="true">
        <div className="oultris-world__poster">
          <div className="oultris-world__seal"><img src="/oultris.jpeg" alt="" /></div>
        </div>
        <div ref={containerRef} className="oultris-world__canvas" />
        <div className="oultris-world__shade" />
      </div>
      {ready && (
        <button type="button" className={variant === 'home' ? 'oultris-world__pause' : 'oultris-world__pause oultris-world__pause--inner'}
          onClick={togglePause}
          aria-label={paused ? '3D harakatni davom ettirish' : '3D harakatni to‘xtatish'}>
          {paused ? <Play size={17} aria-hidden="true" /> : <Pause size={17} aria-hidden="true" />}
        </button>
      )}
    </>
  )
}
