import {
  ACESFilmicToneMapping, AmbientLight, BufferGeometry, Color, DirectionalLight, DodecahedronGeometry,
  EdgesGeometry, Float32BufferAttribute, FogExp2, Group, IcosahedronGeometry,
  LineBasicMaterial, LineLoop, LineSegments, MathUtils, Mesh, MeshPhysicalMaterial,
  MeshStandardMaterial, OctahedronGeometry, PerspectiveCamera, PlaneGeometry, Points,
  PointsMaterial, Scene, ShaderMaterial, SRGBColorSpace, TextureLoader, Vector3,
  WebGLRenderer,
} from 'three'

const homePalette = {
  sky: '#0a1121', fog: '#0b1427', ground: '#121f33', rock: '#17243b',
  metal: '#375582', glow: '#0d1839', line: '#8ab8ff', ring: '#62cfe7', rim: '#9c8cf7',
  light: '#55dfef', backlight: '#ac83fa', form: 'crystal', turn: 0,
}

const palettes = {
  home: homePalette,
  about: { ...homePalette, sky: '#0b1721', fog: '#10232a', ground: '#172b32', metal: '#357877',
    glow: '#103338', line: '#9fe7e0', ring: '#81e6d3', rim: '#82a3ed', light: '#67eed5',
    backlight: '#7eaef6', form: 'dodecahedron', turn: 0.28 },
  projects: { ...homePalette, sky: '#151328', fog: '#1a1830', ground: '#231f3a', metal: '#625296',
    glow: '#20113d', line: '#b5a5ff', ring: '#bca8ff', rim: '#79d7ee', light: '#9d8bff',
    backlight: '#76cfea', form: 'diamond', turn: -0.26 },
  resume: { ...homePalette, sky: '#0a172a', fog: '#0e2335', ground: '#21354c', metal: '#567ba3',
    glow: '#122849', line: '#abcaff', ring: '#96d1ff', rim: '#8faaa9', light: '#9dd7fb',
    backlight: '#8aadff', form: 'crystal', turn: -0.11 },
  contact: { ...homePalette, sky: '#1a131e', fog: '#251924', ground: '#2d252e', metal: '#86576b',
    glow: '#3c1b2d', line: '#ffb8af', ring: '#ffc9ab', rim: '#a59bed', light: '#ffbca6',
    backlight: '#af9bff', form: 'dodecahedron', turn: 0.17 },
  other: homePalette,
}

function emblemGeometry(form) {
  if (form === 'diamond') return new OctahedronGeometry(1.96, 0)
  if (form === 'dodecahedron') return new DodecahedronGeometry(1.83, 0)
  return new IcosahedronGeometry(1.83, 0)
}

function randomSequence(seed) {
  return () => {
    seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0
    return seed / 4294967296
  }
}

function createLandscape(scene, palette) {
  const random = randomSequence(48)
  const ground = new PlaneGeometry(100, 92, 72, 66)
  ground.rotateX(-Math.PI / 2)
  const positions = ground.attributes.position
  const colors = []
  const base = new Color(palette.ground)
  for (let i = 0; i < positions.count; i++) {
    const x = positions.getX(i)
    const z = positions.getZ(i)
    const distance = Math.hypot(x, z)
    const ridge = Math.sin(x * 0.31 + 0.4) * Math.cos(z * 0.19)
    const elevation = ridge * Math.min(1.8, distance * 0.045) + random() * 0.43
    positions.setY(i, elevation - 2.25)
    const shade = base.clone().multiplyScalar(0.72 + random() * 0.62)
    colors.push(shade.r, shade.g, shade.b)
  }
  ground.setAttribute('color', new Float32BufferAttribute(colors, 3))
  ground.computeVertexNormals()
  scene.add(new Mesh(ground, new MeshStandardMaterial({
    vertexColors: true, flatShading: true, roughness: 0.94, metalness: 0.12,
  })))

  const shards = new OctahedronGeometry(1)
  const rock = new MeshStandardMaterial({ color: palette.rock, roughness: 0.61, metalness: 0.39 })
  for (let i = 0; i < 22; i++) {
    const object = new Mesh(shards, rock)
    object.position.set((random() - 0.5) * 40, -1.8, -5 - random() * 20)
    object.scale.set(0.5 + random() * 1.65, 0.7 + random() * 3.4, 0.5 + random() * 1.3)
    object.rotation.set((random() - 0.5) * 0.65, random() * Math.PI, (random() - 0.5) * 0.65)
    scene.add(object)
  }

  const atmosphere = []
  for (let i = 0; i < 240; i++) {
    atmosphere.push((random() - 0.5) * 47, -0.6 + random() * 10, 3 - random() * 29)
  }
  const dust = new BufferGeometry()
  dust.setAttribute('position', new Float32BufferAttribute(atmosphere, 3))
  scene.add(new Points(dust, new PointsMaterial({
    color: '#a5d6ff', size: 0.037, transparent: true, opacity: 0.37, depthWrite: false,
  })))
}

function createOrbit(radius, color, opacity) {
  const points = Array.from({ length: 144 }, (_, i) => {
    const angle = i * Math.PI * 2 / 144
    return new Vector3(Math.cos(angle) * radius, 0, Math.sin(angle) * radius)
  })
  return new LineLoop(
    new BufferGeometry().setFromPoints(points),
    new LineBasicMaterial({ color, transparent: true, opacity, depthWrite: false }),
  )
}

function createEmblem(scene, palette, onTextureReady) {
  const sculpture = new Group()
  scene.add(sculpture)

  const material = new MeshPhysicalMaterial({
    color: palette.metal,
    emissive: palette.glow,
    emissiveIntensity: 0.68,
    metalness: 0.51,
    roughness: 0.24,
    clearcoat: 0.78,
    clearcoatRoughness: 0.21,
    flatShading: true,
  })
  const geometry = emblemGeometry(palette.form)
  const body = new Mesh(geometry, material)
  body.scale.set(1.18, 1.12, 0.82)
  body.rotation.set(0.18, -0.32 + palette.turn, 0.1)
  const edges = new LineSegments(
    new EdgesGeometry(geometry),
    new LineBasicMaterial({ color: palette.line, transparent: true, opacity: 0.30 }),
  )
  body.add(edges)
  sculpture.add(body)

  const inner = createOrbit(2.55, palette.ring, 0.65)
  inner.rotation.set(0.25, 0, 0.27)
  const outer = createOrbit(2.98, palette.rim, 0.38)
  outer.rotation.set(-0.47, 0, -0.34)
  sculpture.add(inner, outer)

  const satelliteGeometry = new OctahedronGeometry(0.27)
  for (const [x, y, z, size] of [[-1.8, 1.7, 0.15, 1], [2.4, 0.6, -0.2, 1.5], [-2.1, -1.0, 0.5, 0.67], [1.1, -1.83, 0.4, 0.52]]) {
    const fragment = new Mesh(satelliteGeometry, material)
    fragment.position.set(x, y, z)
    fragment.scale.set(size, size * 1.5, size * 0.7)
    fragment.rotation.set(x * 0.65, z, y * 0.7)
    sculpture.add(fragment)
  }

  const logo = new TextureLoader().load('/oultris.jpeg', onTextureReady)
  const mark = new Mesh(new PlaneGeometry(3.46, 3.46), new ShaderMaterial({
    uniforms: { mark: { value: logo } },
    transparent: true,
    depthWrite: false,
    vertexShader: `
      varying vec2 texturePosition;
      void main() {
        texturePosition = uv;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      }
    `,
    fragmentShader: `
      uniform sampler2D mark;
      varying vec2 texturePosition;
      void main() {
        vec3 sampleColor = texture2D(mark, texturePosition).rgb;
        float brightness = dot(sampleColor, vec3(0.2126, 0.7152, 0.0722));
        float mask = smoothstep(0.38, 0.82, brightness);
        if (mask < 0.015) discard;
        gl_FragColor = vec4(vec3(0.84, 0.95, 1.0), mask);
      }
    `,
  }))
  mark.position.z = 1.62
  sculpture.add(mark)

  return { sculpture, outer, inner, logo }
}

function addLights(scene, palette) {
  scene.add(new AmbientLight('#a0baff', 1.16))
  const lights = [
    { color: '#d1e5ff', power: 3.8, position: [-4, 7, 5] },
    { color: palette.light, power: 2.65, position: [7, 0.5, 3] },
    { color: palette.backlight, power: 3.5, position: [1, 5, -7] },
  ]
  for (const { color, power, position } of lights) {
    const light = new DirectionalLight(color, power)
    light.position.set(...position)
    scene.add(light)
  }
}

export function mountOultrisScene(container, stage, hero, onStatus, variant) {
  const palette = palettes[variant] ?? homePalette
  const innerPage = variant !== 'home'
  const renderer = new WebGLRenderer({ antialias: true, alpha: false, powerPreference: 'low-power' })
  renderer.outputColorSpace = SRGBColorSpace
  renderer.toneMapping = ACESFilmicToneMapping
  renderer.toneMappingExposure = 1.04
  renderer.domElement.setAttribute('aria-hidden', 'true')
  container.appendChild(renderer.domElement)

  const scene = new Scene()
  scene.background = new Color(palette.sky)
  scene.fog = new FogExp2(palette.fog, 0.044)
  const camera = new PerspectiveCamera(43, 1, 0.1, 100)
  let mobile = false
  let frame = 0
  let progress = 0
  let cameraProgress = 0
  let lastTime = 0
  let time = 0
  let visible = true
  let paused = false
  let rendered = false
  let contextLost = false
  let disposed = false
  const pointer = { x: 0, y: 0 }
  const motion = { x: 0, y: 0 }

  createLandscape(scene, palette)
  addLights(scene, palette)
  const { sculpture, outer, inner, logo } = createEmblem(scene, palette, () => {
    if (!disposed && !contextLost && paused) drawFrame(lastTime)
  })

  function drawFrame(timestamp) {
    const dt = paused || !lastTime ? 0 : MathUtils.clamp((timestamp - lastTime) / 1000, 0, 0.045)
    lastTime = timestamp
    time += dt
    const easing = dt ? 1 - Math.exp(-5 * dt) : 0
    motion.x = MathUtils.lerp(motion.x, pointer.x, easing)
    motion.y = MathUtils.lerp(motion.y, pointer.y, easing)
    cameraProgress = MathUtils.lerp(cameraProgress, progress, easing)

    const rotation = motion.x * 0.24 + cameraProgress * 0.36
    const altitude = innerPage ? (mobile ? 0.17 : 1.42) : (mobile ? 0.98 : 0.18)
    const horizontal = innerPage ? (mobile ? 0.09 : 3.45) : (mobile ? -0.18 : 2.65)
    sculpture.position.set(
      horizontal,
      altitude + Math.sin(time * 0.86) * 0.14,
      cameraProgress * 0.48,
    )
    sculpture.rotation.set(-0.08 + motion.y * 0.11, -0.10 + rotation, Math.sin(time * 0.5) * 0.032)
    inner.rotation.y = time * 0.21
    outer.rotation.y = -time * 0.15
    const cameraHeight = innerPage ? (mobile ? 0.85 : 1.10) : (mobile ? 1.78 : 1.06)
    const distance = innerPage ? (mobile ? 8.0 : 9.8) : (mobile ? 9.3 : 8.7)
    camera.position.set(
      (mobile ? 0 : 0.20) + motion.x * 0.33 + cameraProgress * 0.48,
      cameraHeight + motion.y * 0.18 + cameraProgress * 0.28,
      distance - cameraProgress * 0.75,
    )
    camera.lookAt(0, mobile ? 0.18 : 0.10, 0)
    renderer.render(scene, camera)

    if (!rendered) {
      rendered = true
      onStatus(true)
    }
  }

  function tick(timestamp) {
    frame = 0
    drawFrame(timestamp)
    schedule()
  }

  function schedule() {
    if (!frame && !disposed && !paused && visible && !contextLost && !document.hidden) {
      frame = requestAnimationFrame(tick)
    }
  }

  function stop() {
    cancelAnimationFrame(frame)
    frame = 0
    lastTime = 0
  }

  function onScroll() {
    const distance = Math.max(1, stage.offsetHeight * 0.35, hero.offsetHeight - stage.offsetHeight)
    const stageTop = innerPage ? 0 : (parseFloat(getComputedStyle(stage).top) || 0)
    progress = MathUtils.clamp((stageTop - hero.getBoundingClientRect().top) / distance, 0, 1)
  }

  function resize() {
    const width = container.clientWidth
    const height = container.clientHeight
    if (!width || !height) return
    mobile = width < 720
    sculpture.scale.setScalar(innerPage && !mobile ? 0.86 : 1)
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, mobile ? 1.25 : 1.55))
    renderer.setSize(width, height, false)
    camera.aspect = width / height
    camera.fov = mobile ? 48 : 43
    camera.updateProjectionMatrix()
    onScroll()
    if (!contextLost) drawFrame(performance.now())
  }

  function pointerMove(event) {
    if (event.pointerType === 'touch') return
    const bounds = stage.getBoundingClientRect()
    pointer.x = (event.clientX - bounds.left) / bounds.width * 2 - 1
    pointer.y = (event.clientY - bounds.top) / bounds.height * 2 - 1
  }

  function pointerLeave() {
    pointer.x = 0
    pointer.y = 0
  }

  function visibilityChange() {
    if (document.hidden) stop()
    else schedule()
  }

  function loseContext() {
    contextLost = true
    stop()
    onStatus(false)
  }

  function restoreContext() {
    contextLost = false
    rendered = false
    resize()
    schedule()
  }

  const resizeObserver = new ResizeObserver(resize)
  resizeObserver.observe(container)
  const visibilityObserver = new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting
    if (visible) schedule()
    else stop()
  })
  visibilityObserver.observe(stage)
  const pointerTarget = innerPage ? hero : stage
  pointerTarget.addEventListener('pointermove', pointerMove)
  pointerTarget.addEventListener('pointerleave', pointerLeave)
  window.addEventListener('scroll', onScroll, { passive: true })
  document.addEventListener('visibilitychange', visibilityChange)
  renderer.domElement.addEventListener('webglcontextlost', loseContext)
  renderer.domElement.addEventListener('webglcontextrestored', restoreContext)

  resize()
  schedule()

  return {
    pause(value) {
      paused = value
      if (value) stop()
      else schedule()
    },
    dispose() {
      disposed = true
      stop()
      resizeObserver.disconnect()
      visibilityObserver.disconnect()
      pointerTarget.removeEventListener('pointermove', pointerMove)
      pointerTarget.removeEventListener('pointerleave', pointerLeave)
      window.removeEventListener('scroll', onScroll)
      document.removeEventListener('visibilitychange', visibilityChange)
      renderer.domElement.removeEventListener('webglcontextlost', loseContext)
      renderer.domElement.removeEventListener('webglcontextrestored', restoreContext)
      const disposable = new Set()
      scene.traverse((object) => {
        if (object.geometry) disposable.add(object.geometry)
        if (object.material) disposable.add(object.material)
      })
      for (const resource of disposable) resource.dispose()
      logo.dispose()
      renderer.dispose()
      renderer.domElement.remove()
    },
  }
}
